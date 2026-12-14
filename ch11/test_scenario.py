import unittest
from fractions import Fraction as F
from itertools import permutations
import scenario as s
class Scenario(unittest.TestCase):
    def test_two_wrong_intervals(self):
        amounts,bad,flag=s.allocate(((70,60),(50,20)))
        self.assertEqual((sum(amounts),bad,flag),(1240,[0,1],None))
        self.assertEqual(sum(s.allocate(((70,60),(50,20)),(1000,1100,2000))[0]),760)
        self.assertIsNone(s.allocate(((-5,105),(50,50)))[2])
        with self.assertRaises(ValueError):s.allocate(((70,30),(None,50)))
    def test_revision(self):
        self.assertEqual(s.allocate(((60,40),(50,50))),([590,410],[],True))
        self.assertEqual(s.allocate(((70,30),(50,50))),([680,320],[],False))
    def test_register(self):
        rows,extra,sub,total=s.register()
        self.assertEqual((sub,total),(2200,2200))
        self.assertEqual(sum(r[-1] for r in rows if r[2]!=None),1000)
        self.assertEqual(sum(r[-1] for r in rows if r[0]!='FEE'),400)
        self.assertEqual(s.register(7)[2:],(400,None))
    def test_conflict(self):
        for sql in ["insert into decision values ('d','FEE','cancel',1800,9)",
                    "insert into decision values ('d','OTHER','retain',0,9)",
                    "update decision set amount=null where id='FEE'",
                    "update decision set kind='unknown' where id='FEE'"]:
            self.assertIsNone(s.register(9,sql)[3])
    def test_cancellation(self):
        patch="""update opening set balance=1000 where id='INT';
        update opening set balance=-600 where id='REC';
        delete from decision;
        insert into decision select id,id,'retain',0,1 from opening where id!='FEE';
        insert into decision values ('cancel','FEE','cancel',1800,10);"""
        self.assertIsNone(s.register(9,patch)[3])
        self.assertEqual(s.register(10,patch)[3],400)
    def test_income(self):
        for f,income in [(F(1,3),1200),(F(1,4),900),(F(3,10),1080)]:
            a,b=s.gannet(f)
            self.assertEqual((a[9],b[11],b[8]),(income,3600,0))
            self.assertEqual(a[9]+b[9],3600)
            self.assertEqual(a[3],2*a[7])
        self.assertIsNone(s.gannet(None))
    def test_prices(self):
        self.assertEqual([s.loss(96,75),s.loss(96,70)],[0,F('1.3')])
        self.assertEqual(list(s.LOSSES.values()),list(map(F,('5.5','-3.46','4.49','5.82'))))
        with self.assertRaises(ValueError):s.loss(90,-70)
    def test_max(self):
        for seq in permutations(s.LOSSES.items()):
            r=s.assess(list(s.PF),seq,F('5.75'))
            self.assertEqual((r['maximum'],r['leaders']),(F('5.82'),['Sound']))
        self.assertEqual(s.assess(['x','y'],[('x',1),('y',1)],1)['leaders'],['x','y'])
    def test_holds(self):
        for seq,act in [([('x',1)],'CALL'),([('x',-1)],'HOLD'),([('x',1),('x',1)],'HOLD')]:
            r=s.assess(['x','y'],seq,1)
            self.assertEqual((r['decision'],r['maximum']),(act,None))
        self.assertIsNone(s.assess(['x'],[('x',10)],1,False)['bound'])
    def test_path(self):
        for m,draw in [('75.46','8.96'),('62.25','9.75')]:
            path=s.journey([72,F(m),F('66.5')])
            self.assertEqual(max(x[1] for x in path),F(draw))
            self.assertEqual(path[-1][0],F('5.5'))
        self.assertEqual(max(x[1] for x in s.journey([72,62,80])),10)
        with self.assertRaises(ValueError):s.journey([72,None,65])
    def test_no_future(self):
        m=F('62.25')
        for end,out in [('66.5','64.175'),('56.25','59.05'),('61.85','61.85')]:
            keep,cash=s.noon(m)
            self.assertEqual(cash+keep*m,F('62.05'))
            self.assertEqual(s.finish((keep,cash),F(end)),F(out))
    def test_event_replay(self):
        history={}
        for _ in range(2):self.assertEqual(s.replay(history,'PF4-v1',F('65.5')),(F('.5'),F('32.55')))
        self.assertEqual(len(history),1)
        with self.assertRaises(ValueError):s.replay(history,'PF4-v1',F('65.5'),True)
        self.assertEqual(s.noon(F('65.5'),True),(1,0))
    def test_sample(self):
        self.assertEqual([s.sample(s.P20,F(p,100)) for p in [1,90,95,99,100]],[-3,4,6,10,10])
        self.assertEqual(s.sample(s.P20,F('.95'),7),F('6.2'))
        self.assertEqual(s.sample(s.P20[:-1]+[6],F('.95'),7),6)
        for p in [0,-1,0.95,2]:
            with self.assertRaises(ValueError):s.sample(s.P20,p)
    def test_votes(self):
        rows=list(s.LOSSES.values())
        self.assertEqual(s.sample(rows,F('.9')),F('5.82'))
        self.assertEqual(s.sample(rows+[rows[1]]*10,F('.9')),F('5.5'))
    def test_weights(self):
        for w,ans in [(4,'5.5'),(5,'5.5'),(6,'5.82')]:
            weights=dict(Channel=64-w,Breakwater=26,Shoal=10,Sound=w)
            self.assertEqual(s.model(s.LOSSES,weights,F('.95')),F(ans))
        for weights in [dict(x=100),dict(x=101,y=-1),dict(x=30,y=50)]:
            with self.assertRaises(ValueError):s.model(dict(x=1,y=2),weights,F('.95'))
    def test_draw(self):
        self.assertEqual(s.hits(F(1,2),3),(F(1,8),F(3,8),F(4,8)))
        self.assertLess(F('.99')**299,F('.05'))
        self.assertGreater(F('.99')**298,F('.05'))
    def test_inlet(self):
        self.assertEqual(s.inlet(8)['decision'],'HOLD')
        self.assertEqual(s.inlet(9)['decision'],'CALL')
        self.assertIsNone(s.inlet(9)['maximum'])
        self.assertEqual(s.inlet(15)['maximum'],4800000)
    def test_parcels(self):
        self.assertEqual(s.parcels(50,'full'),(4800,3000,1800,False,750,2250))
        self.assertEqual(s.parcels(60,'full'),(4800,3600,1200,True,900,2700))
        self.assertEqual(s.parcels(50,'zero')[-1],3000)
        self.assertIsNone(s.parcels(50,None)[-1])
        self.assertIsNone(s.parcels(None,'full')[3])
