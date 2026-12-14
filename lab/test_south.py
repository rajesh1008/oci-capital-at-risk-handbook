import unittest as u
from south import *

class Returns(u.TestCase):
    def test_hill(self):
        for n in list(range(0,1000001,1000))+[538461,538462]:
            profit,oci,reserve,interest=hill(n)
            self.assertEqual(profit,-1-F(13*n,7000000))
            self.assertEqual(profit+oci,-2)
            self.assertEqual(oci,reserve+F(13,7))
            self.assertEqual(interest+profit,F(29,7))
        self.assertLess(hill(538461)[1],0)
        self.assertGreater(hill(538462)[1],0)
    def test_bad_hill(self):
        for x in (True,None,-1,1.5,1000001):
            with self.assertRaises(ValueError): hill(x)
    def test_transposed(self):
        total=lambda r:tuple(map(sum,zip(*r.values())))
        self.assertEqual(total(west()),(183,48,-6,-3))
        self.assertEqual(total(west()),total(west(swap=True)))
        self.assertNotEqual(west()['K1'],west(swap=True)['K1'])
        self.assertEqual(total(west(56)),(182,48,-7,-3))
        self.assertEqual(total(west(56,True)),(182,48,-6,-4))
    def test_models(self):
        for m,answer in zip(('collect','both','fair',None),('AC','DEBT_OCI','FVTPL','HOLD')):
            self.assertEqual(classify('PASS',m),answer)
            self.assertEqual(classify('FAIL',m),'FVTPL')
            self.assertEqual(classify(None,m),'HOLD')
    def test_reed(self):
        for a,b,c in product(range(2),repeat=3):
            p=f'{a}{b}{c}'
            self.assertEqual(120000-sum(reed(p)),300*a+200*b+100*c)
            self.assertEqual(120000-sum(reed(p,False)),100*(a+b+c))
            self.assertEqual(reed(p)==reed(p,False),not (a or b))
        self.assertEqual(reed('101'),[5000,4900,4900,104800])
        with self.assertRaises(ValueError): reed('01?')
    def test_full_sales(self):
        for price in range(51):
            for e,t in [(False,False),(True,False),(True,True)]:
                profit,oci,direct,left=sale(price,e,t)
                self.assertEqual(profit+oci,price-17)
                self.assertEqual(-3+oci-direct,left)
                self.assertEqual(profit,0 if e else price-20)
                self.assertEqual(left,price-20 if e and not t else 0)
        with self.assertRaises(ValueError):sale(17,False,True)
    def test_marsh(self):
        self.assertEqual(marsh(98,97,1,5,0),(-4,3,2))
        self.assertEqual(marsh(97,97,5,5,100),(2,-2,0))
        for n,end,first in product(range(101),range(94,103),(False,True)):
            p,o,r=marsh(97,end,5,5,n,first)
            cash=F(n*(97 if first else end),100)
            keep=F((100-n)*end,100)
            self.assertEqual(p+o,cash+keep-97)
            self.assertEqual(r,keep-F((100-n)*95,100))
            self.assertEqual(p,cash-F(95*n,100))

class Packet(u.TestCase):
    def setUp(self):
        self.db=connect()
        self.addCleanup(self.db.close)
    def test_replay(self):
        self.db.execute(insert,record)
        a=lantern(self.db,990)
        self.assertEqual(a,('EVIDENCE NOTICE',{'YES':(191,82,108,-1,0,-6,0),'NO':(191,82,108,-3,2,0,0)}))
        self.assertEqual(lantern(self.db,1010)[0],'BELOW')
        self.assertEqual(lantern(self.db,1010,33)[0],'CALL')
        self.assertEqual(lantern(self.db,990),a)
        for price in range(28,41):
            for op,cl,cash,p,o,d,r in lantern(self.db,990,price)[1].values():
                self.assertEqual(cl+cash-op,p+o)
    def test_cut(self):
        for time,want in ((1010,'YES'),(1011,'HOLD')):
            self.db.execute('delete from register')
            self.db.execute(insert,record[:5]+(time,)+record[6:])
            self.assertEqual(admit(self.db,1010),want)
    def test_errors(self):
        self.db.execute(insert,record)
        with self.assertRaises(sqlite3.IntegrityError):self.db.execute(insert,record)
        self.db.execute(insert,('D2',)+record[1:])
        self.assertEqual(admit(self.db,1010),'HOLD')
        self.db.execute("delete from register where version='D1'")
        self.db.execute("update register set covered=999999")
        self.assertEqual(admit(self.db,1010),'HOLD')
        self.db.execute("update register set covered=1000000,decided='2026-07-02'")
        self.assertEqual(admit(self.db,1010),'HOLD')
        with self.assertRaises(sqlite3.IntegrityError): self.db.execute("update register set checked=800")
    def test_no(self):
        self.db.execute(insert,record[:6]+('NO',1000000))
        self.assertEqual(lantern(self.db,1010)[0],'CALL')

class Currency(u.TestCase):
    def test_cross(self):
        for amount,rate in product(range(80,101),range(140,161)):
            v,p,o=foreign(90,amount,150,rate,100)
            self.assertEqual(v,F(amount)/F(100,rate)-135)
            self.assertEqual(o,F((amount-100)*rate,100)+15)
            self.assertEqual(p,rate-150)
            self.assertEqual(foreign(90,amount,150,rate,'ELECTED'),(v,0,v))
        with self.assertRaises(ValueError):foreign(90,85,150,0,100)
        with self.assertRaises(ValueError):foreign(90,85,150,160,None)
