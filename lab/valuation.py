"""Integer yield basis points, USD per 100, exact arithmetic for the small teaching domain."""
import csv, sqlite3
from pathlib import Path
from fractions import Fraction as F
from contextlib import closing
R=Path(__file__).resolve().parent
def price(n,bp):
    if type(n)!=int or not 0<=n<=100 or type(bp)!=int or bp<=-10000:raise ValueError('terms')
    return 100*F(10000,10000+bp)**n
def local(n,bp):
    price(n,bp)
    g=1+F(bp,10000)
    return n/g,n*(n+1)/g**2
def central(n,bp,h,places=None):
    if type(h)!=int or h<=0:raise ValueError('spacing')
    x=F(h,10000)
    l,m,u=[price(n,b) for b in (bp-h,bp,bp+h)]
    if places is not None:l,m,u=[round(v,places) for v in (l,m,u)]
    if not m:raise ValueError('rounded base')
    return (l-u)/(2*x*m),(l+u-2*m)/(m*x*x)
def compare(n,bp,units,stress,h=None):
    if type(units)!=int or units<=0 or type(stress)!=int:raise ValueError('scale')
    d,c=local(n,bp) if h is None else central(n,bp,h)
    x=F(stress,10000)
    a=price(n,bp)*units
    # Loss sign. A gain is negative until the mandate applies the adverse floor.
    return a-price(n,bp+stress)*units,a*d*x,a*(d*x-c*x*x/2)
def card(loss,cap,op,reason='NO RULE'):
    if any(x is not None and (type(x) not in (int,F) or x<0) for x in (loss,cap)):raise ValueError('amount')
    if op not in ('GT','GE',None):raise ValueError('operator')
    if loss is None:return 'NO LOSS DATA',None,None,None
    if cap is None or op is None:return reason,None,None,None
    call=loss>cap or (loss==cap and op=='GE')
    return 'REFER' if call else 'BELOW',cap-loss,max(loss-cap,0),100*F(loss,cap) if cap else None
def exercise(branch='repeat',cut=35):
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('PRAGMA foreign_keys=ON')
        db.executescript((R/'cards.sql').read_text())
        if branch=='conflict':
            db.execute("UPDATE delivery SET allowance=1300000 WHERE envelope='W42'")
        elif branch=='separate':
            # Additional slot is discovered with the second instruction in this example.
            if cut>=33:
                db.execute("INSERT INTO expected VALUES('West','funding')")
                db.execute("UPDATE delivery SET slot='funding',doc='WS',op='GT' WHERE envelope='W42'")
        elif branch=='missing':db.execute("UPDATE exposure SET loss=NULL WHERE book='East'")
        elif branch=='future':db.execute("INSERT INTO delivery VALUES('N1','North','risk','N',1,20,11,31,1500000,'GE')")
        elif branch!='repeat':raise ValueError('branch')
        rows=db.execute((R/'asof_cards.sql').read_text(),dict(cut=cut,day=10))
        return db.execute('SELECT count(loss),sum(loss) FROM exposure').fetchone(),{
            (book,slot):(count,card(loss,allowed,op,'AMBIGUOUS' if count>1 else 'NO RULE'))
            for book,slot,loss,count,allowed,op in rows}
def packet():
    with (R/'zprices.csv').open() as file:
        for item in csv.DictReader(file):
            k=item.pop('id')
            yield k,tuple(int(item[c]) for c in ['periods','yield_bp','units','stress_bp'])
def joint(reserve,liquidity,overall=6000000):
    return tuple(card(x,c,'GE') for x,c in [(reserve,2000000),(liquidity,8000000),(reserve+liquidity,overall)])
def run():
    for parcels in (0,5,6):
        print('USD parcels',parcels,joint(1000000,4000000+180000*parcels))
    import math
    for k,(n,b,u,s) in packet():
        for h in [None,1,25,150]:
            for x in [25,s,-s,200]:
                a,l,q=compare(n,b,u,x,h)
                print(k,h,x,'full linear corrected and errors USD',*[round(float(z),6) for z in (a,l,q,l-a,q-a)])
    print('convexity full and cents',*[float(central(2,500,1,i)[1]) for i in (None,2)])
    print('first crossing counts',*[math.ceil(2536500/v) for v in compare(2,500,1,150)])
    loss=compare(2,500,1000000,150)[0]*F(3,4)
    print('ZL1 USD',float(loss),card(loss,1900000,'GE'))
    for branch in ['repeat','conflict','separate','future','missing']:
        for t in [30,35]:print(branch,t,exercise(branch,t))
if __name__=='__main__':run()
