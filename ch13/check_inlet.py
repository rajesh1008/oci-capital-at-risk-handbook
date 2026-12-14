"""Second derivation from dirty opening and closing package levels in dollars."""
from fractions import Fraction as F
def rebuild():
    for name,clean,r,whole,remove,base in [
        ('Dusk',9800,400000,600000,800000,1000000000),
        ('Drift',9550,650000,850000,1050000,1000000000),
        ('Frost',9450,350000,700000,750000,1010000000),
        ('Gale',9400,1000000,1500000,1400000,995000000)]:
        p=(clean+100)*5000
        q=(clean+100)*3000
        full=81100000-(p+q+whole)
        net=50700000-(p+r)
        after=F(3,4)*min(net,1600000)+max(net-1600000,0)
        closing=120600000-after-remove
        gap=F(3,25)*base-closing
        yield name,(F(full,1000),F(net,1000),after/1000,closing/1000,gap*10000/base)
if __name__=='__main__':
    from inlet import measure
    for name,expected in rebuild():
        actual=measure(name)
        assert tuple(actual[k] for k in ('economic','net','after','closing','fall'))==expected
        print(name,*expected,'PASS')
    wrong=3000-1000
    assert wrong!=expected[1]
    print('Planted closing R as gain: Gale net',wrong,'expected',expected[1],
          'after',wrong-400,'K1 loss',wrong-400+800)
