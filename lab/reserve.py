"""The South daily worksheet. Synthetic amounts except dated public8.csv."""
import csv,sqlite3
from fractions import Fraction as F
from pathlib import Path
root=Path(__file__).parent

def receiving(rate=160,converted=True):
    # AUD m. Sold at USD85. False keeps USD proceeds at the measurement instant.
    if type(rate)!=int or rate<=0: raise ValueError('rate')
    cash=F(85*rate,100)
    profit=rate-150+(cash-rate)
    oci_debt=cash-135-(rate-150)-(cash-rate)
    oci_light=cash-135
    return profit,oci_debt+oci_light,cash-112,('AUD' if converted else 'USD')

def sale(cost,opening,qty,proceeds,remaining,usable=None):
    """Equal cost one AUD million per note. Fully usable current benefit.
    Opening tax fully recognised. None asks for explicitly full regime.
    Outputs mark, gross removal, tax change, net OCI, net profit, net closing."""
    if any(type(x)!=int or x<0 for x in (cost,opening,qty,proceeds,remaining)) or qty>cost or (qty==0 and proceeds) or (qty==cost and remaining):raise ValueError('packet')
    gain=proceeds-qty
    mark=remaining+proceeds-opening
    deficit=cost-qty-remaining
    if usable is None:usable=deficit
    elif type(usable)!=int or not 0<=usable<=deficit: raise ValueError('tax evidence')
    benefit=F(usable,4)
    tax_change=benefit+F(opening-cost,4)
    return mark,-gain,tax_change,mark-gain+tax_change,F(3*gain,4),benefit-deficit

def bounds(low,high):
    # Whole dollars of supported deductions, exact fractions.
    if not all(type(i)==int for i in (low,high)) or not 0<=low<=high<=3000000: raise ValueError('bounds')
    a,b=9000000-F(high,4),9000000-F(low,4)
    return a,b,('CALL' if a>=8500000 else 'BELOW' if b<8500000 else 'NOTICE')

def public():
    with (root/'public8.csv').open() as f:
        for row in csv.DictReader(f):
            yield (row.pop('owner'),int(row.pop('year'))),{k:int(v) for k,v in row.items()}

def reconcile(d):
    flow=d['move']+d['debt_adjust']+d['tax']
    return (flow,flow-d['debt_net']-d['shares_net'],d['open']+flow+d['transfer']-d['close'],d['transfer']+d['received'])

packet=[('P','price',-12000),('W17','sale17',1000),('T','price_tax',3000),('U','sale17_tax',-250)]
day='2026-09-10'
def connect():
    db=sqlite3.connect(':memory:')
    db.executescript((root/'reserve.sql').read_text())
    return db
def receive(db,key,leg,value,date=day):
    # A conflicting payload is a blocking exception. Abort the packet.
    if type(value)!=int:raise ValueError('amount')
    prior=db.execute('SELECT leg,amount,day FROM received WHERE message=?',(key,)).fetchone()
    if prior is not None:
        if prior!=(leg,value,date):raise ValueError('conflict '+key)
        return 'REPLAY'
    db.execute('INSERT INTO received VALUES (?,?,?,?)',(key,leg,value,date))
    return 'NEW'

def check(db,summary,inventory):
    errors=list(db.execute('SELECT * FROM anomalies ORDER BY leg,n'))
    if errors:return None,errors
    flow=db.execute('SELECT sum(amount) FROM received').fetchone()[0]
    return flow,[name for name,x,y in [('summary',flow,summary),('stock',6000+flow,inventory)] if x!=y]

def replace(db,fail=False):
    # Transaction contains both reversal and replacement. No partial version can commit.
    old=db.execute("SELECT gross,tax FROM snapshots WHERE version='p'").fetchone()
    if old!=(-3000,750):raise ValueError('parent')
    with db:
        db.execute("INSERT INTO snapshots VALUES ('c',?,?,?)",(old[0]+12000,old[1]-3000,old[0]+old[1]+9000))
        if fail:raise RuntimeError('replacement absent')
        db.execute("UPDATE snapshots SET gross=gross-11000,tax=tax+2750,net=net-8250 WHERE version='c'")
    return db.execute("SELECT net FROM snapshots WHERE version='c'").fetchone()[0]

def books(price):
    # AUD in ten-thousands. Both book movements already net of tax.
    if type(price)!=int or price<0: raise ValueError('quote')
    x,y=-225,F(3*(price-3800),4)
    return -x,max(0,-x-y),max(0,-x)+max(0,-y)

def arch(n,limited=True):
    # AUD dollars. n North notes delivered out of 50,000.
    if type(n)!=int or not 0<=n<=50000:raise ValueError('count')
    profit=60*(2*n-50000)
    north=60*(50000-n)
    pier=-80*n+(min(500000,20*n) if limited else 20*n)
    closing=north+pier
    return profit,closing-3000000,closing

def bell(close,authenticated):
    if type(authenticated)!=int or not 0<=authenticated<1440:raise ValueError('minutes')
    if close not in (54,55): raise ValueError('fixture')
    if authenticated>(990 if close==54 else 1005):return 'LATE'
    return 'CALL' if -sale(80,88,20,19,close)[3]>=F(21,2) else 'BELOW'

def equity(owner,version,start,shock=0):
    # AUD thousands. Shock here is signed after-tax change, hypothetical only.
    starts={'prior':1000000,'first':988750,'corrected':989500}
    if owner!='South' or version not in starts or start!=starts[version]: raise ValueError('base')
    return start+{'prior':-10500,'first':750,'corrected':0}[version]+shock

if __name__=='__main__':
    for rate in (140,160):print('receiving AUD m',rate,*receiving(rate))
    for d in range(4):print('Willow AUD m',d,*sale(100,108,25,24,72,d))
    for x in (1999999,2000000,2000001):print('bounds AUD',x,*bounds(x,x))
    for name,d in public():print('public AUD m',name,reconcile(d))
    db=connect()
    for row in packet:receive(db,*row)
    print('Willow AUD k',check(db,-8250,-2250),receive(db,*packet[1]))
    try:receive(db,'W17','sale17',2000)
    except ValueError as e:print('aborted',e)
    db.close()
    db=connect()
    for row in packet+[('W18','sale17',1000)]:receive(db,*row)
    print('migration HOLD',check(db,-8250,-2250))
    db.execute("INSERT INTO snapshots VALUES ('p',-3000,750,-2250)")
    db.commit()
    try:replace(db,True)
    except RuntimeError as e:print(e,list(db.execute('SELECT * FROM snapshots')))
    print('corrected AUD k',replace(db))
    db.close()
    for price in (3832,3836,4100):print('books AUD 10k',price,*books(price))
    for n in (0,24999,25000,25001,37500,50000):print('Archway AUD',n,*arch(n))
    print('restricted allocations',sum(sum(arch(n)[:2]) < -3000000 for n in range(50001)))
    for c,t in [(54,990),(55,1002),(55,1006)]:print('Bell AUD m',c,*sale(80,88,20,19,c),bell(c,t))
    print('defect: false receipt AUD m',*sale(80,88,20,18,54))
    print('stress AUD k',equity('South','first',988750,-2250))

def ratio(capital,assets,dc,dr):
    """Whole AUD millions in, exact closing fraction and signed bp change out."""
    if any(type(x)!=int for x in (capital,assets,dc,dr)) or min(assets,assets+dr)<=0:
        raise ValueError('unconfirmed amounts or denominator')
    opening=F(capital,assets)
    closing=F(capital+dc,assets+dr)
    return closing,10000*(closing-opening)

def cc1():
    # CC1 rows 1,2,3 and 28 in AUD millions. Rows 4 and 5 show dashes.
    base=33560+43911+1242
    return base,base-17746,F(base-17746,496145)
if __name__=='__main__':
    print('CBA June 2025 historical subtotal, CET1 and ratio',*cc1())
    for dc,dr in ((0,50),(-10,0),(-10,50),(6,50),(-10,-100)):
        print('delta AUD m',dc,dr,'closing ratio, change bp',*ratio(600,5000,dc,dr))
