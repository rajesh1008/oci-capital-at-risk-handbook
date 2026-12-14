"""Synthetic one-day exercises. All instructions and accepted prices are supplied."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import sqlite3
ROOT=Path(__file__).resolve().parent
def rows(name,effective,cut,edit=''):
    schema,q=(ROOT/(name+'.sql')).read_text().split('-- select')
    db=sqlite3.connect(':memory:')
    db.row_factory=sqlite3.Row
    try:
        db.execute('PRAGMA foreign_keys=ON')
        db.executescript(schema+edit) # only trusted local test fixture edits
        return [dict(r) for r in db.execute(q,dict(effective=effective,cut=cut))]
    finally:
        db.close()

def rules(effective=900,cut=915,edit=''):
    result=rows('inlet',effective,cut,edit)
    return {r['kind']:r['accepted'] for r in result},[
        (r['kind'],'gap' if not r['matches'] else 'conflict',r['candidates'])
        for r in result if r['matches']!=1]

# clean cents per hundred, R close, S close, whole close, removal, denominator
DATA={'Dusk':(9800,400,200,600,800,1000000),'Drift':(9550,650,200,850,1050,1000000),
      'Frost':(9450,350,350,700,750,1010000),'Gale':(9400,1000,500,1500,1400,995000)}
def compare(value,level):
    return None if value is None or level is None else value>=level

def measure(state,selection=None,net_level=2250,**changes):
    policy,issues=rules() if selection is None else selection
    names=('price','R','S','whole','removal','denom')
    if changes.keys()-set(names):raise ValueError('unknown field')
    a=dict(zip(names,DATA[state]))|changes
    price,r,s,h,rem,d=[a[k] for k in names]
    errors=[item[:2] for item in issues]+[(k,'missing') for k,v in a.items() if v is None]
    if d is not None and d<=0:
        errors.append(('denom','nonpositive'))
        d=None
    if net_level is None:errors.append(('net_level','missing'))
    unit=None if price is None else F(10000-price,10000)
    gross=None if unit is None else unit*80000
    eligible=None if unit is None or policy['scope'] is None else unit*policy['scope']
    econ=None if gross is None or h is None else gross-(h-300)
    if h is None or r is None or s is None or r+s!=h:
        errors.append(('H7','unreconciled'))
        net=None
    elif policy['H1']!=1 or eligible is None:net=None
    else:net=eligible-(r-200)
    potential=None if net is None else max(0,net)/F(4)
    benefit=None if potential is None or policy['T1'] is None else min(potential,policy['T1'])
    after=None if benefit is None else net-benefit
    capital=closing=fall=None
    if after is not None and rem is not None and policy['K1']==1:
        capital=after+rem-600
        closing=120600-after-rem
        if 120000-closing!=capital:raise ArithmeticError('K1')
        if d is not None:fall=10000*(F(12,100)-closing/F(d))
    values=dict(gross=gross,eligible=eligible,economic=econ,net=net,potential=potential,
                benefit=benefit,after=after,capital=capital,closing=closing,fall=fall)
    calls={k:compare(values[k],level) for k,level in
           [('gross',4400),('net',net_level),('after',1900),('fall',25)]}
    return dict(**values,calls=calls,errors=errors)

def copper(lock=1200,total=600):
    return Counter((2000-b>=1600,lock-(total-b)>=950)
                   for b in range(501) if 0<=total-b<=F(lock,4))

def cairn(rate,share,gain,whole,level,known=True,tangent=False):
    h=rate-F(1,10)
    loss=100*h/F(11,10) if tangent else 100-110/(1+rate)
    included=loss*share-gain
    outside=loss*(1-share)-(whole-gain)
    after=included-max(included,0)/F(4) if known else None
    return dict(price=100-loss,loss=loss,whole=loss-whole,net=included,other=outside,
                after=after,call=compare(after,level))

def choose(deliveries,authorised=()):
    """Trusted tuples (receipt, duty, version, level, operator, recipient).
    Each displacement tuple names a duty and a direct winner/loser pair.
    Require direct authority over every rival. No inferred transitivity."""
    result={}
    for duty in ('North','Shoal','Chair'):
        versions={}
        for _,job,v,*content in deliveries:
            if job==duty:versions.setdefault(v,set()).add(tuple(content))
        if not versions:continue
        if any(len(c)!=1 for c in versions.values()):result[duty]='collision'
        else:
            wins=[v for v in versions if all((duty,v,w) in authorised for w in versions if w!=v)]
            result[duty]=wins[0] if len(wins)==1 else 'conflict'
    return result

def noon(t,cut,edit=''):
    return rows('noon',t,cut,edit)[0]

if __name__=='__main__':
    for t,cut in [(900,915),(900,980),(960,915),(960,980)]:
        print(t,cut,rows('inlet',t,cut))
    for state in DATA:print(state,measure(state))
    for typ in ('scope','H1','T1','K1'):
        print('remove',typ,measure('Gale',rules(edit=f"DELETE FROM rule WHERE kind='{typ}';")))
    for key in ['S','whole','removal','denom','net_level']:
        print('remove',key,measure('Gale',**{key:None}))
    print('confirmed zero',measure('Gale',rules(edit="UPDATE rule SET payload=0 WHERE kind='T1';")))
    print('revised split',measure('Gale',R=900,S=600))
    for lock,total in [(1200,600),(1200,650),(1200,660),(1100,600)]:
        print('Copper',lock,total,copper(lock,total))
    for cut in (120,300):
        for t in (-1,0,1):print(t,cut,noon(t,cut))
    for state,args in [('Quarry',(F(1,5),F(3,5),1,F(7,5),F(16,5))),
                       ('Meadow',(F(0),F(3,5),F(-9,10),F(-6,5),F(16,5))),
                       ('Scree',(F(1,4),F(1,2),1,F(7,5),F(15,4)))]:
        for method in [False,True]:print(state,method,cairn(*args,tangent=method))

def staff(excess,observation,preparation):
    """Positive GBP excess in pounds. Rates are exact USD/GBP, or missing."""
    if excess<=0 or any(r is not None and (not isinstance(r,F) or r<=0) for r in (observation,preparation)):
        raise ValueError('positive excess and exact positive admitted rates required')
    note=None if observation is None else excess*observation
    amount=None if preparation is None else excess*preparation
    return note,amount,compare(amount,115000)
