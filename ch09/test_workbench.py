import unittest
from fractions import Fraction as F
import workbench as w
class Desk(unittest.TestCase):
    def test_cap(self):
        self.assertEqual(w.grid(),(4890000,5400000))
        for c in (0,89999,90000,90001,300000,600000):
            self.assertEqual(w.birch(c)[3],5400000-max(0,c-90000))
    def test_terms(self):
        self.assertEqual([w.birch(quote=q)[3] for q in (95,96,97,95)],[4890000,3690000,2550000,4890000])
        self.assertEqual(w.birch(limit=5000000)[-1],110000)
        self.assertEqual(w.birch(blocks=1600000)[3],6720000)
        self.assertRaises(ValueError,w.birch,None)
    def test_preserved(self):
        a=(1,'G','one','H18Q18',5400000)
        b=(2,'M7','two','old',100)
        r=w.assignments([a,b,a,(3,'F','two','old',3)])
        self.assertEqual(r,[('F',1,0),('G',1,1),('M7',1,0),('O',0,0),('R',0,0),('S',0,0)])
        self.assertRaises(ValueError,w.assignments,[a,(*a[:-1],0)])
    def test_coverage(self):
        rows=[(k,k,'one' if k=='G' else 'two','H18Q18',v) for k,v in zip('GOSFR',w.birch())]
        self.assertTrue(all(i==j==1 for k,i,j in w.assignments(rows)))
        self.assertIn(('G',2,2),w.assignments(rows+[(7,*rows[0][1:])]))
    def test_exam(self):
        self.assertEqual(w.quay()[:4],(-1,-6,5,1))
        self.assertEqual(w.quay(True)[:4],(-1.5,-6,4.5,0))
        for r,t in [(True,1621),(False,1625)]:
            self.assertEqual(w.quay(r,t-1,True)[0],'hold')
            self.assertEqual(w.quay(r,t,True),w.quay(r))
class Prices(unittest.TestCase):
    def test_account(self):
        for bp in range(-500,1501,5):
            y=F(bp,10000)
            for year in (1,2,5):
                cash=w.price(121,year,y)
                for _ in range(year):cash+=cash*y
                self.assertEqual(cash,121)
        self.assertEqual(w.price(121,2,F(1,10)),100)
    def test_convention(self):
        self.assertAlmostEqual(w.price(121,2,w.log(1.1),'continuous'),100,delta=1e-11)
        self.assertAlmostEqual(w.price(121,2,.1,'continuous'),99.06642112,places=7)
        for y in [None,-1,-2]:self.assertRaises(ValueError,w.price,121,2,y)
        self.assertRaises(ValueError,w.price,121,0,1)
        self.assertRaises(ValueError,w.price,121,2,1,'')
    def test_cash(self):
        factors={1:F('.96'),2:F('.90')}
        self.assertEqual(sum(w.pv(w.elm[::-1],factors).values()),F('99.3'))
        self.assertRaises(ValueError,w.pv,w.elm+w.elm[1:2],factors)
        self.assertRaises(ValueError,w.pv,w.elm,{1:1})
        x=w.fit()
        self.assertLess(abs(5*x+105*x*x-F('99.3')),F(1,10**19))
        self.assertLess(x,F('.96'))
    def test_horizon(self):
        b,s=w.ash()
        self.assertEqual((b-s)*400000,1042000)
        self.assertEqual(w.cash(F(955,990),2,1),b/F('.99'))
        self.assertEqual((b-w.cash(F('.94'),3,0))*400000,606000)
        self.assertRaises(ValueError,w.cash,1,3,3)
    def test_weights(self):
        h=F(1,10000)
        for k in (-200,-1,0,1,200):
            l,m,u=[w.price(121,2,F(1,10)+i*h) for i in (-1,0,1)]
            y=w.bumps(h,k*h)
            self.assertEqual(y[3],l*F(k*k-k,2)+m*(1-k*k)+u*F(k*k+k,2))
            if abs(k)<=1:self.assertEqual(y[3],y[4])
    def test_watch(self):
        v=[(100-x)*1000000 for x in w.bumps()[2:]]
        self.assertEqual([q>=3540000 for q in v],[True,False,False])
        self.assertEqual([q>=3538000 for q in v],[True,False,True])
    def test_twist(self):
        self.assertAlmostEqual(w.package_move(-.01,.01),-3.57820658,places=7)
        self.assertTrue(95<w.package_move(.01,.01)/w.package_move(.001,.001)<105)
    def test_interval(self):
        self.assertRaises(ValueError,w.middle,.96,.90,1.1)
        self.assertRaises(ValueError,w.middle,.96,.90,missing_promised=True)
        self.assertAlmostEqual(w.middle(.96,.9,1/3,'line'),94)
        self.assertAlmostEqual((w.middle(.96,.9,1/3)/100)**3,.96**2*.9)
        effect=w.middle(.95,.88)-w.middle(.96,.88)-w.middle(.95,.9)+w.middle(.96,.9)
        self.assertAlmostEqual(effect,100*(w.sqrt(.95)-w.sqrt(.96))*(w.sqrt(.88)-w.sqrt(.9)),places=11)
class Dates(unittest.TestCase):
    def test_fell(self):
        d={'2027-01-31':False,'2027-02-02':True}
        self.assertRaises(ValueError,w.fell,d)
        for flag,n in [(True,124),(False,125)]:
            a,p,v=w.fell(dict(d,**{'2027-02-01':flag}))
            self.assertEqual(a,F(183,184))
            self.assertEqual(p,'2027-02-01' if flag else '2027-02-02')
            self.assertAlmostEqual((v/3)**(123/n),.98)
    def test_wick(self):
        self.assertEqual(w.wick(100000),(39396000,38190000,1206000,False))
        self.assertRaises(ValueError,w.wick,None)
        for n in [0,100000,166666,166667,200000,400000]:
            b,s,l,alert=w.wick(n)
            self.assertEqual(l,F(3,100)*(40800000-2*(400000-n)))
            self.assertEqual(alert,n>=166667)
