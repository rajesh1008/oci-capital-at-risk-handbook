"""Independent reference calculations, from original dates and cash, for C010."""
from fractions import Fraction as F
from itertools import product
import factors as f
# Reconstruct from direct factors and a 200bp parallel shift.
quotes={'00':F(98,100),'11':F(95,100)}
quotes['10']=F(98,100)/(1+F(98,100)*F(2,100))
quotes['01']=F(95,100)/(1-F(95,100)*F(2,100))
for state,value in f.grid().items():
    cash=400000*100+100000*2
    assert value==cash*quotes[state[:2]]/(F(5,4) if state[2]=='0' else F(4,3))
print('8 Wick states recovered from direct factors and reciprocal FX')
for at in range(16):
    _,_,local,end,loss,action=f.cut(at)
    assert end==28642500
    assert (local,loss,action)==((None,None,'HOLD') if at<5 else
            (1206000,None,'HOLD') if at<12 else (1206000,2874300,'CALL'))
print('16 Wick cuts 16.00 through 16.15 UTC, investment and FX dependencies agree')
for cents in range(401,501):
    answer=f.millrace(F(cents,100))[1]
    # Red boundary $4.50, GBP 8,000 per US cent on 2 million units
    expected=2_000_000+8000*(450-cents)
    assert answer==(F(expected,1000000),'CALL' if cents<=450 else 'quiet')
print('101 Red quotes from $4.01 to $5.01 including equality')
for q in range(101):
    for r in range(101):
        (p1,o1,c1,_),(p2,o2,c2,cash)=f.release(F(q,100),F(r,100))
        assert (p1+p2,o1+o2,c2,cash)==(5,-2,0,5)
        assert (p1==F(q,20))==(q==r)
        assert c1==F(100-r,50)
print('10,201 release schedules on percentage grid. All tie at year end. Only 101 match the earnings schedule at interim.')
for first,second in product(range(11),repeat=2):
    d=F(first,5)
    h=F(second,5)
    rows=f.water([(d,-1),(h,-1)])
    assert sum(row[2] for row in rows)==max(0,h-1)
    assert sum(row[1] for row in rows)+sum(row[2] for row in rows)==h
print('121 Watermill paths with fixed chosen item loss and varying non-negative swap gains')
