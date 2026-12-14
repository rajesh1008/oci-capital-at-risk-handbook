"""Fixed training mandates. Minutes after 08:00 or 14:00 UTC. Currency in millions."""
from decimal import Decimal as D
from pathlib import Path
import csv
def admitted(rows,day,cut):
    # signed here is a supplied evidence flag. No authentication performed.
    good=[(int(t),q,D(price)) for t,q,date,price,valid in rows
          if int(t)<=cut and date==day and valid=='yes']
    if not good:return None
    if len(set(x[1:] for x in good))>1:raise ValueError('need a revision decision')
    return min(good)
def data():
    with Path(__file__).with_name('arrivals.csv').open() as f:
        r=csv.reader(f)
        next(r)
        return list(r)
def regional(own,clients,total,price):
    f,c,n,p=map(D,(own,clients,total,price))
    if f<=0 or c<0 or f+c!=n or not 95<=p<=100:raise ValueError('outside exercise')
    used=min(D('.6'),(100-p)*f/100*D('.15'))
    gross=(p-95)*f/100
    return gross-min(gross*D('.15'),D('.6')-used)
def timetable(pair,call=None):
    # Crossing branch. Optional call interrupts the treasurer's six-minute review.
    ready=pair+7
    begin=ready
    if call:
        a,b=call
        if a>=b:raise ValueError('bad interval')
        if a<ready+6 and b>ready:begin=b
    return ready,begin+6,begin+9
def thursday(minute):
    # Restricted protocol for late Q18. Gap statement sent if ordinary safe start lost.
    if minute is not None and minute<2:raise ValueError('H18 arrives at 02')
    missed=minute is None or minute>10
    gap=minute is None or minute>14
    out=dict(service_missed=missed,gap_receipt=24 if gap else None,
             price_receipt=minute,current=None,review=None,chair=None)
    if minute is not None:
        ready=max(19 if gap else 2,minute)+7
        signed=max(ready,24 if gap else 0)+6
        out.update(review=signed,chair=signed+3)
    return out
def group(rate='1.25',support='.20',*,signed_at=41,meeting=45,threshold='7'):
    b=regional(120,40,160,'99.50')
    factor=D(rate)
    tax=D(support) if support is not None else None
    if factor<=0 or (tax is not None and not 0<=tax<=1):raise ValueError('input')
    value=None if tax is None or signed_at>meeting else b+D('2.4')*(1-tax)*factor
    return dict(local=b>=D('4.8'),pair=value,refer=None if value is None else value>=D(threshold),capital_ratio=None)
def ferry(face,quote,stress,rate):
    f,q,s,r=map(D,(face,quote,stress,rate))
    if f<=0 or q<s or not 0<=r<=1:raise ValueError('input')
    return f*(q-s)/100*(1-r)
def duties(signed,receipts):
    # A continuing crossing on one issue. Input records ordered and signatures pre-checked.
    if not signed or any(t>=u for (t,_,_),(u,_,_) in zip(signed,signed[1:])):raise ValueError('order')
    due=[]
    for t,v,amt in signed:
        if amt<D('1.6'):raise ValueError('outside continuing incident')
        due.append(t if amt>D('1.70') else max(12,t))
    t,v,amt=signed[-1]
    covered=any(version==v and actor=='manager' and t<=minute<=t+6 for minute,version,actor in receipts)
    return min(due),v,t+6,covered
if __name__=='__main__':
    for cut in [7,10,20,25]:print(cut,admitted(data(),'2026-09-16',cut))
    for p in ('98.25','99.50'): print(p,regional(120,40,160,p))
    print(timetable(8),timetable(8,(17,22)))
    for t in [10,12,14,15,20,None]:print(t,thursday(t))
    print(group(),group(signed_at=51),group(threshold='8'))
    print(duties([(8,'F1',ferry(80,101,'98.5','.20')),(11,'F2',ferry(80,'101.25','98.5','.20'))],[(14,'F1','manager')]))
