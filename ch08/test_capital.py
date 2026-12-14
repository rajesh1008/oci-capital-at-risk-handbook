import unittest
from fractions import Fraction as F
from collections import Counter
import capital as c

class Capital(unittest.TestCase):
    def test_pool(self):
        for i in range(-400,401):
            x=F(i,100)
            self.assertEqual(c.pool(x),min(F(13,4),max(0,x+F(5,4))))
    def test_authority(self):
        for p in (None,False): self.assertRaises(ValueError,c.pool,3,p)
    def test_archive(self):
        for decision in (True,False):
            self.assertRaises(ValueError,c.election,False,None,decision)
            self.assertRaises(ValueError,c.election,False,decision,not decision)
            self.assertRaises(ValueError,c.election,False,decision,decision,event=True)
        self.assertEqual(c.election(True,None,None),'outside')
        self.assertRaises(ValueError,c.election,True,True,True)
    def test_holdings(self):
        for price in range(80,121):
            for q in range(101):
                sold=F(q,100)
                for t in [F(1,4),F(1,5)]:
                    amount=(price-100)*(1-t)
                    for flag in (True,False):
                        route=c.election(False,flag,flag)
                        n,a,e=c.debt(route,price,sold,t)
                        self.assertEqual(n,600+amount*(sold if flag else 1))
                        self.assertEqual(e,(100 if flag else price)*(1-sold))
                        self.assertEqual(a,n-600-amount)
    def test_discount(self):
        self.assertEqual(c.debt('lake',92,cost=97)[2],97)
    def test_hedges(self):
        self.assertEqual(c.debt('lake',92,nonfv=3,fv=1)[0],600)
        self.assertEqual(c.debt('ridge',92,nonfv=3,fv=1)[0],595)
    def test_range(self):
        self.assertRaises(ValueError,c.debt,'lake',90,2)
        for d in (0,-1): self.assertRaises(ValueError,c.assess,600,5000,600,d)
    def test_independent_ratio(self):
        for d in range(4900,5101):
            for n in range(590,611):
                fall,gap,w,b=c.assess(600,5000,n,d)
                self.assertEqual(fall,F(1200*d-10000*n,d))
                self.assertEqual(w,118812*d>=1000000*n)
                self.assertEqual(b,1188*d>10000*n)
                self.assertEqual(gap,F(10000*n-1188*d,10000))
    def test_boundaries(self):
        self.assertEqual(c.assess(600,5000,F('599.94'),5050)[2:],(True,False))
        self.assertTrue(c.assess(600,5000,F('599.939999'),5050)[3])
        self.assertEqual(c.assess(600,5000,118812,1000000)[2:],(True,False))
        self.assertEqual(c.assess(600,5000,594,4992)[0],F(525,52))
    def test_arrival(self):
        for cut in range(13,32):
            self.assertEqual(c.packet((c.R2,c.G6,c.R1,c.R2),cut)[0],'R1' if cut<26 else 'R2')
        self.assertEqual(c.packet([c.R1,c.R2._replace(minute=31)])[0],'R1')
    def test_scope(self):
        for i in range(5):
            wrong=list(c.SCOPE);wrong[i]='different'
            self.assertRaises(ValueError,c.packet,[c.R1._replace(scope=tuple(wrong))])
    def test_reject(self):
        for record in (c.R2._replace(confirmed=False),c.R2._replace(replaces='G6'),
                       c.R1._replace(amount=5050),c.R2._replace(minute=12)):
            self.assertRaises(ValueError,c.packet,[c.R1,record])
    def test_replay(self):
        self.assertEqual(c.packet()[1],(F(1200,101),F(3,50),True,False))
        self.assertEqual(c.packet(cut=20)[1],(F(200,21),F('1.248'),False,False))
    def test_inventory(self):
        ledger=c.registry()
        self.assertEqual(len(ledger),64)
        self.assertEqual({k for k,v in ledger.items() if v[0]!='excluded'},c.allowed())
        self.assertEqual(Counter(v[1] for v in ledger.values()),{'C':12,'H':12,'CH':4,'':36})
        self.assertEqual(Counter(v[0] for v in ledger.values()),dict(approved=26,pending=3,missing=6,unknown=1,excluded=28))
    def test_coverage(self):
        self.assertEqual(c.reconcile(),[('REGADS','approved',0),('REGBDS','approved',0),
                                         ('RUGBDT','unknown',1),('RUGBIS','approved',2)])
