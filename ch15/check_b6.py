"""Compare separately supplied expected assignments with the SQL test and a stray delivery."""
from workbench import assignments,root
import csv
with (root/'b6_catalogue.csv').open() as f:rows=list(csv.DictReader(f))
expected=[(r['output'],r['output'],r['producer'],r['source'],'coverage only') for r in rows if r['status']=='required']
assert [r['output'] for r in rows if r['status']=='unknown']==['M7']
assert assignments(expected)==[(k,1,1) for k in 'FGORS']
print('authorised rows',assignments(expected))
bad=assignments(expected+[('Jx','M7','two','H18Q18','diagnostic')])
assert ('M7',1,0) in bad
print('stray delivery',bad)
