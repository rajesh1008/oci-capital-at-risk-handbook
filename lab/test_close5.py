from close5 import *
import unittest, itertools
from retest import generate
class Controls(unittest.TestCase):
    def test_warning(self):
        self.assertEqual([warn(5000000+i*180000) for i in range(7)],[(False,False)]*3+[(True,False)]*3+[(True,True)])
        self.assertEqual(warn(5399999),(False,False))
        self.assertEqual(warn(5400000),(True,False))
        self.assertEqual(warn(6080000,10000000),(False,False))
        self.assertEqual(warn(6080000,approved=False),(None,True))
        self.assertEqual(warn(None),(None,None))
        with self.assertRaises(ValueError):warn(0,0)
    def test_bounds(self):
        for tick in [0,539,540,541,600,601]:
            a,b=interval(tick)
            nums=[x for x in range(max(0,a-1),b+2) if (x+5000)//10000==tick]
            self.assertEqual(nums,list(range(a,b+1)))
            for threshold in (5400000,6000000):
                flags={x>=threshold for x in nums}
                self.assertEqual(decide(a,b,threshold),'OPEN' if len(flags)==2 else 'YES' if True in flags else 'NO')
        self.assertEqual([sum(x) for x in zip(interval(100),interval(440))],[5390000,5409998])
    def test_books(self):
        self.assertEqual(population({},{},True,True),(0,True))
        self.assertEqual(population({'B':10},{'B':(10,50000)},True,True),(0,False))
        self.assertEqual(population({'a':1,'b':1},{'a':(1,-80000),'b':(1,80000)},True,True),(0,False))
        self.assertEqual(population({'a':1,'b':1},{'a':(1,-80000),'b':(1,80000)},True,False),(80000,False))
        self.assertIsNone(population({'W':30},None,False,True)[0])
        self.assertIsNone(population({'a':10,'b':20},{'a':(20,0),'b':(10,0)},True,True)[0])
    def test_delivery(self):
        for i in range(11):self.assertEqual(weir(30+i,i),600000)
        self.assertEqual(weir(30,0,executed=2),450000)
        self.assertIsNone(weir(30,0,confirmed=31))
        self.assertEqual(weir(30,0,confirmed=31,cut=35),600000)
        with self.assertRaises(ValueError):weir(42,12)
    def test_reference(self):
        for values in [(-8,3,1,-7),(-4,-2,2,-3),(-4,-1,2,-3),*itertools.product(range(-2,3),repeat=4)]:
            for rate in (2500,0):
                joint,mixed,net,call,bp=shock(fixture(values),rate)
                self.assertEqual((F(max(joint.values()),1000000),F(mixed,1000000),F(net)/1000000,call,F(bp)),oracle(values,F(rate,10000)))
    def test_exceptions(self):
        base=fixture((-8,3,1,-7))
        self.assertEqual(shock(base,None)[2:],(None,None,None))
        self.assertEqual(shock(base,0,5000)[2:],(6000000,True,-30))
        self.assertEqual(shock(base,0,None)[2:],(6000000,True,None))
        for broken in [base[:-1],base+base[:1]]:
            with self.assertRaises(ValueError):shock(broken)
        self.assertEqual(max(shock(fixture((-8,-7,1,3)))[0].values()),15000000)
        self.assertEqual(max(shock(base)[0].values()),6000000)
    def test_grid(self):
        rows,total=grid()
        self.assertEqual(total,-1)
        self.assertEqual([(r['lot'],r['refs']) for r in rows],[('E31','CE'),('H22','CH'),('O17','CO')])
        swap="UPDATE approval SET basis=CASE WHEN ref='CO' THEN 'TRADING' WHEN ref='CE' THEN 'AFS' ELSE basis END;"
        self.assertEqual(grid(swap)[1],1)
        self.assertEqual(grid(swap+"UPDATE position SET prior=100,mark=98")[1],-2)
        self.assertEqual(grid("UPDATE position SET prior=100,mark=98")[1],-2)
        self.assertEqual(grid("CREATE TEMP TABLE tmp AS SELECT * FROM position; DELETE FROM position; INSERT INTO position SELECT * FROM tmp ORDER BY lot DESC;"),grid())
    def test_guard(self):
        for cmd in ["DELETE FROM position WHERE lot='O17'","INSERT INTO position VALUES('US','X','XX',1,1)","UPDATE approval SET security='BAD'","UPDATE approval SET ends=0","UPDATE approval SET starts=1","INSERT INTO approval VALUES('CO2','US','O17','OAK5','TRADING',0,60,10)"]:
            self.assertIsNone(grid(cmd)[1])
        late="UPDATE approval SET known=31 WHERE ref='CO'"
        self.assertIsNone(grid(late)[1])
        self.assertEqual(grid(late,35)[1],-1)
    def test_published(self):
        a=list(filing())
        self.assertEqual(a[-2:], [('2025','AFS',69958,-1762,68135),('2025','HTM',70110,-2126,70105)])
        self.assertEqual(sum(r[-1] for r in a[-2:]),138240)
        self.assertEqual(a[2][3]-a[0][3],1697)
    def test_components(self):
        for fair in range(90,106):
            for estimate in range(11):
                for sale in (True,False):
                    basis,allowance,earnings,reserve=rowan(fair,estimate,sale)
                    self.assertEqual(basis-allowance+reserve,fair)
                    self.assertEqual(earnings+reserve,fair-100)
        self.assertEqual(rowan(96,'1.5'),(100,1.5,-1.5,-2.5))
        self.assertEqual(rowan(96,3),(100,3,-3,-1))
        self.assertEqual(rowan(96,6),(100,4,-4,0))
        self.assertEqual(rowan(96,'1.5',True),(96,0,-4,0))
        self.assertEqual(inherited('.40'),(D('97.40'),D('-2.60')))
        self.assertIsNone(inherited(None))
    def test_fresh(self):
        for i in range(100):
            p,k=generate(i)
            self.assertEqual(k['opening']+k['period'],k['closing'])
            self.assertEqual(k['earlier_loss'],k['now_loss']-k['period'])
            self.assertEqual(k['now_call'],p['inclusive'])
            self.assertEqual(k['earlier_loss'],k['mirror_gross']*(100-p['benefit_percent'])/100)
    def test_rights(self):
        for locked in range(61):
            for received in range(21):
                result=river(locked,received,0)
                self.assertEqual(result['own_loss'],1440000)
                self.assertEqual(result['deliverable'],locked<=35)
        self.assertEqual(river(20,15)['wrong_loss'],1320000)
        self.assertEqual(river(10)['wrong_loss'],1680000)
        self.assertFalse(river(proposed=50)['deliverable'])
        with self.assertRaises(ValueError):river(20,14,15)
    def test_hill(self):
        for coupon in range(13):
            first,second=hill(coupon)
            self.assertEqual(first[-1],F((100+coupon)*20,21))
            self.assertEqual(second[-1],0)
            self.assertEqual(first[1]+second[1],100+2*coupon-first[0])
        a,b=hill()
        self.assertEqual(hill(5)[0][0],100)
        self.assertEqual(hill(2)[0][0]+a[0],200)
        self.assertEqual(a[1]+101-a[-1],109-a[0])
        self.assertEqual(b[1]-(101-a[-1]),7)
