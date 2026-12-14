"""Offline one-lot draft desk. UTC timestamps at minute resolution."""
from pathlib import Path
from decimal import Decimal as D, InvalidOperation
import sqlite3, json
ROOT=Path(__file__).parent
DAY='2026-09-10'
CUT=DAY+'T16:30Z'
def seed():
    db=sqlite3.connect(':memory:')
    db.row_factory=sqlite3.Row
    for f in ('schema.sql','seed.sql'):
        db.executescript((ROOT/f).read_text())
    return db
class Hold(Exception): pass
def number(x,reason):
    try: v=D(str(x))
    except InvalidOperation: raise Hold(reason) from None
    if not v.is_finite() or v<0: raise Hold(reason)
    return v
def read_variant_registry(db,key,day,cut):
    rows=db.execute((ROOT/'get.sql').read_text(),dict(key=key,day=day,close=day+'T16:00Z',cut=cut)).fetchall()
    if not rows: raise Hold('unknown variant')
    if len(rows)!=1: raise Hold('ambiguous join')
    return dict(rows[0])
def validate_positions(r):
    if not r['lot'] or not number(r['face_m'],'holding'): raise Hold('holding')
    if (r['currency'],r['shock_horizon'],r['offset_mode'],r['denominator'],r['jurisdiction'],r['scenario_id'])!=('USD','instant','single','after-tax USD m','DOM','S2'): raise Hold('scope')
    if not r['base_id'] or not r['stress_id']: raise Hold('missing or stale quote')
    if r['bu']!=r['su'] or r['bu']!='clean USD/100': raise Hold('price basis')
def stress_value(r):
    return (number(r['shock'],'price')-number(r['base'],'price'))*D(r['face_m'])/100
def map_recognition(r,change):
    if r['recognition_basis']!='full OCI': raise Hold('classification')
    rate=number(r['benefit'],'tax')
    if rate>1: raise Hold('tax')
    return max(D(0),-change)*(1-rate)
def test_limit(loss,limit,inclusive):
    bound=number(limit,'no valid limit')
    if inclusive not in (0,1): raise Hold('comparator')
    hit=loss>=bound if inclusive else loss>bound
    return dict(status='BREACH' if hit else 'WITHIN',headroom=bound-loss,
                utilisation=100*loss/bound if bound else None)
def draft_alert(out):
    return {**out,'release':'DRAFT ONLY','owner': 'Risk officer' if out['status']!='UNASSESSED' else 'Control desk',
            'capital':'WITHHELD'}
def calculate_variant(db,key='V1',day=DAY,cut=CUT):
    out=dict(variant=key,as_of=day,known_at=cut,unit='USD million',status='UNASSESSED')
    try:
        r=read_variant_registry(db,key,day,cut)
        out['evidence']=r
        validate_positions(r)
        out['signed_move']=stress_value(r)
        out['eligible_loss']=map_recognition(r,out['signed_move'])
        out.update(test_limit(out['eligible_loss'],r['limit_m'],r['inclusive']))
        if r['exception_expiry']: out['review']='validate waiver separately'
    except Hold as ex: out['reason']=str(ex)
    return draft_alert(out)
def record(db,draft,event,role='operator'):
    if role!='operator': raise PermissionError(role)
    if draft['status']!='BREACH': return None
    key=draft['as_of']+'/'+draft['variant']
    body=json.dumps(draft,sort_keys=True,default=str)
    with db:
        db.execute('INSERT OR IGNORE INTO incident VALUES(?,?)',(key,body))
        if db.execute('SELECT draft FROM incident WHERE id=?',(key,)).fetchone()[0]!=body:
            raise Hold('changed snapshot requires review')
        db.execute('INSERT OR IGNORE INTO receipt VALUES(?,?)',(event,key))
        if db.execute('SELECT incident_id FROM receipt WHERE event=?',(event,)).fetchone()[0]!=key:
            raise Hold('conflicting event')
    return key
if __name__=='__main__':
    db=seed()
    for tag in ('custody','market','market'):
        result=calculate_variant(db)
        record(db,result,tag)
    print(json.dumps(result,default=str,indent=2))
    for table in ('incident','receipt'):
        print(table,db.execute('SELECT count(*) FROM '+table).fetchone()[0])
