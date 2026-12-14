"""Synthetic teaching controls. No writes outside an in-memory SQLite database."""
from pathlib import Path
from contextlib import closing
from decimal import Decimal as D
from fractions import Fraction as F
import csv, sqlite3
ROOT=Path(__file__).resolve().parent
def warn(amount,limit=6000000,approved=True):
    if amount is None or limit is None:return None,None
    if type(amount)!=int or amount<0 or type(limit)!=int or limit<=0:raise ValueError('positive denominator and whole dollars required')
    return (10*amount>=9*limit if approved else None),amount>=limit
def interval(tick):
    if type(tick)!=int or tick<0:raise ValueError('integer display ticks')
    return max(0,tick*10000-5000),tick*10000+4999
def decide(lo,hi,line):
    if lo>hi:raise ValueError('range')
    return 'YES' if lo>=line else 'NO' if hi<line else 'OPEN'
def population(expected,actual,signed,offset):
    # id -> face, id -> (face, signed movement). Complete verified return required.
    if not signed or expected is None or actual is None or {k:v[0] for k,v in actual.items()}!=expected:return None,False
    changes=[v[1] for v in actual.values()]
    if offset is None and len(changes)>1:return None,False
    loss=max(0,-sum(changes)) if offset else sum(max(0,-x) for x in changes)
    return loss,not expected
def weir(settled,delivery,executed=-2,confirmed=12,cut=30):
    # all amounts in millions of face. settled includes delivery
    if not 0<=delivery<=10 or settled!=30+delivery:raise ValueError('unmatched delivery')
    if executed>0:
        if delivery:raise ValueError('later trade in earlier cut')
        return settled*15000
    if confirmed is None or confirmed>cut:return None
    return (settled+10-delivery)*15000
def shock(rows,support_bp=2500,pass_bp=10000):
    # values in whole USD. Validate one complete two-by-two matrix.
    m={}
    for state,book,value in rows:
        key=(state,book)
        if key in m or type(value)!=int:raise ValueError('duplicate or noninteger')
        m[key]=value
    if set(m)!={(s,b) for s in ('up','down') for b in 'AB'}:raise ValueError('matrix')
    joint={s:max(0,-m[s,'A']-m[s,'B']) for s in ('up','down')}
    separate=sum(max(0,-m['up',b],-m['down',b]) for b in 'AB')
    for b in (support_bp,pass_bp):
        if b is not None and (type(b)!=int or not 0<=b<=10000):raise ValueError('fraction')
    if support_bp is None:return joint,separate,None,None,None
    net=D(max(joint.values()))*(10000-support_bp)/10000
    impact=None if pass_bp is None else -net*pass_bp/D(1000000000)
    return joint,separate,net,net>=5000000,impact
def fixture(values):
    if len(values)!=4:raise ValueError('length')
    return [(s,b,v*1000000) for (s,b),v in zip([('up','A'),('up','B'),('down','A'),('down','B')],values)]
def oracle(values,rate):
    up,down=values[:2],values[2:]
    worst=max(max(0,-sum(row)) for row in (up,down))
    mixed=sum(max(0,-min(col)) for col in zip(up,down))
    loss=worst*(1-rate)
    return worst,mixed,loss,loss>=5,10000*((F(120)-loss)/1000-F(120,1000))
def grid(change='',cut=30):
    with closing(sqlite3.connect(':memory:')) as con:
        con.row_factory=sqlite3.Row
        con.executescript((ROOT/'recognition.sql').read_text())
        if change:con.executescript(change)
        rows=[dict(r) for r in con.execute((ROOT/'recognise.sql').read_text(),dict(obs=0,cut=cut))]
    total=None if any(r['oci'] is None for r in rows) else sum(r['oci'] for r in rows)
    return rows,total
def rowan(fair,estimate,sale=False):
    # USD millions from original 100 with no prior entries. Returns cumulative components.
    f,e=map(D,(fair,estimate))
    if f<0 or e<0 or type(sale)!=bool:raise ValueError('terms')
    gap=max(D(0),100-f)
    if sale and gap:return f,0,-gap,0
    allowance=min(e,gap)
    return D(100),allowance,-allowance,f-100+allowance
def inherited(release):
    if release is None:return None
    r=D(release)
    if not 0<=r<=3:raise ValueError('release')
    return 97+r,-3+r
def filing():
    with (ROOT/'filing41.csv').open() as f:
        for year,book,*numbers in list(csv.reader(f))[1:]:
            net,up,down,fair,credit=map(int,numbers)
            assert net+up-down==fair
            yield year,book,net+credit,up-down,fair if book=='AFS' else net
def river(locked=20,received=20,onward=15,proposed=25):
    # face USD millions and loss USD whole dollars. No substitution.
    if not (0<=locked<=60 and 0<=onward<=received and 0<=proposed<=60):raise ValueError('rights')
    free=60-locked
    return dict(free=free,onhand=free+received-onward,pledged=locked+onward,
                own_loss=(free+locked)*24000,wrong_loss=(free+received)*24000,
                deliverable=proposed<=free,conditional_loss=(60-proposed)*24000)
def hill(coupon=8):
    # exact dollars per USD 100
    g=F(21,20)
    opening=coupon/g+(100+coupon)/g**2
    base=opening
    rows=[]
    for cash in (coupon,100+coupon):
        interest=base/20
        rows.append((base,interest,cash,base+interest-cash))
        base=rows[-1][-1]
    return rows
if __name__=='__main__':
    for args in [(),(20,15),(10,20),(20,20,15,50)]:print('River',args,river(*args))
    print('Hill',hill())
    for n in range(7):print(n,warn(5000000+n*180000))
    for t in [0,539,540,541,600,601]:
        lo,hi=interval(t)
        print(t,lo,hi,decide(lo,hi,5400000),decide(lo,hi,6000000))
    for x in [(0,0),(6,6),(10,10)]:print('delivered',x[1],weir(30+x[0],x[1]))
    for v in [(-8,3,1,-7),(-4,-2,2,-3),(-4,-1,2,-3),(-8,-7,1,3)]:
        for tax in [2500,0,None]:
            print(v,tax,shock(fixture(v),tax),oracle(v,F(tax,10000)) if tax!=None else 'hold')
    print('50% mapping',shock(fixture((-8,3,1,-7)),0,5000))
    print('public',list(filing()))
    for f,e in [(96,'1.5'),(96,3),(96,6),(93,6)]:print('Rowan',f,e,rowan(f,e))
    print('decision',rowan(96,'1.5',True),'Larch',inherited('.40'))
    for change in ['', "UPDATE approval SET known=31 WHERE ref='CO'", "DELETE FROM position WHERE lot='E31'", "UPDATE approval SET security='BAD' WHERE ref='CH'"]:
        print(change,grid(change))
