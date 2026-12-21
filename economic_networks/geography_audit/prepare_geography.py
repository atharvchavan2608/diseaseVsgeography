"""Polygon validation, harmonization, projected centroids and WGS84 distances."""
from pathlib import Path
import hashlib
import json
import sys
import itertools
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent
sys.path.insert(0,str(D/'_deps'))
from shapely.geometry import shape, box
from shapely.ops import transform, unary_union
from shapely import make_valid, dwithin, prepare
from pyproj import Transformer, Geod

CRS = '+proj=laea +lat_0=22 +lon_0=80 +datum=WGS84 +units=m +no_defs'
FORWARD = Transformer.from_crs('EPSG:4326',CRS,always_xy=True)
BACK = Transformer.from_crs(CRS,'EPSG:4326',always_xy=True)
GEOD = Geod(ellps='WGS84')


def verify():
    for line in (D/'manifest.txt').read_text().splitlines():
        expected,name = line.split()
        assert hashlib.sha256((D/name).read_bytes()).hexdigest() == expected,name


def polygons():
    data = json.loads((D/'raw/states.geojson').read_text())
    assert len(data['features']) == 36
    geometries, audit = {}, []
    for feature in data['features']:
        props = feature['properties']
        name = props['shapeName']
        g = shape(feature['geometry'])
        assert name not in geometries and not g.is_empty
        valid = g.is_valid
        if not valid:
            g = make_valid(g)
        assert g.is_valid and g.geom_type in ['Polygon','MultiPolygon']
        geometries[name] = g
        audit.append(dict(source_name=name,shape_id=props['shapeID'],shape_iso=props['shapeISO'],
                          initially_valid=valid,geometry_type=g.geom_type,vertices=sum(len(p.exterior.coords) for p in ([g] if g.geom_type=='Polygon' else g.geoms))))
    geometries['NCT of Delhi'] = geometries.pop('Delhi')
    geometries['Andhra Pradesh'] = unary_union([geometries['Andhra Pradesh'],geometries.pop('Telangana')])
    names = pd.read_csv(D.parent/'borders.csv').state.tolist()
    assert len(names) == 28 and set(names).issubset(geometries)
    return {n:transform(FORWARD.transform,geometries[n]) for n in names},pd.DataFrame(audit)


def centroid_distances(points):
    rows=[]
    for a,b in itertools.combinations(points.index,2):
        p,q=points.loc[a],points.loc[b]
        rows.append(dict(a=a,b=b,centroid_km=GEOD.inv(p.lon,p.lat,q.lon,q.lat)[2]/1000,
                         interior_km=GEOD.inv(p.interior_lon,p.interior_lat,q.interior_lon,q.interior_lat)[2]/1000))
    return pd.DataFrame(rows)


def main():
    verify()
    out = D/'results'
    out.mkdir(exist_ok=True)
    geometries,audit = polygons()
    audit.to_csv(out/'feature_audit.csv',index=False)
    points = []
    for name,g in geometries.items():
        c = g.centroid
        r = g.representative_point()
        lon,lat = BACK.transform(c.x,c.y)
        rlon,rlat = BACK.transform(r.x,r.y)
        assert 65<lon<100 and 5<lat<38 and g.is_valid and not g.is_empty
        points.append(dict(state=name,area_km2=g.area/1e6,lon=lon,lat=lat,interior_lon=rlon,interior_lat=rlat,centroid_inside=g.covers(c)))
    points = pd.DataFrame(points).set_index('state')
    points.to_csv(out/'state_locations.csv')
    centroid_distances(points).to_csv(out/'centroid_pairs.csv',index=False)
    borders = pd.read_csv(D.parent/'borders.csv',keep_default_na=False)
    code_to_name = dict(zip(borders.code,borders.state))
    edges = {frozenset((r.state,code_to_name[n])) for r in borders.itertuples() for n in r.neighbors.split()}
    for g in geometries.values():
        prepare(g)
    pairs = []
    for a,b in itertools.combinations(geometries,2):
        p,q = points.loc[a],points.loc[b]
        km = GEOD.inv(p.lon,p.lat,q.lon,q.lat)[2]/1000
        interior = GEOD.inv(p.interior_lon,p.interior_lat,q.interior_lon,q.interior_lat)[2]/1000
        # Distances/overlaps in local equal-area meters diagnose topology, not travel.
        g,h = geometries[a],geometries[b]
        # A bounding-box lower bound is cheap; exact minimum polygon distance
        # is unnecessary. Use the full-resolution threshold predicate instead.
        min_km = box(*g.bounds).distance(box(*h.bounds))/1000
        near = bool(dwithin(g,h,1000))
        intersects = g.intersects(h)
        overlap = g.intersection(h).area/1e6 if intersects else 0.
        shared = g.boundary.intersection(h.boundary).length/1000 if intersects else 0.
        pairs.append(dict(a=a,b=b,centroid_km=km,interior_km=interior,bounding_box_lower_bound_km=min_km,
                          within_1km_full_resolution=near,shared_boundary_km=shared,overlap_km2=overlap,pilot_edge=frozenset((a,b)) in edges))
        if len(pairs)%50==0:
            print('Polygon audit pairs completed',len(pairs),flush=True)
    pairs = pd.DataFrame(pairs)
    assert len(pairs)==378 and (pairs.centroid_km>0).all()
    assert GEOD.inv(0,0,1,0)[2]/1000 > 111 and GEOD.inv(0,0,1,0)[2]/1000 <112
    pairs.to_csv(out/'polygon_pairs.csv',index=False)
    discrepancies = pairs[(pairs.pilot_edge & ~pairs.within_1km_full_resolution) | (~pairs.pilot_edge & (pairs.shared_boundary_km>1))]
    discrepancies.to_csv(out/'graph_discrepancies.csv',index=False)
    print('Initially invalid features',(~audit.initially_valid).sum())
    print('Centroids outside',points.index[~points.centroid_inside].tolist())
    print('Graph discrepancies\n',discrepancies.to_string(index=False))
    print('Largest polygon overlaps\n',pairs.nlargest(5,'overlap_km2')[['a','b','overlap_km2']].to_string(index=False))
    # Diagnostic map is not an authoritative boundary depiction.
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax = plt.subplots(figsize=(8,9))
    for name,g in geometries.items():
        for poly in ([g] if g.geom_type=='Polygon' else g.geoms):
            x,y = poly.exterior.xy
            ax.plot(np.array(x)/1000,np.array(y)/1000,color='#667085',linewidth=.4)
        p = g.centroid
        ax.scatter(p.x/1000,p.y/1000,s=10,color='#2563eb')
        code = borders.loc[borders.state==name,'code'].iloc[0]
        ax.text(p.x/1000,p.y/1000,code,fontsize=7)
    ax.set_aspect('equal');ax.axis('off')
    ax.set_title('Geographic input audit: state area centroids',loc='left')
    fig.text(.08,.04,'DataMeet via geoBoundaries; CC BY 2.5 India.\nAP includes Telangana. Diagnostic geography; boundaries have source limitations.',fontsize=8)
    fig.savefig(out/'centroid_audit.png',dpi=160,bbox_inches='tight');plt.close(fig)


if __name__=='__main__':
    main()
