from decimal import Decimal as D
from fractions import Fraction as F
from desk import seed,calculate_variant
import json

def ledger(tax='0.25'):
    # Teaching convention for regular dates only, USD millions
    coupon=D(400)*D('0.045')/2
    rows=[]
    for date,days,clean,paid in [('Sep09',89,400,0),('Sep10',90,398,0),('S2',90,390,0),
                                 ('Dec09',179,396,0),('Dec10',0,396,9),('Dec10b',0,395,9)]:
        accrued=coupon*days/180
        rows.append((date,clean,accrued,clean+accrued,paid,clean+accrued+paid))
    return rows,[(D(x)*D(tax),D(x)*(1-D(tax))) for x in [2,8]]

def probe(cost='100',prior='100',base='99.50',shock='97.50'):
    return {k:(D(x)-D(shock))*4*D('.75')*100/5 for k,x in
            [('cost',cost),('prior',prior),('close',base)]}

def joint(rows,tax):
    if tax is None: return None
    changes=[sum(map(D,pair)) for pair in rows]
    loss=max(D(0),-min(changes))*(1-D(tax))
    return loss,loss>=5,-loss*10

def oracle(rows,tax):
    # Independent rational calculation, fixed denominator and full pass-through.
    remaining=min([F(120)]+[F(120)+(F(x)+F(y))*(1-F(tax)) for x,y in rows])
    return 120-remaining,remaining<=115,10000*(remaining/1000-F(120,1000))

def scenarios():
    for sql in ['', "DELETE FROM tax", "UPDATE price SET known_at='2026-09-10T16:31Z' WHERE source='Q1'",
                "DELETE FROM policy", "UPDATE price SET quote='101.50' WHERE source='S2a'"]:
        db=seed()
        if sql: db.execute(sql)
        print(sql or 'supplied',json.dumps(calculate_variant(db),default=str))
        db.close()
if __name__=='__main__':
    print(ledger(),ledger('.20')[1])
    for args in ({},{'prior':'99.75'},{'cost':'100.25'}):print(args,probe(**args))
    for rows in [[(-8,3),(1,-7)],[(-3,6),(-5,-2)]]:
        for t in ('0.25','0'):
            print(rows,t,joint(rows,t),oracle(rows,t))
    scenarios()
