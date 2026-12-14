import unittest
from fractions import Fraction as F
from itertools import permutations
import factors as m

class Factors(unittest.TestCase):
    def test_cut(self):
        a=m.cut(10)
        self.assertEqual(a[2:],(1206000,28642500,None,'HOLD'))
        self.assertEqual([row[-1] for row in a[0]][-2:],['different instant','late'])
        self.assertEqual(m.cut(15)[-2:],(2874300,'CALL'))
    def test_edges(self):
        patch="update feed set received=10 where message='x2';"
        self.assertEqual(m.cut(10,patch)[-1],'CALL')
        for extra in ("observed=-1","unit='USD_per_EUR'","received=11"):
            self.assertEqual(m.cut(10,patch+"update feed set "+extra+" where message='x2'")[-1],'HOLD')
    def test_population(self):
        for n,sql in [(0,"delete from feed where series='X'"),(2,"insert into feed values ('dup','X',0,10,'EUR_per_USD','4/5')")]:
            data=m.cut(15,sql)
            self.assertEqual(data[1][-1],('X',n,None))
            self.assertEqual(data[-1],'HOLD')
        self.assertEqual(m.cut(15,"delete from feed where series='G'")[-2],2874300)
    def test_bad_mark(self):
        with self.assertRaises(ValueError):m.grid(extra=1)
        with self.assertRaises(ValueError):m.grid(x=(0,1))
    def test_fx_oracle(self):
        v=m.grid()
        self.assertEqual(v['000'],39396000/F(5,4))
        self.assertEqual(v['001'],39396000/F(4,3))
        self.assertEqual(v['000']-v['001'],1969800)
        self.assertEqual(v['111'],38190000*F(3,4))
    def test_all_orders(self):
        v=m.grid()
        paths,mean=m.allocate(v)
        terms,other=m.split(v)
        self.assertEqual(len(paths),6)
        for path in paths.values():self.assertEqual(sum(path),2874300)
        self.assertEqual(mean,other)
        self.assertEqual(mean,m.allocate(v,list(permutations(range(3)))[::-1])[1])
        self.assertGreater(sum(terms[k] for k in (1,2,4)),2900000)
        self.assertLess(sum(terms.values()),2900000)
    def test_missing(self):
        v=m.grid()
        del v['101']
        with self.assertRaises(ValueError):m.allocate(v)
        with self.assertRaises(ValueError):m.allocate(m.grid(),[(0,1,2)]*6)
    def test_no_change(self):
        v=m.grid(x=(F(4,5),)*2)
        self.assertEqual(len(set(v.values())),4)
        for path in m.allocate(v)[0].values():self.assertEqual(path[2],0)
    def test_offset(self):
        v=m.grid(g=(F(1,100),F(2,100)),issuer=(F(1,49),)*2)
        self.assertEqual(v['000'],v['110'])
        self.assertGreater(v['100']+v['010'],2*v['000'])
    def test_nodes(self):
        for r,s,expected in [(0,0,'98.214561'),(2,0,'94.647152'),(0,1,'96.405784'),(2,1,'92.936822')]:
            self.assertEqual(round(m.orchard(r,s),6),F(expected))
    def test_allowance(self):
        a,b=[m.wattle(h) for h in (5000000,25000000)]
        self.assertEqual(a[1],-300000)
        self.assertEqual(round(a[2],2),F('-1508777.30'))
        self.assertEqual(b[2]-a[2],2000000)
        self.assertEqual(sum(a[1:]),sum(b[1:]))
    def test_premium(self):
        for value in [96,100,104]:
            self.assertEqual(m.sandy(value,value)[2],F(100-value,10))
        self.assertEqual(m.sandy(96,94),(F('-12.4'),-10,F('-2.4')))
    def test_red(self):
        self.assertEqual(m.millrace(),[(2,'CALL'),(None,'REFER')])
        self.assertEqual(m.millrace(F(9,2)),m.millrace(4,4))
        self.assertEqual(m.millrace(5)[1],(F('1.6'),'quiet'))
        self.assertEqual(m.millrace(4)[1],(F('2.4'),'CALL'))
    def test_gap(self):
        self.assertEqual(m.gap([(1,-20),(2,20)]),(20,0))
        self.assertEqual(m.gap([(2,-20),(1,8),(3,12)]),(12,0))
        with self.assertRaises(ValueError):m.gap([(1,-20),(1,20)])
    def test_fair(self):
        self.assertIsNone(m.stone('unknown'))
        self.assertIsNone(m.stone('eligible'))
        for values in [m.stone('confirmed absent'),m.stone('eligible',F('-4.5'))]:
            self.assertEqual(sum(values),F('-1.8'))
        self.assertEqual(m.stone('eligible',F('-4.5')),(F('-.3'),F('-1.5')))
    def test_cumulative(self):
        a,b,c=m.water(m.W)
        self.assertEqual(b,(F('1.7'),F('.7'),F('-.2')))
        self.assertEqual(c,(F('1.1'),F('-.6'),F('.3')))
        self.assertEqual(a[2]+b[2],0)
        self.assertEqual(m.water(m.W[1:2])[0][0],b[0])
        with self.assertRaises(ValueError):m.water([(1,2)])
    def test_settlement(self):
        for t,p in [(0,F('1.5')),(1,F('3.5')),(None,F('2.5'))]:
            rows=m.release(F(1,2),t)
            self.assertEqual(rows[0][0],p)
            self.assertEqual(tuple(map(sum,zip(*rows)))[:2],(5,-2))
            self.assertEqual(rows[-1][-2:],(0,5))
        self.assertEqual(m.release(F(2,5))[0],(2,F('-.8'),F('1.2'),0))
        self.assertEqual(m.release(F(1,4))[0][0],F('1.25'))
    def test_excluded(self):
        a,b,c=[m.silk(F('1.9'),F('-.3')),m.silk(F('1.9'),F('.3')),m.silk(F('2.1'),F('-.5'))]
        self.assertEqual(a,(F('1.6'),F('1.8'),F('.1'),F('-.3'),F('-.2')))
        self.assertEqual(a[1],b[1])
        self.assertEqual(a[-1],c[-1])
        self.assertNotEqual(a[2],c[2])
    def test_closed(self):
        self.assertEqual(m.discontinued(F('1.8'),True,F('-.5')),(F('1.8'),F('-.5'),0))
        self.assertEqual(m.discontinued(F('1.8'),False,F('-.5')),(0,F('1.3'),F('-1.8')))
        self.assertIsNone(m.discontinued(F('1.8'),None))
        self.assertEqual(m.discontinued(F('-.9'),True,0,F('.3')),(F('-.6'),F('-.3'),F('.3')))
        with self.assertRaises(ValueError):m.discontinued(-1,True,0,2)
