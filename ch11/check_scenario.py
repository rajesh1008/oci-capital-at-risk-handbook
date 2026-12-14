"""Independent checks against algebraic prices, exhaustive tickets and hit counts."""
from fractions import Fraction as F
from math import comb
import scenario as s
for d in range(80,101):
    for x in range(60,91):
        assert s.loss(d,x)==F(39,2)-F((d-70)*x,100)
print('651 direct net-component prices')
for n in range(1,21):
    for b in range(101):
        p=F(b,100)
        expected=[comb(n,k)*p**k*(1-p)**(n-k) for k in range(n+1)]
        assert s.hits(p,n)==(expected[0],expected[1],sum(expected[2:]))
print('2020 draw configurations match exact binomial counts')
for w in range(65):
    tickets=[F('-3.46')]*(64-w)+[F('4.49')]*26+[F('5.5')]*10+[F('5.82')]*w
    for j in range(1,101):
        counts=dict(Channel=64-w,Breakwater=26,Shoal=10,Sound=w)
        assert s.model(s.LOSSES,counts,F(j,100))==tickets[j-1]
print('6500 weighted quantiles equal literal ticket selections')
for j in range(1,1001):
    p=F(j,1000)
    level=min(x for x in set(s.P20) if sum(y<=x for y in s.P20)>=p*20)
    assert s.sample(s.P20,p)==level
print('1000 P20 cumulative count inversions')
for a in range(101):
    for b in range(101):
        totals,bad,decision=s.allocate(((a,100-a),(b,100-b)))
        assert not bad and sum(totals)==1000 and decision==(9*a+b<=650)
print('10201 two-interval partitions in whole percentages')
for j in range(101):
    a,b=s.gannet(F(j,100))
    assert a[9]==36*j and a[8]==1200-12*j
    assert a[9]+b[9]==3600 and b[11]==3600 and b[5]==b[8]==0
print('101 income timings conserve Gannet annual amounts')
