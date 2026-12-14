import unittest as u
from experiments import ledger,probe,joint,oracle
from desk import seed,calculate_variant as calc,record,test_limit as compare,Hold,D

class Lab(u.TestCase):
    def setUp(self):
        self.db=seed()
        self.addCleanup(self.db.close)
    def change(self,sql):
        self.db.execute(sql)
        return calc(self.db)
    def test_hand_oracle(self):
        a=calc(self.db)
        # Four million blocks times a loss of 200 cents less 50 cents in tax.
        self.assertEqual((a['signed_move'],a['eligible_loss'],a['headroom'],a['utilisation'],a['capital']),(-8,6,-1,120,'WITHHELD'))
    def test_clock(self):
        rows,_=ledger()
        self.assertEqual([r[-1] for r in rows],list(map(D,['404.45','402.50','394.50','404.95','405','404'])))
        self.assertEqual(rows[1][3]-rows[0][3],D('-1.95'))
    def test_tax_reuse(self):
        self.assertEqual([old[1]-new[1] for old,new in zip(ledger('.20')[1],ledger()[1])],[D('.1'),D('.4')])
    def test_references(self):
        self.assertEqual(probe(prior='99.75'),{'prior':135,'close':120,'cost':150})
        self.assertEqual(probe(cost='100.25')['cost'],165)
    def test_missing(self):
        for t in ('holding','mapping','policy','tax','price'):
            db=seed()
            if t=='holding':db.execute("UPDATE holding SET known_at='2026-09-11T12:00Z'")
            else:db.execute('DELETE FROM '+t)
            self.assertEqual(calc(db)['status'],'UNASSESSED',t)
            db.close()
    def test_late(self):
        a=self.change("UPDATE price SET known_at='2026-09-10T16:31Z' WHERE source='Q1'")
        self.assertEqual(a['reason'],'missing or stale quote')
        self.assertEqual(calc(self.db,cut='2026-09-10T16:31Z')['status'],'BREACH')
    def test_stale_after_green(self):
        self.assertEqual(self.change("UPDATE price SET quote='98' WHERE source='S2a'")['status'],'WITHIN')
        self.assertEqual(self.change("DELETE FROM price WHERE source='Q1'")['status'],'UNASSESSED')
    def test_basis(self):
        self.assertEqual(self.change("UPDATE price SET units='dirty USD/100'")['reason'],'price basis')
    def test_approval(self):
        self.assertEqual(self.change("UPDATE policy SET approved=0")['status'],'UNASSESSED')
    def test_expiry(self):
        self.assertEqual(self.change("UPDATE policy SET valid_to='2026-09-10'")['status'],'UNASSESSED')
    def test_ambiguity(self):
        self.assertEqual(self.change("INSERT INTO policy SELECT 'L4',variant_id,'4',1,1,valid_from,valid_to,known_at FROM policy")['reason'],'ambiguous join')
    def test_gain(self):
        self.assertEqual(self.change("UPDATE price SET quote='101.5' WHERE source='S2a'")['eligible_loss'],0)
    def test_boundaries(self):
        for i,expected in [(1,[False,True,True]),(0,[False,False,True])]:
            self.assertEqual([compare(D(x),'5',i)['status']=='BREACH' for x in ('4.99','5','5.01')],expected)
        self.assertIsNone(compare(D(6),'0',1)['utilisation'])
    def test_controlled_replay(self):
        for event in ['A','B','B']:
            record(self.db,calc(self.db),event)
        self.assertEqual([self.db.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in ('incident','receipt')],[1,2])
        revised=self.change("UPDATE price SET quote='97.4' WHERE source='S2a'")
        with self.assertRaises(Hold):record(self.db,revised,'C')
    def test_authority(self):
        with self.assertRaises(PermissionError):record(self.db,calc(self.db),'A','guest')
    def test_grid(self):
        for n in range(1001):
            x=D(n)/100
            a=compare(x,5,1)
            self.assertEqual(a['headroom']+x,5)
            self.assertEqual(a['status']=='BREACH',n>=500)
            self.assertEqual(a['utilisation'],x*20)
    def test_advanced(self):
        for rows in [[(-8,3),(1,-7)],[(-3,6),(-5,-2)],[(1,2),(2,2)]]:
            for rate in ('0.25','0'):
                self.assertEqual(joint(rows,rate),oracle(rows,rate))
        self.assertIsNone(joint(rows,None))
    def test_same_loss_different_authority(self):
        self.db.execute("UPDATE tax SET benefit='0'")
        a=self.change("UPDATE price SET quote='98.25' WHERE source='S2a'")
        for event in ['market','ops']:record(self.db,a,event)
        b=self.change("INSERT INTO variant SELECT 'V2',snapshot,jurisdiction,scenario_id,shock_horizon,offset_mode,denominator,valid_from,valid_to,known_at FROM variant")
        self.db.execute("INSERT INTO tax SELECT 'T2','V2','0',valid_from,valid_to,known_at FROM tax")
        b=calc(self.db,'V2')
        self.assertEqual((a['eligible_loss'],b['eligible_loss'],a['status'],b['status']),(5,5,'BREACH','UNASSESSED'))
        self.assertEqual(self.db.execute('SELECT count(*) FROM incident').fetchone()[0],1)
