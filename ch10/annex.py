"""Alder D, 10 Sep 2026. Single-day UTC times in HHMMSS. Euro units in EUR 10,000."""
from datetime import datetime
from typing import NamedTuple
import sqlite3,json

def clock(s):
    if not isinstance(s,str) or len(s)!=6 or not s.isdigit():
        raise ValueError('clock')
    return datetime.strptime(s,'%H%M%S').time()

def status(at,known,start='090000',end='170000',verify='163600',conflict=False):
    obs,cut,lo,hi,v=map(clock,(at,known,start,end,verify))
    if lo>=hi or v<clock('163400'): raise ValueError('sequence')
    if not lo<=obs<hi or cut<clock('163400'): return 'unresolved'
    if cut<v:return 'received'
    if conflict and cut>=clock('163900'):return 'disputed'
    if v>clock('164100') or cut<clock('164100'):return 'pending'
    return 'approved'

class Output(NamedTuple):
    key:str
    amount:int
    ref:str
    attempt:str='E3'
    unit:str='EUR10k'
    observation:str='2026-09-10T16:00Z'
    inputs:str='PAIR-V1'
pair=(Output('REGBDS',480,'gross3'),Output('REGADS',360,'tax3'))

def database():
    db=sqlite3.connect(':memory:')
    db.execute('CREATE TABLE accepted(scope TEXT PRIMARY KEY, payload TEXT NOT NULL)')
    return db

def accept(db,rows,drop=False):
    # This exercise fixes the authorised amount, one observation and one input snapshot.
    if len(rows)!=2 or {a.key for a in rows}!={'REGBDS','REGADS'}:
        raise ValueError('membership')
    if len({a.attempt for a in rows})!=1 or len({a.ref for a in rows})!=2:
        raise ValueError('identity')
    for a in rows:
        if not a.attempt or not a.ref or (a.observation,a.unit,a.inputs)!=('2026-09-10T16:00Z','EUR10k','PAIR-V1'):
            raise ValueError('basis')
    amounts={a.key:a.amount for a in rows}
    if amounts['REGBDS']!=480 or amounts['REGBDS']-amounts['REGADS']!=120:
        raise ValueError('bridge')
    payload=json.dumps(sorted(rows))
    key='D/2026-09-10/1600/PAIR-V1'
    with db:
        db.execute('INSERT OR IGNORE INTO accepted VALUES(?,?)',(key,payload))
        if db.execute('SELECT payload FROM accepted WHERE scope=?',(key,)).fetchone()[0]!=payload:
            raise ValueError('different result references')
    if drop:raise TimeoutError('acknowledgement lost')
    return key

def demo():
    for t in ['163000','163400','163559','163600','164100']:
        print(t,status('160000',t))
    db=database()
    try:
        for bad in (pair[:1],(pair[0],pair[1]._replace(observation='2026-09-09T16:00Z'))):
            try:accept(db,bad)
            except ValueError as err:print('held',err)
            else:raise AssertionError
        try:accept(db,pair,True)
        except TimeoutError as e:print(e)
        print('retry',accept(db,pair))
        print('accepted pairs',db.execute('SELECT count(*) FROM accepted').fetchone()[0])
    finally:db.close()
if __name__=='__main__':demo()
