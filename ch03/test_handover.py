import unittest
from handover import *
class Shift(unittest.TestCase):
    def test_disposal(self):
        z=sale()
        self.assertEqual((z['cash'],z['earned'],z['reserve']),tuple(map(D,('84.775','.475','-1.785'))))
        for n in range(106):
            z=sale(D(n)/1000)
            self.assertEqual(z['equity'],D('103.276')+z['net_income']+D('.595'))
    def test_pools(self):
        self.assertEqual([sale(pool=p)['loss'] for p in ('uncapped','deferred','shared')],list(map(D,['3.315','3.615','3.72'])))
        self.assertEqual(sale(priority='.120')['loss'],D('3.84'))
        with self.assertRaises(ValueError):sale(priority='.181')
        with self.assertRaises(ValueError):sale(pool=None)
    def test_cash(self):
        self.assertEqual(cashwalk(),tuple(map(D,('46.291','965.216','103.216'))))
        self.assertEqual(4384-15617+4695,-6538)
    def test_perimeter(self):
        self.assertEqual(pair()['equity'],D('103.216')+30-D('1.6'))
        self.assertIsNone(pair()['capital_ratio'])
        self.assertEqual(pair(adjusted=True,local_assets='198.72'),pair())
        with self.assertRaises(ValueError):pair(counterparty='other')
        with self.assertRaises(ValueError):pair('9.52')
    def test_missing_statement(self):
        self.assertEqual(mill(),(25,0,D('-.75'),D('39.15'),D('48.65')))
        self.assertEqual(mill('0')[-1],D('49.25'))
    def test_sources(self):
        self.assertEqual([r[1] for r in trace()],['UNASSESSED','UNASSESSED','BREACH','BREACH','UNASSESSED'])
        self.assertEqual(list(trace())[-1][2],-8)
    def test_boundary_cents(self):
        for n in (3333333,3333334):
            lo,hi,decision=bounds(D(n)/10000,400-D(n)/10000,0,independent=True)
            self.assertEqual(lo*100000000,n*150)
            self.assertEqual(decision,'CROSSING' if n==3333334 else 'BELOW')
    def test_uncertainty(self):
        for y in range(0,401,10):
            for x in range(0,401-y,10):
                p=400-y-x
                _,_,decision=bounds(y,x,p,independent=True)
                outcomes={15000*(y+i)>=5000000 for i in range(p+1)}
                self.assertEqual(decision,'OPEN' if len(outcomes)==2 else ('CROSSING' if True in outcomes else 'BELOW'))
        for args in [(300,40,61),(300,-1,101),('300.00001','39.99999',60)]:
            with self.assertRaises(ValueError):bounds(*args,independent=True)
        with self.assertRaises(ValueError):bounds(300,40,60,independent=False)
    def test_receipt(self):
        with tempfile.TemporaryDirectory() as temp:
            f=Path(temp)/'file.db'
            with closing(connect(f)) as db:
                accept(db,'one','A10',47)
                self.assertEqual(state(db,50)[3],'BACKUP DUE')
                self.assertEqual(accept(db,'two','A11',58),('STORED',58))
            with closing(connect(f)) as db:
                self.assertEqual(accept(db,'two','A11',59),('REPLAY',58))
                self.assertEqual(state(db,57)[3],'BACKUP DUE')
                self.assertEqual(state(db,58)[3],'ACCEPTED')
                self.assertEqual(db.execute('select count(*) from acceptance').fetchone()[0],2)
                with self.assertRaises(ValueError):accept(db,'two','A10',59)
                with self.assertRaises(ValueError):accept(db,'two','A11',59,duty='change')
    def test_unsigned(self):
        with closing(connect(':memory:')) as db:
            with self.assertRaises(PermissionError):accept(db,'x','A11',49,'secretary')
            with self.assertRaises(ValueError):accept(db,'x','A11',44)
            self.assertEqual(db.execute('select count(*) from acceptance').fetchone()[0],0)
    def test_expiry(self):
        self.assertTrue(defer(43))
        self.assertFalse(defer(44))
        self.assertFalse(defer(43,'6.01'))
        self.assertFalse(defer(43,match=False))
        self.assertFalse(defer(43,chair=False))
        self.assertFalse(defer(43,known=48))
        self.assertEqual(route(48,6),'REFER')
        self.assertEqual(route(48,6,action='update'),'E8')
        self.assertEqual(route(74,6,action='update'),'REFER')
        self.assertEqual(route(48,None),'EVIDENCE HOLD')
    def test_restart_gap(self):
        with closing(connect(':memory:')) as db:
            self.assertEqual(replay_gap(db,41,43),[])
            self.assertEqual(replay_gap(db,43,49),[(44,49)])
            self.assertEqual(replay_gap(db,43,59),[(44,49)])
    def test_orders(self):
        self.assertEqual(feasible(38),['ADBC'])
        self.assertEqual(feasible(39),[])
        self.assertEqual(schedule('ABCD',39)[-1][-1],9)
        with self.assertRaises(ValueError):schedule('ABCC')
    def test_idle(self):
        plan={'L':(38,7,50),'E':(39,2,42)}
        self.assertEqual(feasible(38,plan),['EL'])
        self.assertEqual(schedule('LE',38,plan)[-1][-1],5)
