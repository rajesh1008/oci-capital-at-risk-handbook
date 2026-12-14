import unittest
from annex import status,accept,database,pair
class Annex(unittest.TestCase):
    def test_cut(self):
        self.assertEqual([status('160000',k) for k in ('163000','163359','163400','163559','163600','164059','164100','163000')],
                         ['unresolved','unresolved','received','received','pending','pending','approved','unresolved'])
    def test_effective(self):
        self.assertEqual([status(a,'164200') for a in ('085959','090000','165959','170000')],
                         ['unresolved','approved','approved','unresolved'])
    def test_history(self):
        self.assertEqual(status('160000','164200',conflict=True),'disputed')
        self.assertEqual(status('160000','164200',start='160100'),'unresolved')
        self.assertEqual(status('160000','164200',verify='164110'),'pending')
        self.assertRaises(ValueError,status,'160000','166000')
    def test_atomic(self):
        db=database()
        self.addCleanup(db.close)
        a,b=pair
        for bad in [(a,), (a,a), (a,b._replace(unit='USD10k')), (a,b._replace(amount=361)),
                    (a,b._replace(inputs='old')), (a,b._replace(attempt='E2')),
                    (a,b._replace(observation='2026-09-09T16:00Z'))]:
            self.assertRaises(ValueError,accept,db,bad)
        self.assertEqual(db.execute('select count(*) from accepted').fetchone()[0],0)
    def test_ack(self):
        db=database()
        self.addCleanup(db.close)
        self.assertRaises(TimeoutError,accept,db,pair,True)
        before=db.execute('select * from accepted').fetchall()
        self.assertEqual(len(before),1)
        self.assertEqual(accept(db,pair[::-1]),before[0][0])
        self.assertRaises(ValueError,accept,db,(pair[0],pair[1]._replace(ref='changed')))
        self.assertEqual(db.execute('select * from accepted').fetchall(),before)
