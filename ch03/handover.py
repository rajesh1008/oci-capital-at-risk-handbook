"""Offline, deterministic. USD million for money, integer minutes after 16:00 UTC on 10 Sep for events."""
from decimal import Decimal as D
from pathlib import Path
from itertools import permutations
import sqlite3,tempfile
from contextlib import closing
from desk import seed,calculate_variant
ROOT=Path(__file__).parent
def sale(current='.105',pool='shared',priority='0'):
    current,priority=map(D,(current,priority))
    if pool not in ('shared','deferred','uncapped') or not 0<=current<=D('.105') or priority<0:
        raise ValueError('authority')
    units=D(40)/100
    clean=units*D('98.25')
    earned=D(40)*D('.045')*95/360
    held=D(120)*D('.9825')
    deferred=(120-held)*D('.15')
    reserve=held-120+deferred
    realised=clean-40+current
    cash=45+clean+earned
    assets=cash+held+D('1.90')-earned+D('799.18')+deferred+current
    gross=held-120*D('.95')
    used=deferred+priority+(current if pool=='shared' else 0)
    if pool!='uncapped' and used>D('.6'):raise ValueError('committed claims exceed cap')
    potential=gross*D('.15')
    supported=potential if pool=='uncapped' else min(potential,D('.60')-used)
    return dict(cash=cash,clean=clean,earned=earned,reserve=reserve,
                equity=assets-D('900.424'),net_income=realised,loss=gross-supported)
def cashwalk():
    cash=sale()['cash']
    for x in ('-.4','-.024','-50','12','-.06'): cash+=D(x)
    assets=cash+sum(map(D,('799.18','117.9','1.425','.315','.105')))
    return cash,assets,assets-862
def pair(loan='9.60',counterparty='Birch',adjusted=False,local_assets='200'):
    x=D('1.25')
    if counterparty!='Birch' or D(loan)*x!=12:raise ValueError('unmatched loan')
    a=cashwalk()[1]+D(local_assets)*x-12
    l=862+176*x-12
    if not adjusted:a-=(40-D('38.4'))*D('.8')*x
    return dict(assets=a,liabilities=l,equity=a-l,capital_ratio=None)
def mill(dividend='.6'):
    d=D(dividend)
    face=D(72)*100/96
    sold=100-face
    proceeds=sold*D('.96')
    net=(1+proceeds-sold)*D('.75')
    oci=(72-face)*D('.75')-D('-1.50')
    cash=20+proceeds+D('.75')-d-10+5
    return sold,net,oci,cash,50+net+oci-d
def bounds(yes,no,pending,*,independent):
    # face values in millions, common USD 1.50 adverse amount per USD 100 block
    y,n,p=map(D,(yes,no,pending))
    if independent is not True or min(y,n,p)<0 or y+n+p!=400 or any(f*10000!=int(f*10000) for f in (y,n,p)):
        raise ValueError('require independent complete partition in blocks')
    low=y*D('.015')
    high=(y+p)*D('.015')
    return low,high,'CROSSING' if low>=5 else ('BELOW' if high<5 else 'OPEN')
def trace():
    with closing(seed()) as db:
        for minute in (7,8,9,30):
            a=calculate_variant(db,cut=f'2026-09-10T16:{minute:02d}Z')
            yield minute,a['status'],a.get('eligible_loss')
        db.execute('DELETE FROM mapping')
        a=calculate_variant(db)
        yield 'no mapping',a['status'],a['signed_move']
def connect(path):
    db=sqlite3.connect(path)
    db.executescript((ROOT/'handover.sql').read_text())
    with db:
        for version,t,loss in [('A10',42,'6'),('A11',45,'5.25')]:
            db.execute("INSERT INTO revision VALUES(?,'V1',?,?) ON CONFLICT(version) DO NOTHING",(version,t,loss))
            if db.execute('SELECT * FROM revision WHERE version=?',(version,)).fetchone()!=(version,'V1',t,loss):
                raise ValueError('fixture mismatch')
    return db
def state(db,t):
    row=db.execute((ROOT/'current.sql').read_text(),dict(case_id='V1',minute=t)).fetchone()
    if row is None:return None
    version,loss,receipt=row
    return version,D(loss),receipt,('ACCEPTED' if receipt else 'BACKUP DUE' if t>=50 else 'WAIT')
def accept(db,rid,v,t,actor='treasurer',duty='own response'):
    if actor!='treasurer':raise PermissionError(actor)
    if not rid or not duty: raise ValueError('empty receipt')
    with db:
        db.execute('BEGIN IMMEDIATE')
        row=db.execute('SELECT version,actor,duty,accepted_minute FROM acceptance WHERE request_id=?',(rid,)).fetchone()
        if row:
            if row[:3]!=(v,actor,duty): raise ValueError('reference conflict')
            return 'REPLAY',row[3]
        if not db.execute('SELECT 1 FROM revision WHERE version=? AND signed_minute<=?',(v,t)).fetchone(): raise ValueError('unsigned')
        db.execute('INSERT INTO acceptance VALUES(?,?,?,?,?)',(rid,v,actor,duty,t))
        return 'STORED',t
def defer(t,loss='6',*,match=True,chair=True,known=-1440):
    # E7 applies only to the initial referral. Exercise minute 0 is 16:00 on Sep 10.
    return match is True and chair is True and known<=t and -1440<=t<44 and 5<=D(loss)<=6
def route(t,amount,*,action='initial',e8_known=48,match=True):
    if action not in ('initial','update'):raise ValueError('unsupported action')
    if amount is None:return 'EVIDENCE HOLD'
    if D(amount)<5:return 'BELOW'
    if defer(t,amount,match=match) and action=='initial':return 'E7'
    if action=='update' and match and 48<=t<74 and t>=e8_known and D(amount)<=6:return 'E8'
    return 'REFER'

def replay_gap(db,last,now):
    # Fixed teaching trace. E8 applies to subsequent updates only.
    if now<last:raise ValueError('clock order')
    with db:
        for t in range(last+1,now+1):
            current=state(db,t)
            prior=state(db,t-1)
            if current and route(t,current[1])=='REFER' and (not prior or route(t-1,prior[1])!='REFER'):
                db.execute("INSERT OR IGNORE INTO referral VALUES('V1','initial',?,?)",(t,now))
    return db.execute('SELECT due,discovered FROM referral ORDER BY due').fetchall()
def receipts():
    with tempfile.TemporaryDirectory() as tmp:
        name=Path(tmp)/'register.db'
        with closing(connect(name)) as db:
            print('original',accept(db,'r10','A10',47),state(db,47))
            print('gap',replay_gap(db,43,49),state(db,50))
            print('simulate lost reply after commit',accept(db,'r11','A11',58))
        with closing(connect(name)) as db:
            print('new connection',accept(db,'r11','A11',59),state(db,59))
            print('historical',state(db,50),'referrals',replay_gap(db,43,59))
CARDS={'A':(38,4,44),'B':(38,5,50),'C':(40,5,55),'D':(42,3,47)}
def schedule(order,start=38,cards=CARDS):
    if sorted(order)!=sorted(cards): raise ValueError('missing or duplicate work')
    now=start;ans=[]
    for k in order:
        ready,cost,due=cards[k]
        begin=max(now,ready)
        now=begin+cost
        ans.append((k,begin,now,max(now-due,0)))
    return ans
def feasible(start=38,cards=CARDS):
    return [''.join(seq) for seq in permutations(cards) if all(row[3]==0 for row in schedule(seq,start,cards))]
if __name__=='__main__':
    for k in ('uncapped','deferred','shared'):print(k,sale(pool=k))
    print('priority',sale(priority='.12'),'cash',cashwalk(),'pair',pair(),'mill',mill())
    for args in [(300,40,60),(340,40,20),(300,80,20)]:print(args,bounds(*args,independent=True))
    print(list(trace()))
    receipts()
    for t in (38,39):
        for order in ('ABCD','ADBC'):print(t,schedule(order,t))
        print('all feasible',t,feasible(t))
