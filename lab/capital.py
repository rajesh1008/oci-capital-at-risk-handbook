"""Synthetic teaching cases only. Inputs in millions, rates as fractions."""
from fractions import Fraction as F
import sqlite3
from itertools import product
from pathlib import Path
from collections import Counter
from typing import NamedTuple

def pool(x, permission=True):
    if permission is not True:
        raise ValueError('netting authority')
    return max(0,x+F(5,4))-max(0,x-2)

def election(advanced, filed, child, *, eligible_record=True, event=False):
    if type(advanced)!=bool or event is not False or eligible_record is not True:
        raise ValueError('history')
    if advanced:
        if filed is True: raise ValueError('ineligible')
        return 'outside'
    if type(filed)!=bool or child is not filed: raise ValueError('filing')
    return 'lake' if filed else 'ridge'

def debt(route, price, sold=0, tax=F(1,4), cost=100, nonfv=0, fv=0):
    """CET1, adjustment, retained security exposure. Excludes proceeds RWA."""
    if route not in ('lake','ridge') or not 0<=sold<=1 or not 0<=tax<=1 or min(price,cost)<0:
        raise ValueError('scope')
    mark=price-cost
    gain=mark*(1-tax)
    adj=-nonfv
    exposure=price*(1-sold)
    if route=='lake':
        adj-=fv+gain*(1-sold)
        exposure-=mark*(1-sold)
    return 600+gain+nonfv+fv+adj,adj,exposure

def assess(c,r,n,d):
    if min(r,d)<=0: raise ValueError('denominator')
    fall=10000*(F(c,r)-F(n,d))
    gap=n-F(1188,10000)*d
    return fall,gap,fall>=F(1188,100),gap<0

SCOPE=('D','2026-09-10','1600','USDm','Sable2')
class Return(NamedTuple):
    ref:str
    minute:int
    amount:int
    scope:tuple=SCOPE
    replaces:str=''
    confirmed:bool=True

R1=Return('R1',13,5040)
G6=Return('G6',22,5020,('G',)+SCOPE[1:])
R2=Return('R2',26,5050,replaces='R1')
def packet(rows=(R1,G6,R2),cut=30):
    """B4 and N3 fixed. Minute is within 16 UTC. Only the exercise revision chain."""
    if not 11<=cut<=59: raise ValueError('cut')
    seen={}
    for row in rows:
        if row.minute>cut or row.scope!=SCOPE: continue
        if row.ref in seen and seen[row.ref]!=row: raise ValueError('conflict')
        seen[row.ref]=row
    if 'R1' not in seen or set(seen)-{'R1','R2'} or seen['R1'].replaces:
        raise ValueError('missing base or unexpected version')
    row=seen.get('R2',seen['R1'])
    if row.ref=='R2' and (row.replaces!='R1' or row.minute<seen['R1'].minute):
        raise ValueError('lineage')
    if row.confirmed is not True: raise ValueError('N3 hold')
    return row.ref,assess(600,5000,600,row.amount)

# Reserve/Liquidity, dollar/euro, Gross/Net, Before/After, Instant/Day, Sable/Tide
def registry():
    result={}
    for p,c,o,t,h,s in product('RL','UE','GN','BA','ID','ST'):
        key=p+c+o+t+h+s
        reasons=('C' if p+c=='LE' else '')+('H' if h+s=='IT' else '')
        if reasons: state='excluded'
        elif key=='RUGBDT': state='unknown'
        elif p+c+o=='REN': state='missing'
        elif p+c+o+t=='LUNA': state='pending'
        else: state='approved'
        result[key]=(state,reasons)
    return result

def allowed():
    return {a+b+c for a in ('RU','RE','LU') for b in ('GB','GA','NB','NA')
            for c in ('IS','DS','DT')}

def reconcile():
    root=Path(__file__).parent
    db=sqlite3.connect(':memory:')
    try:
        db.executescript('CREATE TABLE inventory(k TEXT PRIMARY KEY,state TEXT,reason TEXT);'
                         'CREATE TABLE jobs(attempt TEXT PRIMARY KEY,k TEXT);')
        db.executemany('INSERT INTO inventory VALUES(?,?,?)',[(k,*v) for k,v in registry().items()])
        import csv
        with open(root/'receipts.csv') as f:
            db.executemany('INSERT INTO jobs VALUES(:attempt,:k)',csv.DictReader(f))
        return db.execute((root/'coverage.sql').read_text()).fetchall()
    finally:
        db.close()

if __name__=='__main__':
    print('CBA delta assets, liabilities, equity',-1-2045+89,153-3-2079+35,78713-78776)
    print('CBA numerator and deferred tax',78713-17746,2599-64+798)
    for x in [-2,0,3]:
        print('pool',x,'delta',pool(x),'capital',F('589.50')-pool(x))
    for choice in (True,False):
        route=election(False,choice,choice)
        for q in (0,F(1,4),1):
            print(route,'sold',q, 'CET1,adjustment,remaining exposure',*debt(route,92,q))
    for d in (4992,4994,5000):
        bp=assess(600,5000,594,d)[0]
        print('Ridge',d,bp,'10.10 watch',bp>=F('10.10'))
    for cut in (20,30):
        name,v=packet(cut=cut)
        print('cut',cut,name,*v)
    for row in (R2._replace(confirmed=False),R2._replace(replaces='G6')):
        try: packet([R1,row])
        except ValueError as err: print('rejected',err)
        else: raise AssertionError('missing rejection')
    print('K',*[tuple(map(str,assess(240,2000,240,d))) for d in (2019,2021)])
    reg=registry()
    assert {k for k,v in reg.items() if not v[1]}==allowed()
    print('inventory',sorted(Counter(v[0] for v in reg.values()).items()))
    print('exceptions',reconcile())
