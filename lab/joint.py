"""Private synthetic exercises. No external access. Integer seconds or minutes per case."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
from itertools import groupby
import sqlite3
BASE=Path(__file__).resolve().parent

def query(name,edit='',**params):
    ddl,q=(BASE/(name+'.sql')).read_text().split('-- query')
    db=sqlite3.connect(':memory:')
    try:
        db.row_factory=sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        db.executescript(ddl+edit) # local, trusted test fixture only
        return list(map(dict,db.execute(q,params)))
    finally:db.close()

@dataclass(frozen=True)
class Grant:
    name:str
    signed:int
    arrived:int
    start:int
    end:int
    level:int
    chair:bool|None=True
    duty:str='Sound-B2'
G8=Grant('G8',780,840,900,2100,275)
G9=Grant('G9',1260,1300,1320,1800,255)
TREE={'Sound':['South'],'South':['Trust'],'Outer':['North'],'Inner':['North'],'North':['Trust']}

def select(t,cut=2400,grants=(G8,G9),links=TREE,owner='South',branch='Sound',loss=260,complete=True):
    path=[]
    invalid=[]
    def result(reason,level=None,refs=()):
        return dict(path=path,reason=reason,level=level,refs=sorted(refs),rejected=invalid,
                    check=None if level is None else loss>=level)
    node=branch
    while node!='Trust':
        if node in path:
            path.append(node)
            return result('cycle')
        path.append(node)
        up=links.get(node,[])
        if len(up)!=1:return result('missing parent' if not up else 'multiple parents')
        node=up[0]
    path.append(node)
    if len(path)!=3 or path[1]!=owner or owner not in ('North','South'):return result('owner or path')
    if not complete:return result('incomplete register')
    if owner=='North':return result('B1',300)
    active=[]
    for g in grants:
        if g.arrived>cut or not g.start<=t<g.end:continue
        if (g.chair is False or g.duty!='Sound-B2' or branch!='Sound' or g.start<g.signed
            or g.end-g.start>1800 or not 0<g.level<=280):
            invalid.append(g.name)
        else:active.append(g)
    refs=[g.name for g in active]
    if any(g.chair is None for g in active):return result('appointment',refs=refs)
    if len(active)>1:return result('overlap',refs=refs)
    if active:return result(active[0].name,active[0].level,refs)
    return result('B2',250)

def linton(data=(420,390,400,180,410)):
    if len(data)!=5 or None in data:raise ValueError('office coverage')
    return [i>=400 for i in data],[data[i]>380 for i in (0,4)],sum(data),sum(data)>=1800

def signed(magnitude,direction):
    if (direction not in ('loss','gain','flat') or magnitude<0
        or (magnitude==0)!=(direction=='flat')):raise ValueError('magnitude and side')
    return -magnitude if direction=='gain' else magnitude

def oriented(value,definition):
    if definition not in ('loss','change'):raise ValueError('orientation')
    return value if definition=='loss' else -value

# Independent copies of office returns in P7, P8. Minutes from the applicable close.
SEED="""INSERT INTO delivery VALUES
(1,'P7','Orchard','C1','a',9400,10),(2,'P7','Orchard','R1','b',10200,10),
(3,'P7','Orchard','S1','c',9600,10),(4,'P7','Mill','C1','d',10300,10),
(5,'P7','Mill','R1','e',9200,10),(6,'P7','Mill','S1','f',9500,10),
(7,'P8','Orchard','C1','g',9100,10),(8,'P8','Orchard','R1','h',10100,10),
(9,'P8','Orchard','S1','i',9700,10),(10,'P8','Mill','C1','j',10200,10),
(11,'P8','Mill','R1','k',8700,10),(12,'P8','Mill','S1','l',9500,10);"""
def cube(pack,edit='',cut=60,limit=850000):
    if pack not in ('P7','P8'):raise ValueError('pack')
    cells=query('joint',SEED+edit,pack=pack,cut=cut)
    totals={}
    gaps=[]
    for key,group in groupby(cells,key=lambda r:r['sid']):
        pair=list(group)
        for r in pair:
            if r['status']!='accepted':gaps.append((key,r['asset'],r['status'],r['sources']))
            else:r['loss']=F(r['principal']*(10000-r['price']),10000)
        if len(pair)==2 and all('loss' in r for r in pair):totals[key]=sum(r['loss'] for r in pair)
    if len(cells)!=6:raise ValueError('inventory')
    bound=max(totals.values(),default=None)
    return dict(totals=totals,largest_complete=bound,maximum=None if gaps else bound,
                review=True if bound is not None and bound>=limit else None if gaps else False,
                winners=[] if gaps else [k for k,v in totals.items() if v==bound],gaps=gaps,cells=cells)

def clay(lo,hi):
    if lo>hi or not isinstance(lo,int) or not isinstance(hi,int):raise ValueError('whole cents')
    span=800000
    low,high=[600000+800*(10000-p) for p in (hi,lo)]
    return (low,high),(max(span,low),max(span,high))

def away(x=0,accrued=20):
    return [1000-home+F((1000+accrued+x)*90-(local+accrued+x)*rate,100)
            for home,local,rate in [(990,1040,80),(924,940,95),(970,990,90)]]

def breakwater(cut,flood=1290,require_all=False):
    packet={'Ebb':(1620,2,1610,3),'Flood':(1910,4,flood,7),'Slack':(1820,11,1340,5)}
    seen={k:3500-a-b for k,(a,u,b,v) in packet.items() if max(u,v)<=cut}
    return seen,len(seen)<3,(not require_all or len(seen)==3) and any(v>=300 for v in seen.values())

# O1 V1 exists before D1. Exercise restricted to a ready start, then supported positives.
SLIPS=[('D1',1,2,300,'Flood',False),('D2',1,2,300,'Flood',False),
       ('D3',1,3,340,'Slack',True),('D4',2,1,300,'Flood',True)]
def episodes(deliveries=SLIPS):
    evidence={}
    work=[]
    faults=[]
    current={}
    receipts=[]
    for ref,obs,ver,amt,state,complete in deliveries:
        receipts.append(ref)
        key=obs,ver
        data=amt,state,complete
        if key in evidence:
            if evidence[key]!=data:faults.append(ref)
            continue
        if amt<300:raise ValueError('recovery rule needed')
        evidence[key]=data
        if obs in current and current[obs]>ver:continue
        if not work:work.append(('open',key))
        elif obs==work[0][1][0] and data!=evidence[obs,current[obs]]:
            work.append(('amend',key))
        current[obs]=ver
    return dict(receipts=receipts,versions=evidence,work=work,faults=faults,
                latest=evidence[max(evidence)] if evidence else None)

if __name__=='__main__':
    for row in query('grants',cut=2400):print(row,select(row['t']))
    print(Counter(select(t)['reason'] for t in range(600,2400)))
    print(linton(),linton((380,390,400,590,0)))
    for p in ('P7','P8'):
        for edit in ('',"DELETE FROM delivery WHERE asset='Mill' AND sid='C1';"):
            print(p,cube(p,edit))
    for bounds in [(10100,10400),(9700,10400),(9687,9688),(9500,9600)]:print(bounds,clay(*bounds))
    print('FX',away(),away(50),away(accrued=0))
    for cut in [5,7,11]:print(cut,breakwater(cut))
    print(episodes())
