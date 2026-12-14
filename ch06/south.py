"""Closed teaching fixtures. AUD millions unless noted. All choices supplied by humans."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import sqlite3

def hill(n):
    """USD millions. n whole Orchard units in the million delivered."""
    if type(n)!=int or not 0<=n<=1000000: raise ValueError('allocation')
    old=F(10800,105)
    weight=F(n,1000000)
    cost=weight*old+(1-weight)*101
    remaining=old+101-cost
    return (100-cost,cost-102,100-remaining,108-remaining)

def west(gull=57,swap=False):
    # closing asset, cash, earnings and OCI per purchase
    k,g= ('profit','oci') if swap else ('oci','profit')
    def move(mark,where):
        return mark,0,mark-60 if where=='profit' else 0,mark-60 if where=='oci' else 0
    return dict(K1=move(57,k),G1=move(gull,g),H1=(69,0,-1,0),T1=(0,48,-2,0))

def classify(contract,model):
    """Debt only, with no special designation."""
    if contract=='FAIL': return 'FVTPL'
    if contract!='PASS': return 'HOLD'
    return {'collect':'AC','both':'DEBT_OCI','fair':'FVTPL'}.get(model,'HOLD')

def reed(bits,persist=True):
    """Integer AUD thousands, complete contractual receipts."""
    if not isinstance(bits,str) or len(bits)!=3 or set(bits)-set('01'): raise ValueError('path')
    out=[5000]
    earned=0
    for b in bits:
        earned=(earned if persist else 0)+int(b)
        out.append(5000-100*earned)
    out[-1]+=100000
    return out

def sale(price,equity=False,transfer=False):
    """Profit, period OCI, direct retained movement, closing reserve."""
    if type(price)!=int or price<0 or (transfer and not equity): raise ValueError('sale')
    mark=price-17
    reserve=-3+mark
    if equity: return (0,mark,reserve if transfer else 0,0 if transfer else reserve)
    return reserve,mark-reserve,0,0

def marsh(start,end,a,b,sold,first=False):
    """Per 100 equal notes. Allowance changes before sale or price move."""
    if any(type(i)!=int or i<0 for i in (start,end,a,b,sold)) or max(a,b,sold)>100: raise ValueError('inputs')
    fraction=F(sold,100)
    reserve=start-100+a
    mark=(end-start)*(1-fraction if first else 1)
    released=fraction*((start if first else end)-100+b)
    oci=mark+b-a-released
    return a-b+released,oci,reserve+oci

def connect():
    db=sqlite3.connect(':memory:')
    db.executescript(Path(__file__).with_name('lantern.sql').read_text())
    return db

def admit(db,cut):
    if cut not in (990,1010): raise ValueError('cut')
    rows=db.execute("""SELECT choice,recognised,decided,covered FROM register
        WHERE holding='Dune' AND received<=? AND checked<=?""",(cut,cut)).fetchall()
    if len(rows)!=1: return 'HOLD'
    choice,r,d,n=rows[0]
    return choice if r==d=='2026-07-01' and n==1000000 else 'HOLD'

def lantern(db,cut,harbour=34):
    """All returned figures in half millions. No external action."""
    option=admit(db,cut)
    # (opening, closing, cash, profit, oci, direct change to retained, closing reserve)
    cost,opening,closing,old,new=60,56,54,2,4
    release=closing-(cost-new)
    rows={'Cove':(opening,0,closing,old-new+release,closing-opening+new-old-release,0,0),'Harbour':(30,harbour,0,harbour-30,0,0,0),
          'Inlet':(50-1,50-2,0,1-2,0,0,0)}
    cases={}
    cost,opening,closing=60,56,54  # independent Dune record
    for e in (('YES','NO') if option=='HOLD' else (option,)):
        rows['Dune']=(opening,0,closing,0,closing-opening,closing-cost,0) if e=='YES' else (opening,0,closing,closing-opening,0,0,0)
        total=tuple(map(sum,zip(*rows.values())))
        cases[e]=total
    state='EVIDENCE NOTICE' if option=='HOLD' else ('CALL' if cases[option][3]<=-2 else 'BELOW')
    return state,cases

record=('D1','Dune','2026-07-01','2026-07-01',1003,1006,'YES',1000000)
insert='INSERT INTO register VALUES (?,?,?,?,?,?,?,?)'
if __name__=='__main__':
    for n in (0,250000,538461,538462,1000000): print('Hill USD m',n,*hill(n))
    for g in (57,56):
        for swap in (False,True): print('West USD m',g,swap,west(g,swap))
    for code in product('01',repeat=3):
        path=''.join(code)
        print('Reed AUD k',path,reed(path),reed(path,False))
    for p in (17,18,22):
        print('Sale AUD m',p,sale(p),sale(p,True),sale(p,True,True))
    for first in (False,True):print('Marsh AUD m',first,*marsh(97,96,5,5,40,first))
    db=connect()
    db.execute(insert,record)
    for cut in (990,1010):
        for h in (34,33): print('Lantern half AUD m',cut,h,lantern(db,cut,h))
    db.close()

def foreign(old,new,r,s,basis):
    """Whole USD millions, exact AUD cents per USD. ELECTED means elected equity here."""
    if any(type(x)!=int or x<=0 for x in (r,s)): raise ValueError('rate')
    total=F(new*s-old*r,100)
    if basis!='ELECTED' and (type(basis)!=int or basis<0): raise ValueError('missing cost')
    profit=0 if basis=='ELECTED' else F(basis*(s-r),100)
    return total,profit,total-profit

if __name__=='__main__':
    for price,rate in ((85,160),(85,150),(90,160)):
        for cost in (100,'ELECTED'):
            print('AUD m',price,rate,cost,*foreign(90,price,150,rate,cost))
