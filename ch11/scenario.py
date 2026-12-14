"""Teaching engine. All arithmetic in fractions, in millions except where marked."""
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
import sqlite3

def register(cut=9,patch=''):
    db=sqlite3.connect(':memory:')
    try:
        db.executescript(Path(__file__).with_name('register.sql').read_text())
        db.execute('insert into review values (?)',(cut,))
        if patch:db.executescript(patch) # trusted fixtures only
        rows=db.execute('select * from audit order by id').fetchall()
        extra=db.execute('select id from extra order by id').fetchall()
        sub=sum(r[-1] for r in rows if r[-1]!=None)
        total=sub if rows and not extra and all(r[3]=='ok' for r in rows) else None
        return rows,extra,sub,total
    finally:db.close()

def allocate(shares,marks=(1000,1900,2000)):
    # Same two intervals as S41. Inputs in percent and AUD thousands.
    if len(shares)!=2 or len(marks)!=3:raise ValueError('intervals')
    totals=[F(0),F(0)]
    bad=[]
    for j,weights in enumerate(shares):
        if len(weights)!=2 or None in weights:raise ValueError('coverage')
        if sum(weights)!=100 or min(weights)<0:bad.append(j)
        for k,w in enumerate(weights):totals[k]+=F((marks[j+1]-marks[j])*w,100)
    return totals,bad,None if bad else (1200-totals[0]>=550)

def gannet(q):
    if q is None:return None
    if not 0<=q<=1:raise ValueError('schedule')
    # AUD thousands
    reserve=deriv=1200
    claim=cash=0
    rows=[]
    for period,share in enumerate((q,1-q)):
        bank=deriv
        interest=2400*share
        collection=2400*period
        claim+=interest-collection
        transfer=1200*share
        cash+=bank+collection
        rows.append((deriv,bank,deriv-bank,interest,collection,claim,reserve,transfer,
                     reserve-transfer,interest+transfer,-transfer,cash))
        reserve-=transfer
        deriv-=bank
    return rows

def pair(d,x):
    # d and x are integer hundredths. Output GBP millions
    if not all(type(y)==int and y>0 for y in (d,x)):raise ValueError('level')
    return F(d*x,100),F(105,2)-F(70*x,100)
PF={'Shoal':(90,70),'Channel':(98,82),'Breakwater':(89,79),'Sound':(88,76)}
def loss(d,x):
    return 72-sum(pair(d,x))
LOSSES={k:loss(*v) for k,v in PF.items()}
def assess(required,rows,threshold,base=True):
    if not required or len(set(required))!=len(required):raise ValueError('mandate')
    cnt=Counter(k for k,v in rows)
    accepted={k:v for k,v in rows if base and k in required and cnt[k]==1 and v!=None}
    bound=max(accepted.values(),default=None)
    missing=sorted(set(required)-accepted.keys())
    extra=sorted(cnt.keys()-set(required))
    exact=None if missing else bound
    call='CALL' if bound!=None and bound>=threshold else 'HOLD' if missing else 'quiet'
    return dict(bound=bound,maximum=exact,leaders=sorted(k for k in accepted if accepted[k]==bound),
                missing=missing,extra=extra,decision=call,refer=bool(missing or extra))

def journey(levels):
    if not levels or levels[0] is None:raise ValueError('opening')
    high=levels[0]
    out=[]
    for a in levels:
        if a is None:raise ValueError('gap')
        high=max(a,high)
        out.append((levels[0]-a,high-a))
    return out

def noon(mark,strict=False):
    hit=72-mark>F('6.5') if strict else 72-mark>=F('6.5')
    sell=F(1,2) if hit else F(0)
    return (1-sell,mark*sell-(F('0.2') if hit else 0))
def replay(events,key,mark,strict=False):
    if key in events and events[key][:2]!=(mark,strict):raise ValueError('conflicting replay')
    if key not in events:events[key]=(mark,strict,noon(mark,strict))
    return events[key][2]
def finish(state,end):
    fraction,cash=state
    return fraction*end+cash

P20=[-3,-1,0,0,1,1,1,2,2,2,2,3,3,3,4,4,4,4,6,10]
def sample(values,p,kind=1):
    if not values or not 0<p<=1 or type(p) not in (int,F):raise ValueError('sample')
    s=sorted(values)
    if kind==1:
        j=p*len(s)
        return s[(j.numerator-1)//j.denominator]
    if kind!=7:raise ValueError('method')
    j=(len(s)-1)*p
    k=int(j)
    return s[k]+(j-k)*(s[min(k+1,len(s)-1)]-s[k])
def model(values,tickets,p):
    if set(values)!=set(tickets) or any(type(w)!=int or w<0 for w in tickets.values()):
        raise ValueError('membership')
    if sum(tickets.values())!=100 or not 0<p<=1 or type(p) not in (int,F):raise ValueError('mass')
    total=0
    for k in sorted(values,key=values.get):
        total+=tickets[k]
        if total>=100*p:return values[k]
def hits(p,n):
    if not 0<=p<=1 or type(n)!=int or n<0:raise ValueError('draws')
    a,b,c=1,0,0
    for _ in range(n):a,b,c=a*(1-p),a*p+b*(1-p),c+b*p
    return a,b,c

QI={'Dusk':(2,9800),'Drift':(5,9550),'Frost':(9,9450),'Gale':(12,9400)}
def inlet(cut):
    # dirty values in CAD dollars, price in cents per CAD 100 block
    accepted=[(k,80800000-(price+100)*8000) for k,(t,price) in QI.items() if t<=cut]
    return assess(list(QI),accepted,4400000)
def run():
    for s in [((70,60),(50,20)),((60,40),(50,50)),((70,30),(50,50))]:
        print('S41',s,allocate(s))
    for cut,patch in [(9,''),(7,''),(9,"insert into decision values ('z','FEE','cancel',1800,9)")]:
        print('register',cut,patch,register(cut,patch))
    rows=register()[0]
    print('bad populations',sum(r[-1] for r in rows if r[2]!=None),
          sum(r[-1] for r in rows if r[2]!=None or r[0]=='REC'))
    for q in [F(1,3),F(1,4),None]:print('Gannet',q,gannet(q))
    for k,prices in PF.items():print(k,pair(*prices),LOSSES[k])
    for skip in ['','Channel','Sound']:
        print('PF3 without',skip,assess(list(PF),[(k,v) for k,v in LOSSES.items() if k!=skip],F('5.75')))
    events={}
    for k,m in [('Flight',F('75.46')),('Hollow',F('62.25'))]:
        print(k,journey([72,m,F('66.5')]))
        for _ in range(2):print('replay',replay(events,k,m),finish(events[k][2],F('66.5')))
    for p in [90,95,99]:print('P20',p,*[sample(P20,F(p,100),k) for k in (1,7)])
    for w in [4,5,6]:
        counts={'Channel':64-w,'Breakwater':26,'Shoal':10,'Sound':w}
        print('Sound',w,model(LOSSES,counts,F('.95')),list(map(float,hits(F(w,100),20))))
    print('paired copies',float(1-F('.94')**10))
    for t in [9,15]:print('QI4',t,inlet(t))
    for f in (5,3):
        vals=[1600000]*180+[3600000]*14+[4400000]*f+[4800000]*(6-f)
        print('QI4M',f,sample(vals,F('.99')))
if __name__=='__main__':run()

def parcels(covered=50,tax=None):
    """Inlet Reserve One, entirely synthetic. CAD thousands."""
    if covered is None:return (4800,None,None,None,None,None)
    if type(covered)!=int or not 0<=covered<=80:raise ValueError('scope')
    eligible=covered*60
    benefit={'full':eligible//4,'zero':0,None:None}[tax]
    return (4800,eligible,4800-eligible,eligible>=3500,benefit,None if benefit is None else eligible-benefit)
if __name__=='__main__':
    for c in [None,50,60]:
        for t in [None,'zero','full']:print('QI reserve',c,t,parcels(c,t))
