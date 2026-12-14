import unittest, math
from decimal import Decimal as D, localcontext
from valuation import *
class Value(unittest.TestCase):
    def test_cash_oracle(self):
        with localcontext() as ctx:
            ctx.prec=55
            for n in range(31):
                for b in (-9000,-100,0,100,499,500,501,525,650,1000):
                    p=price(n,b)
                    cash=D(p.numerator)/p.denominator
                    for _ in range(n):cash+=cash*D(b)/10000
                    self.assertLess(abs(cash-100),D('1e-48'))
    def test_contract(self):
        self.assertEqual(price(2,500),F(40000,441))
        self.assertEqual(price(0,450),100)
        self.assertTrue(price(2,-100)>100)
        for arg in [(2,-10000),(2,-15000),(-1,0),(2,.05),(True,500)]:
            with self.assertRaises(ValueError):price(*arg)
        for h in [0,-1,10500]:
            with self.assertRaises(ValueError):central(2,500,h)
    def test_rates(self):
        self.assertEqual(100/F(41,40)**4,100/F(1681,1600)**2)
        self.assertEqual(price(2,500),price(1,1025))
        self.assertEqual(price(1,650)-price(2,500),price(1,500)-price(2,500)-compare(1,500,1,150)[0])
    def test_coefficients(self):
        for h in [1,10,25,100,150]:
            g=F(21,20);x=F(h,10000)
            self.assertEqual(central(2,500,h),(2*g**3/(g*g-x*x)**2,2*(3*g*g-x*x)/(g*g-x*x)**2))
        self.assertGreater(central(2,500,1,2)[1],11000)
        self.assertEqual(compare(20,500,1,1)[1],compare(21,500,1,1)[1])
    def test_signed_error(self):
        for x in range(-500,501):
            a,l,q=compare(2,500,1,x)
            u=F(x,10500)
            self.assertEqual((a-q)/price(2,500),u**3*(4+3*u)/(1+u)**2)
            self.assertGreaterEqual(l,a)
    def test_interpolation(self):
        for n in (1,2,5,10):
            for h in (1,25,150):
                for x in (-h,0,h):
                    a,_,q=compare(n,500,1,x,h)
                    self.assertEqual(a,q)
        a,_,q=compare(2,500,1,25,150)
        self.assertGreater(q,a)
    def test_amounts(self):
        self.assertEqual([round(x*100) for x in compare(2,500,1000000,150)],[253701957,259151280,253598038])
        self.assertEqual([round(x*100) for x in compare(5,500,1000000,150)],[536453299,559661547,535676053])
        self.assertEqual([k for k,_ in packet()],['Z2','Z5'])
    def test_boundary(self):
        a,l,q=compare(2,500,1,150)
        missed=[i for i in range(999000,1001001) if q*i<2536500<=a*i]
        self.assertEqual(missed,list(range(999796,1000205)))
        self.assertTrue(l*978771<2536500<=l*978772)
        self.assertTrue(a*998547*3/4<1900000<=a*998548*3/4)
    def test_operator(self):
        self.assertEqual(card(0,0,'GT'),('BELOW',0,0,None))
        self.assertEqual(card(0,0,'GE'),('REFER',0,0,None))
        self.assertEqual(card(12000,0,'GT'),('REFER',-12000,12000,None))
        self.assertEqual(card(12000,12000,'GE'),('REFER',0,0,100))
        self.assertEqual(card(12000,None,None),('NO RULE',None,None,None))
        with self.assertRaises(ValueError):card(1,-1,'GT')
    def test_receipts(self):
        w=('West','risk')
        for branch in ['repeat','conflict','separate','future']:
            self.assertEqual(exercise(branch,30),exercise('repeat',30))
            totals,rows=exercise(branch)
            self.assertEqual(totals,(3,3600000))
            self.assertEqual(rows['North','risk'][1][0],'NO RULE')
        self.assertEqual(exercise()[1][w],(1,('REFER',0,0,100)))
        self.assertEqual(exercise('conflict')[1][w][1][0],'AMBIGUOUS')
        self.assertEqual(exercise('separate')[1]['West','funding'][1][0],'BELOW')
        self.assertEqual(exercise('missing')[1]['East','risk'][1][0],'NO LOSS DATA')
    def test_multiple_limits(self):
        self.assertEqual([r[0] for r in joint(2000000,4000000)],['REFER','BELOW','REFER'])
        self.assertEqual([r[0] for r in joint(2000000,4000000,10000000)],['REFER','BELOW','BELOW'])
        self.assertEqual([p for p in range(25) if all(row[0]=='BELOW' for row in joint(1000000,4000000+180000*p))],list(range(6)))
    def test_reassessment(self):
        self.assertEqual([round(x*100) for x in compare(3,500,500000,150)],[179942534,185108057,179819255])
        for t,cents in [(2,27970641),(5,68466546)]:
            self.assertEqual(round((1-price(t,650)/price(t,500))*1000000000),cents)
