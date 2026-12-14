from bridge import *
import unittest
class Bridges(unittest.TestCase):
    def test_two_contracts(self):
        self.assertEqual(claim(False)['status'],'SETTLED')
        self.assertEqual(claim(True)['outstanding'],D('2.25'))
        with self.assertRaises(ValueError):claim(None)
    def test_netting(self):
        a,b=claim(True,0,'2.25'),claim(True,'2.25')
        for k in ('alder','birch','outstanding'):self.assertEqual(a[k],b[k])
        self.assertEqual(a['birch'],D('-96.7625'))
    def test_cash_conservation_is_insufficient(self):
        r=claim(True,'2.25','2.25')
        self.assertEqual(r['birch']+r['alder']+r['issuer'],0)
        self.assertEqual(r['status'],'RECOVER')
    def test_sale(self):
        self.assertEqual(disposal()['total'],0)
        self.assertEqual(disposal(100,'98.8',99,'.04')['total'],D('-.19'))
        self.assertEqual(disposal(100,'98.8','98.8','.04')['total'],D('-.64'))
        with self.assertRaises(ValueError):disposal(401)
    def test_asset_oracle(self):
        # Reconstruct changes against 396 using integer cents per 100 face.
        for units in range(401):
            for px,remain in [(9900,9900),(9880,9900),(9880,9880)]:
                cents=units*(px-9900)+(400-units)*(remain-9900)
                self.assertEqual(disposal(units,D(px)/100,D(remain)/100)['total'],D(cents)*3/40000)
    def test_wrong_perimeter_same_decision(self):
        self.assertEqual(stress('98.75',95),D('4.8'))
        self.assertEqual(stress('98.75',95,200),6)
        self.assertEqual(stress('98.75',95,200,'.25'),D('5.625'))
    def test_sheet(self):
        for day,q,e in [(11,'98.125','103.192'),(11,'98.25','103.352'),(14,'98.50','103.72')]:
            b=close(day,q)
            self.assertEqual(b['equity'],D(e))
            self.assertEqual(b['capital']+b['retained']+b['reserve'],D(e))
    def test_dividend(self):
        self.assertEqual(close(11,'98.125',paid='.4')['equity'],D('103.192'))
        self.assertEqual(close(11,'98.125',0,5)['equity'],D('98.192'))
    def test_offsetting(self):
        for i in range(-50,51):
            s=D(i)/100
            self.assertEqual(movements(s),dict(total_error=0,income_error=-s,reserve_error=s))
        self.assertEqual(movements(0,200)['reserve_error'],D('.60'))
    def test_filing(self):
        self.assertEqual(filing(),dict(oci=3157,equity_error=0,reserve_error=0,outside_error=0,retained_error=0))
        self.assertEqual(filing(True)['equity_error'],-61)
        self.assertEqual(filing(False,False)['retained_error'],9)
    def test_cut(self):
        with self.assertRaises(ValueError):as_known('2026-09-11T16:51Z')
        self.assertEqual(as_known('2026-09-14T09:09Z')[0],'S1')
        self.assertEqual(as_known('2026-09-14T09:10Z')[0],'S2R')
    def test_conflict(self):
        with sqlite3.connect(':memory:') as db:
            db.executescript(Path(__file__).with_name('friday.sql').read_text())
            db.execute("INSERT INTO decision VALUES('fork','F1','2026-09-14T09:11Z','S1')")
            with self.assertRaises(ValueError):as_known('2026-09-14T09:11Z',db)
        db.close()
    def test_floor(self):
        for q,loss in [('98.125','4'),('98.25','4.16'),('98.50','4.48')]:
            self.assertEqual(stress(q,95),D(loss))
            self.assertEqual(stress(q,D(q)-3),D('3.84'))
    def test_tax_paths(self):
        a=benefit_bridge('2.4','2.8','.2','.15','5.2')
        self.assertEqual(a['rate_first'],(D('-.12'),D('-.34')))
        self.assertEqual(a['price_first'],(D('-.32'),D('-.14')))
        self.assertEqual(a['net'],D('4.42'))
        self.assertEqual(a['oci']+D('103.736'),D('103.276'))
    def test_shared_cap(self):
        a=benefit_bridge('2.4','2.8','.2','.15','5.2','.6')
        self.assertEqual(a['extra'],D('.18'))
        self.assertEqual(a['net'],D('5.02'))
        for i in range(121):
            cap=D(i)/100
            b=benefit_bridge('2.4','2.8','.2','.15','5.2',cap)
            self.assertEqual(b['extra'],min(D('.78'),max(0,cap-D('.42'))))
            self.assertEqual(sum(b['rate_first']),sum(b['price_first']))
