"""Synthetic USD millions unless reading the separate PNC exercise. Decimal input only."""
from decimal import Decimal as D
from pathlib import Path
import sqlite3
ZERO=D(0)
def claim(entitled,offset='0',forward='0'):
    if entitled is not True and entitled is not False: raise ValueError('missing clause')
    coupon=D('2.25')
    invoice=D(99)+coupon/180
    due=coupon if entitled else ZERO
    net,paid=map(D,(offset,forward))
    if min(net,paid)<0 or net>invoice: raise ValueError('invalid settlement')
    cash=invoice-net-paid
    remaining=due-net-paid
    return dict(invoice=invoice-net,birch=-cash,alder=coupon+cash,issuer=-coupon,
                outstanding=remaining,status='OPEN' if remaining>0 else 'RECOVER' if remaining<0 else 'SETTLED')

def disposal(sold='100',bid='99',mark='99',fee='0'):
    sold,bid,mark,fee=map(D,(sold,bid,mark,fee))
    if not 0<=sold<=400 or min(bid,mark,fee)<0: raise ValueError('invalid deal')
    cash=sold*bid/100-fee
    retained=(400-sold)*mark/100
    earnings=(sold*bid/100-sold)*D('.75')-fee
    closing=(retained-(400-sold))*D('.75')
    oci=closing-D('-3')
    return dict(cash=cash,retained=retained,net_income=earnings,reserve=closing,oci=oci,total=earnings+oci)

def stress(base,floor,face='160',rate='.20'):
    base,floor,face,rate=map(D,(base,floor,face,rate))
    if not 0<=rate<=1 or min(face,base,floor)<0: raise ValueError('basis')
    return max(ZERO,(base-floor)*face/100)*(1-rate)

def position(quote,face='160'):
    q,face=D(quote),D(face)
    clean=q*face/100
    relief=(face-clean)*D('.2')
    return clean,relief,clean+relief-face

def close(day,quote,contribution='5',deposit='0',distribution='.4',paid='0'):
    # Static Birch scope, from 9 Sep opening. 11 and 14 only.
    if day not in (11,14): raise ValueError('outside teaching calendar')
    contribution,deposit,distribution,paid=map(D,(contribution,deposit,distribution,paid))
    if not 0<=paid<=distribution or min(deposit,contribution)<0: raise ValueError('owner inputs')
    clean,benefit,reserve=position(quote)
    gross=D('.02')*(day-9)
    cash=40+contribution+deposit-paid
    assets=cash+D('799.18')+clean+D('1.78')+gross+benefit
    debts=900+deposit+gross/5+distribution-paid
    return dict(assets=assets,liabilities=debts,equity=assets-debts,reserve=reserve,
                retained=D('40.96')+gross*D('.8')-distribution,capital=60+contribution)
def movements(shift='0',face='160'):
    # Friday close by performance, against a separate stock calculation
    income=D('.016')-D(shift)
    oci=D('-.8')+D(shift)
    re=D('40.976')+income-D('.4')
    reserve=D('-1.6')+oci
    actual=close(11,'98.125')
    return dict(total_error=65+re+reserve-actual['equity'],
                income_error=income-D('.02')*D('.8'),
                reserve_error=reserve-position('98.125',face)[2])
def read_filing():
    import csv
    with Path(__file__).with_name('pnc.csv').open() as f:
        return {row['component']:int(row['usd_m']) for row in csv.DictReader(f)}
def filing(parent=False,transfer=True):
    x=read_filing()
    def add(keys):return sum(x[k] for k in keys.split())
    oci=add('debt hedges benefits other_oci tax')
    performance=oci+x['income']-(x['outside_income'] if parent else 0)
    re=add('open_re parent_income ordinary preferred')+(x['transfer'] if transfer else 0)
    end=add('open_equity ordinary preferred shares treasury other_equity')+performance
    outside=add('open_outside outside_income other_outside')
    return dict(oci=oci,reserve_error=x['open_reserve']+oci-x['end_reserve'],
                equity_error=end-x['end_equity'],retained_error=re-x['end_re'],
                outside_error=outside-x['end_outside'])
def as_known(cut,db=None):
    owned=db is None
    if owned:
        db=sqlite3.connect(':memory:')
        db.executescript(Path(__file__).with_name('friday.sql').read_text())
    try:
        rows=db.execute(Path(__file__).with_name('approved.sql').read_text(),dict(cut=cut)).fetchall()
        if len(rows)!=1 or rows[0][1] is None: raise ValueError('hold approval or quote')
        return rows[0][0],D(rows[0][1])
    finally:
        if owned:db.close()
if __name__=='__main__':
    for v in [(False,),(True,),(True,0,'2.25'),(True,'2.25'),(True,'2.25','2.25')]:print(v,claim(*v))
    for v in [(),(100,'98.80','99','.04'),(100,'98.8','98.8','.04')]:print(v,disposal(*v))
    for v in [(),('.2',),('0','200')]:print(v,movements(*v))
    for v in [(),(True,),(False,False)]:print(v,filing(*v))
    for cut in ['2026-09-11T16:52Z','2026-09-14T08:15Z','2026-09-14T09:10Z']:
        print(cut,as_known(cut))
    for day,q in [(11,'98.125'),(11,'98.25'),(14,'98.50')]:
        print(day,q,close(day,q),stress(q,95),stress(q,D(q)-3))

def benefit_bridge(old_loss,new_loss,old_rate,new_rate,stress_loss,cap=None):
    """Both stock levels are unhedged cumulative losses, USD million.
    The optional cap is effective from the new instruction, for one shared pool.
    """
    a,b,r,t,s=map(D,(old_loss,new_loss,old_rate,new_rate,stress_loss))
    if min(a,b,s,r,t)<0 or max(r,t)>1: raise ValueError('domain')
    if cap is not None and D(cap)<0: raise ValueError('cap')
    def support(loss):
        return loss*t if cap is None else min(D(cap),loss*t)
    def stock(loss):return support(loss)-loss
    opening=a*r-a
    first=stock(a)-opening
    before=b*r-b
    return dict(opening=opening,closing=stock(b),oci=stock(b)-opening,
                rate_first=(first,stock(b)-stock(a)),
                price_first=(before-opening,stock(b)-before),
                extra=support(b+s)-support(b),net=stock(b)-stock(b+s))
if __name__=='__main__':
    for cap in (None,'.60'):
        print('new authority',cap,benefit_bridge('2.4','2.8','.20','.15','5.2',cap))
