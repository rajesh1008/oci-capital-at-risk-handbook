"""Export the fictional schedule and a separate, deliberately empty owner sheet."""
from pathlib import Path
from capital import registry
import csv
here=Path(__file__).resolve().parent.parent/'evidence'
fields='entity date observed_utc policy variant applicability exclusions inputs approval evidence owner status'.split()
with (here/'V1.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(fields)
    for key,(state,reason) in sorted(registry().items()):
        appl,inputs,approval,evidence,owner={
          'excluded':('no','n/a','n/a',reason,'policy'),
          'unknown':('unknown','unchecked','hold','U1','overnight risk'),
          'missing':('yes','missing','hold','M1','hedge data'),
          'pending':('yes','present','awaiting','tax allocation','independent signatory'),
          'approved':('yes','present','calculate','V1 schedule','operator')}[state]
        w.writerow(['Alder D','2026-09-10','16:30','V1',key,appl,reason,inputs,approval,evidence,owner,state])
with (here/'owner_request_blank.csv').open('w') as f:
    csv.writer(f).writerow(fields+['effective_from','effective_to','authority_version','receipt_ref','challenge_ref'])
with (here/'V1.csv').open() as f:
    rows=list(csv.DictReader(f))
assert len(rows)==len({r['variant'] for r in rows})==64
assert [r['variant'] for r in rows if r['applicability']=='unknown']==['RUGBDT']
print('Synthetic V1',len(rows),'variants. Owner sheet empty.')
