"""Check whether the frozen migration workbook supplies Karnataka district ties."""
import json
import sys
from collections import Counter
from openpyxl import load_workbook
from audit_karnataka import D

sys.path.insert(0,str(D.parent))
import run as pilot

if __name__=='__main__':
    pilot.verify()
    book=load_workbook(pilot.RAW/'migration.xlsx',read_only=True,data_only=True)
    codes=Counter();names=set();origins=set()
    for row in book['D-02'].iter_rows(min_row=6,values_only=True):
        if row[1]!='29':continue
        codes[row[2]]+=1;names.add(row[3])
        if row[5:7]==('Total','Total'):origins.add(row[4])
    book.close()
    result={'state_code':'29','destination_district_codes':dict(codes),'destination_area_names':sorted(names),
            'origin_labels':sorted(origins),'district_pair_network_available_in_this_file':False}
    assert codes=={'000':501} and names=={'State - KARNATAKA (29)'}
    (D/'results/migration_granularity.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Frozen workbook has 501 Karnataka rows, all district 000: no district destination network.')
