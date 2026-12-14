import unittest as u
from reserve import *

class Bridge(u.TestCase):
    def test_receiving(self):
        for rate in range(100,201):
            p,o,d,_=receiving(rate)
            self.assertEqual(p+o,F(170*rate,100)-270)
            self.assertEqual(8+o-d,0)
        self.assertEqual(receiving()[:3],(-14,16,24))
    def test_sale(self):
        for count in range(101):
            for unit in (0,1,2):
                p=count*unit
                r=(100-count)*unit
                mark,remove,tax,oci,profit,end=sale(100,108,count,p,r)
                self.assertEqual(oci+profit,F(3*(p+r-108),4))
                self.assertEqual(6+oci,end)
                self.assertEqual(end,F(3*(r+count-100),4))
        with self.assertRaises(ValueError):sale(100,108,101,20,0)
        with self.assertRaises(ValueError):sale(100,108,25,24,72,4)
    def test_willow(self):
        self.assertEqual(sale(100,108,25,24,72),(-12,1,F(11,4),F(-33,4),F(-3,4),F(-9,4)))
        for d in range(4):
            _,_,_,o,p,c=sale(100,108,25,24,72,d)
            self.assertEqual(o+p,96+F(d,4)+F(1,4)-106)
            self.assertEqual(o,c-6)
    def test_bounds(self):
        self.assertEqual(bounds(2000000,2000000)[2],'CALL')
        self.assertEqual(bounds(2000001,3000000)[2],'BELOW')
        self.assertEqual(bounds(2000000,2200000)[2],'NOTICE')
        self.assertEqual(bounds(1600000,2000000)[2],'CALL')
        with self.assertRaises(ValueError):bounds(4,3)
    def test_public(self):
        data=dict(public())
        self.assertEqual(len(data),4)
        for k,d in data.items():
            self.assertEqual(reconcile(d)[1:],(0,0,0))
            if k[1]==2025:self.assertEqual(d['open'],data[k[0],2024]['close'])
        d=data['Group',2024]
        d['debt_adjust']*= -1
        self.assertEqual(reconcile(d)[1:3],(30,30))
    def test_books(self):
        self.assertEqual(books(4100),(225,0,225))
        self.assertEqual(books(3832)[1],201)
        self.assertEqual(books(3836)[1],198)
        for q in range(3200,4200):
            self.assertGreaterEqual(books(q)[2],books(q)[1])
    def test_archway(self):
        for n in range(50001):
            cost=920*n+1080*(50000-n)
            for mode in (True,False):
                p,o,c=arch(n,mode)
                self.assertEqual(p,(50000000-cost)*3//4)
                missing=max(0,20*(n-25000)) if mode else 0
                self.assertEqual(p+o,-3000000-missing)
                self.assertEqual(c,o+3000000)
        self.assertEqual(arch(25001)[0]+arch(25001)[1],-3000020)
    def test_bell(self):
        a=sale(80,88,20,19,54)
        b=sale(80,88,20,18,54)
        self.assertEqual(a[3],b[3])
        self.assertNotEqual(a[4],b[4])
        self.assertEqual(a[0],80*F(-5,100)+60*F(-5,100)-8)
        self.assertEqual(bell(54,990),'CALL')
        self.assertEqual(bell(55,1005),'BELOW')
        self.assertEqual(bell(55,1006),'LATE')
    def test_start(self):
        for k,v in [('prior',1000000),('first',988750),('corrected',989500)]:
            self.assertEqual(equity('South',k,v,-2250),987250)
        for owner,k,v in [('Other','corrected',989500),('South','first',989500)]:
            with self.assertRaises(ValueError):equity(owner,k,v)
class Intake(u.TestCase):
    def setUp(self):
        self.db=connect()
        self.addCleanup(self.db.close)
        for row in packet:receive(self.db,*row)
    def test_replay(self):
        self.assertEqual(receive(self.db,*packet[1]),'REPLAY')
        self.assertEqual(check(self.db,-8250,-2250),(-8250,[]))
        self.assertEqual(check(self.db,None,-2250),(-8250,['summary']))
        with self.assertRaises(ValueError):receive(self.db,'W17','sale17',2000)
    def test_overlap(self):
        receive(self.db,'new','sale17',1000)
        self.assertEqual(check(self.db,-8250,-2250),(None,[('sale17',2)]))
    def test_mismatch(self):
        self.db.execute("UPDATE received SET leg='wrong' WHERE leg='price_tax'")
        self.assertEqual(check(self.db,-8250,-2250),(None,[('price_tax',0),('wrong',-1)]))
    def test_date(self):
        receive(self.db,'future','sale17',1000,'2026-09-11')
        self.assertIsNone(check(self.db,-8250,-2250)[0])
    def test_atomic(self):
        self.db.execute("INSERT INTO snapshots VALUES ('p',-3000,750,-2250)")
        self.db.commit()
        with self.assertRaises(RuntimeError):replace(self.db,True)
        self.assertEqual(list(self.db.execute('SELECT version FROM snapshots')),[('p',)])
        self.assertEqual(replace(self.db),-1500)
        with self.assertRaises(sqlite3.IntegrityError):replace(self.db)
        self.assertEqual(list(self.db.execute("SELECT net FROM snapshots WHERE version='c'")),[(-1500,)])

class Capital(u.TestCase):
    def test_base(self):
        a,b,c=cc1()
        self.assertEqual(a,78713)
        self.assertEqual(b,60967)
        self.assertEqual(round(c*1000),123)
    def test_gap(self):
        for dc in range(-12,13):
            for dr in range(-100,101):
                q,b=ratio(600,5000,dc,dr)
                self.assertEqual(b,10000*(dc-F(3,25)*dr)/(5000+dr))
                self.assertEqual(q*(5000+dr),600+dc)
        self.assertGreater(ratio(600,5000,-10,50)[1],F(-318,10))
        self.assertLess(ratio(600,5000,-10,0)[1]+ratio(600,5000,0,50)[1],F(-318,10))
    def test_missing(self):
        for args in [(1,0,1,1),(600,5000,None,50),(600,5000,0,-5000),(600,5000,False,0)]:
            with self.assertRaises(ValueError):ratio(*args)
