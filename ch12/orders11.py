"""Replay authorised desk shares for the two fixed S41 intervals, separate from designation."""
from datetime import datetime,timezone
from pathlib import Path
import csv
from scenario import allocate
R1='2026-10-08T16:15Z'
R2='2026-10-09T09:15Z'
def at(x):
    t=datetime.strptime(x,'%Y-%m-%dT%H:%MZ')
    return t.replace(tzinfo=timezone.utc)
def read():
    with open(Path(__file__).with_suffix('.csv')) as f:return list(csv.DictReader(f))
def resolve(records,cut,marks=(1000,1900,2000)):
    nodes=[at(f'2026-10-08T{h}:00Z') for h in ('08','12','16')]
    slots={pair:{} for pair in zip(nodes,nodes[1:])}
    known=set()
    for r in records:
        if at(r['received_utc'])>at(cut):continue
        k=r['order']
        if k in known:raise ValueError('duplicate')
        known.add(k)
        period=at(r['start_utc']),at(r['end_utc'])
        if period not in slots:raise ValueError('unexpected interval')
        if at(r['approved_utc'])>min(period[0],at(r['received_utc'])):
            raise ValueError('unsupported effective time')
        slots[period][k]=r
    versions=[]
    weights=[]
    for group in slots.values():
        if not group:raise ValueError('gap')
        superseded={r['replaces'] for r in group.values() if r['replaces']}
        active=group.keys()-superseded
        if len(active)!=1:raise ValueError('conflict')
        head=next(iter(active))
        seen=set()
        cursor=head
        while cursor:
            if cursor not in group or cursor in seen:raise ValueError('lineage')
            seen.add(cursor)
            old=group[cursor]['replaces']
            if old and (old not in group or at(group[old]['approved_utc'])>=at(group[cursor]['approved_utc'])):
                raise ValueError('lineage')
            cursor=old
        if seen!=group.keys():raise ValueError('orphan')
        versions.append(head)
        weights.append(tuple(int(group[head][name]) for name in ('cedar_pct','brick_pct')))
    amounts,bad,flag=allocate(weights,marks)
    if bad:raise ValueError('shares')
    return versions,amounts,1200-amounts[0],flag
if __name__=='__main__':
    for cut in (R1,'2026-10-09T08:59Z','2026-10-09T09:00Z',R2):
        print(cut,resolve(read(),cut))
    for edit in ({'approved_utc':'2026-10-09T08:30Z'},{'replaces':''},{'brick_pct':'60'}):
        records=read()
        records[-1].update(edit)
        try:resolve(records,R2)
        except ValueError as e:print('blocked',edit,e)
        else:raise AssertionError('accepted defect')
