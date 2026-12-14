"""Exact classroom examples. Run with Python 3 in any working directory."""
from fractions import Fraction as F
from pathlib import Path
from math import exp,log
import csv,sqlite3
root=Path(__file__).parent
def birch(cap=600000,quote=95,limit=4800000,blocks=1200000):
    if cap is None or not 0<=cap<=600000 or not quote<=F('99.5'):raise ValueError('terms')
    base=F(blocks,2)
    end=(100-quote)*blocks
    def net(x):return x-min(cap,F(3,20)*x)
    o,s=net(base),net(end)
    return end-base,o,s,s-o,limit-(s-o)
def grid():
    # common capacity in dollars, precomputed gross and eligible benefit
    lo,hi=6000000,0
    for c in range(600001):
        f=(6000000-min(c,900000))-(600000-min(c,90000))
        assert f==(5400000 if c<=90000 else 5490000-c)
        lo=min(lo,f);hi=max(hi,f)
    return lo,hi
def assignments(events):
    received={}
    for eid,k,worker,src,value in events:
        data=k,worker,src,value
        if eid in received and received[eid]!=data:raise ValueError('identity')
        received[eid]=data
    db=sqlite3.connect(':memory:')
    try:
        db.executescript('CREATE TABLE target(packet,k,worker,src,PRIMARY KEY(packet,k));CREATE TABLE claims(packet,event_id PRIMARY KEY,k,worker,src,amount);')
        db.executemany("insert into target values('B6',?,?,'H18Q18')",[(k,'one' if k=='G' else 'two') for k in 'GOSFR'])
        db.executemany("insert into claims values('B6',?,?,?,?,?)",[(m,*a[:3],str(a[3])) for m,a in received.items()])
        return db.execute((root/'assign.sql').read_text(),{'p':'B6'}).fetchall()
    finally:db.close()
def quay(retest=False,cut=1620,withdrawn=False):
    with (root/('quay_retest.csv' if retest else 'quay.csv')).open() as f:r=next(csv.DictReader(f))
    if withdrawn and cut<(1621 if retest else 1625):
        return ('hold','owner' if retest else 'unit','B unassessed')
    assert r['unit']=='USD/100'
    p=F(r['own_USDm'])/100
    a,b,t=map(F,[r['base'],r['stress'],r['tax']])
    o,s=[p*(price-100)*(1-t) for price in (a,b)]
    loss=o-s
    assert loss==p*(a-b)*(1-t)
    incidents=set()
    for msg in (r['notification_1'],r['notification_2']):
        if loss>=F(r['limit_A']):incidents.add((r['entity'],r['date'],'A','N'))
    assert r['limit_B']==''
    return o,s,loss,len(incidents),'B unassessed'

def price(amount,years,y,mode='effective'):
    if type(years)!=int or years<=0 or y is None:raise ValueError('term')
    if mode=='continuous':return float(amount)*exp(-float(y)*years)
    if mode!='effective' or y<=-1:raise ValueError('convention')
    return F(amount)/(1+F(y))**years
def pv(rows,factors):
    seen=set();out={}
    if not rows:raise ValueError('empty')
    for key,date,amount in rows:
        if key in seen or date not in factors or factors[date]<=0:raise ValueError('cash or factor')
        seen.add(key);out[key]=amount*factors[date]
    return out
elm=[('c1',1,5),('c2',2,5),('red',2,100)]
def fit():
    lo,hi=F(94,100),F(95,100)
    for _ in range(70):
        x=(lo+hi)/2
        if 5*x+105*x*x<F('99.30'):lo=x
        else:hi=x
    return x
def ash():
    rows=[('coupon',1,3),('final',3,103)]
    return tuple(sum(pv(rows,{1:F(a,1000),3:F(b,1000)}).values()) for a,b in [(990,955),(980,930)])
def cash(factor,received,due):
    if received<0 or due<0 or received+due!=3:raise ValueError('coupon location')
    return 103*factor+received+due
def bumps(step=F(1,10000),shock=F(1,50)):
    if step<=0:raise ValueError('step')
    low,base,high,exact=[price(121,2,F(1,10)+i) for i in (-step,0,step,shock)]
    slope=(high-low)/(2*step)
    curve=(high+low-2*base)/step**2
    linear=base+shock*slope
    return slope,curve,linear,linear+shock**2*curve/2,exact
def demo():
    print('B6 USD G O S F R')
    for q in (95,96,97):print(q,*birch(quote=q))
    print('range',grid())
    print('missing R, F repeated, O stale',assignments([(i,k,'one' if k=='G' else 'two','H17Q17' if k=='O' else 'H18Q18',v) for i,(k,v) in enumerate(zip('GOSFF',birch()[:4]+birch()[3:4]))]))
    for t in (False,True):print('exam',t,quay(t,1620,True),quay(t,1625,True))
    print('Cedar changed label',price(121,2,.1,'continuous'),'converted',price(121,2,log(1.1),'continuous'))
    x=fit()
    print('Elm',float(x),float(5*x),float(105*x*x))
    print('Ash',*ash(),'wealth',cash(F(955,990),3,0),cash(F(94,100),3,0))
    for h in (F(1,10000),F(1,100)):
        print('bump',h,*map(float,bumps(h)))
    for threshold in (3540000,3538000):
        print('watch',threshold,[(100-p)*1000000>=threshold for p in bumps()[2:]])
if __name__=='__main__':demo()

from math import sqrt
def package_move(i,j):
    u,v=1/.96,sqrt(1/.9)
    payment=5+210*u**2/v**3
    return (5-payment)/(u+i)+105/(v+j)**2-((5-payment)/u+105/v**2)
def middle(a,b,w=.5,method='log',missing_promised=False):
    if not 0<=w<=1 or min(a,b)<=0 or missing_promised:raise ValueError('coverage')
    if method=='log':return 100*exp((1-w)*log(a)+w*log(b))
    if method=='line':return 100*((1-w)*a+w*b)
    raise ValueError('method')
if __name__=='__main__':
    for i,j in [(.01,.01),(.001,.001),(-.01,.01),(.01,-.01)]:print('package',i,j,package_move(i,j))
    for method in ('log','line'):
        p,u,v,j=[middle(a,b,method=method) for a,b in [(.96,.90),(.95,.90),(.96,.88),(.95,.88)]]
        print(method,p,u,v,j,'residual',j-u-v+p)

from datetime import date,timedelta
def fell(calendar):
    begin,obs,end=date(2026,7,31),date(2026,9,30),date(2027,1,31)
    pay=end
    while True:
        if type(calendar.get(pay.isoformat()))!=bool:raise ValueError('calendar gap')
        if calendar[pay.isoformat()]:break
        pay+=timedelta(days=1)
    return F(3*(obs-begin).days,(end-begin).days),pay.isoformat(),3*.98**((pay-obs).days/123)
def wick(units):
    if type(units)!=int or not 0<=units<=400000:raise ValueError('unconfirmed units')
    base,stress=[sum(pv([('P',1,40000000),('I',1,2*units)],{1:F(i,100)}).values()) for i in (98,95)]
    loss=base-stress
    return base,stress,loss,loss>=1210000
if __name__=='__main__':
    for flag in (True,False):print('Fell',*fell({'2027-01-31':False,'2027-02-01':flag,'2027-02-02':True}))
    for u in [0,100000,166666,166667,200000,400000]:print('Wick',u,*wick(u))
