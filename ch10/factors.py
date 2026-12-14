"""Exact small examples. Values in whole currency units unless marked millions."""
from fractions import Fraction as F
from itertools import permutations, product
from pathlib import Path
import sqlite3

C=40_200_000
G=(F(1,100),F(3,100))
I=(F(1,49),F(1,19))
X=(F(4,5),F(3,4))
def cut(at, patch=''):
    db=sqlite3.connect(':memory:')
    try:
        db.executescript(Path(__file__).with_suffix('.sql').read_text())
        db.execute('insert into decision values (?)',(at,))
        if patch: db.executescript(patch)  # trusted instructor fixtures only
        audit=list(db.execute('select * from audit order by series,message'))
        rows=list(db.execute('select * from selected order by series'))
        data={k:F(v) for k,n,v in rows if n==1}
        local=None if 'I' not in data else C/(1+data['I'])-C/(1+I[1])
        endpoint=C*X[1]/(1+I[1])
        loss=None
        if 'X' in data and data['X']<=0:raise ValueError('FX')
        if local is not None and 'X' in data:
            loss=C*data['X']/(1+data['I'])-endpoint
        return audit,rows,local,endpoint,loss,('HOLD' if loss is None else 'CALL' if loss>=2500000 else 'quiet')
    finally:db.close()

def grid(g=G,issuer=I,x=X,extra=None):
    if extra is not None:raise ValueError('all-in issuer yield already includes spread')
    if min(x)<=0:raise ValueError('FX')
    spread=[i-r for i,r in zip(issuer,g)]
    result={}
    for a,b,c in product(range(2),repeat=3):
        den=1+g[a]+spread[b]
        if den<=0:raise ValueError('discount')
        result[f'{a}{b}{c}']=F(C)*x[c]/den
    return result

def allocate(v,orders=None):
    expected=list(permutations(range(3)))
    if orders is None:orders=expected
    if sorted(orders)!=expected or set(v)!={f'{i:03b}' for i in range(8)}:
        raise ValueError('incomplete routes or grid')
    routes={}
    for p in orders:
        mask=0
        line=[F(0)]*3
        for i in p:
            before=v[f'{mask:03b}']
            mask|=4>>i
            line[i]=before-v[f'{mask:03b}']
        routes[''.join('GSX'[i] for i in p)]=line
    return routes,tuple(sum(a)/6 for a in zip(*routes.values()))

def split(v):
    # Inclusion-exclusion on non-empty subsets, independent of route order.
    terms={}
    for mask in range(1,8):
        loss=v['000']-v[f'{mask:03b}']
        terms[mask]=loss-sum(t for m,t in terms.items() if m&mask==m)
    return terms,tuple(sum(t/m.bit_count() for m,t in terms.items() if m&bit) for bit in [4,2,1])

def orchard(r=0,s=0):
    return F(400,103+r+s)+F(1040000,(105+r+s)**2)
def wattle(shortfall,opening=200000):
    end=F(shortfall,10)
    pnl=opening-end
    return end,pnl,(orchard(s=1)-orchard())*10**6-pnl
def sandy(before=96,after=96,cost=100):
    total=after*F(7,5)-before*F(3,2)
    profit=-F(cost,10)
    return total,profit,total-profit
def millrace(red=None,blue=F(11,3)):
    # Millions. USD per GBP.
    base=(F(12),F(8))
    stressed=(3*blue,None if red is None else 2*red)
    losses=[]
    for local in [base,stressed]:
        if None in local:losses.append((None,'REFER'));continue
        loss=sum(base)/2-sum(local)/F(5,2)
        losses.append((loss,'CALL' if loss>=2 else 'quiet'))
    return losses
def gap(events):
    """Ordered signed dollar events. Require unique time or explicit sequence."""
    balance=minimum=0
    if len({i for i,_ in events})!=len(events):raise ValueError('sequence')
    for _,v in sorted(events):
        balance+=v
        minimum=min(balance,minimum)
    return -minimum,balance
def stone(designation,component=None):
    if designation=='confirmed absent':component=0
    elif designation!='eligible' or component is None:return None
    return F(42,10)+component,-6-component
def water(points):
    """Opposing cumulative values, millions AUD. No releases or settlement."""
    reserve=derivative=0
    result=[]
    for swap,item in points:
        if swap*item>0:raise ValueError('review direction')
        target=(1 if swap>=0 else -1)*min(abs(swap),abs(item))
        oci=target-reserve
        result.append((target,oci,swap-derivative-oci))
        reserve,derivative=target,swap
    return result
W=[(F('1.2'),-1),(F('1.7'),F('-1.85')),(F('1.4'),F('-1.1'))]
def show():
    for at,patch in [(10,''),(15,''),(15,"delete from feed where series='X'"),
          (15,"insert into feed values ('dup','X',0,10,'EUR_per_USD','4/5')")]:
        print('cut',at,patch,*cut(at,patch))
    try:grid(extra=F(1,100))
    except ValueError as e:print('rejected:',e)
    v=grid()
    for k,z in v.items():print(k,'EUR',z,float(z),'loss',float(v['000']-z))
    routes,mean=allocate(v)
    terms,check=split(v)
    for k,line in routes.items():print(k,*map(float,line))
    print('interactions',[(f'{m:03b}',float(t)) for m,t in terms.items()])
    print('order mean',*map(float,mean),'split',*map(float,check))
    print('single sum',float(sum(terms[m] for m in (1,2,4))),'joint',sum(terms.values()))
    print('Orchard',*[float(orchard(a,b)) for a,b in [(0,0),(2,0),(0,1),(2,1)]])
    for h in (5000000,25000000):print('Wattle',h,*map(float,wattle(h)))
    for a,b in [(96,96),(104,104),(96,94)]:print('Sandy',a,b,*sandy(a,b))
    for r in (None,F(9,2),5,4):print('Millrace',r,millrace(r))
    print('Thursday',gap([(1,-20),(2,20)]))
    print('Stone',stone('confirmed absent'),stone('eligible',F('-4.5')),stone('unknown'))
    print('Watermill',water(W))

def release(earned,transferred=None):
    """Two periods, fractions of earnings and reserve released in the first."""
    if transferred is None:transferred=earned
    if not (0<=earned<=1 and 0<=transferred<=1):raise ValueError('fraction')
    return [(3*e+2*t,-2*t,r,cash) for e,t,r,cash in
            [(earned,transferred,2-2*transferred,0),(1-earned,1-transferred,0,5)]]

def silk(spot,forward,item=F('-1.8')):
    """No optional cost treatment. Cumulative from zero. Gains positive."""
    target,_,ineffective=water([(spot,item)])[0]
    return spot+forward,target,ineffective,forward,ineffective+forward

def discontinued(opening,expected,subsequent=0,unrecoverable=0):
    if expected is not True and expected is not False:return None
    if not 0<=unrecoverable<=max(0,-opening):raise ValueError('recoverability')
    closing=opening+unrecoverable if expected else 0
    moved=opening-closing
    return closing,subsequent+moved,-moved

def timing_trace():
    for e,t in [(F(1,2),None),(F(1,2),1),(F(1,2),0),(F(2,5),None),(F(1,4),None)]:
        print('Watermill earning and release',e,t,release(e,t))
    for a,b in [('1.9','-.3'),('1.9','.3'),('1.5','.1'),('2.1','-.5')]:
        print('Silk Wharf',a,b,silk(F(a),F(b)))
    for status in [True,False,None]:
        print('Discontinued',status,discontinued(F('1.8'),status,F('-.5')))
    print('Loss branch',discontinued(F('-.9'),True,0,F('.3')))

if __name__=='__main__':
    show()
    timing_trace()
