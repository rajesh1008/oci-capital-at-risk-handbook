import unittest
from itertools import permutations
from orders11 import read,resolve,R1,R2
class Orders(unittest.TestCase):
    def test_history(self):
        for rows in permutations(read()):
            self.assertEqual(resolve(rows,R1),(['M1','A1'],[590,410],610,True))
            self.assertEqual(resolve(rows,R2),(['M2','A1'],[680,320],520,False))
            self.assertEqual(resolve(rows,R2,(1000,100,200))[1],[-580,-220])
    def test_cut(self):
        self.assertTrue(resolve(read(),'2026-10-09T08:59Z')[-1])
        self.assertFalse(resolve(read(),'2026-10-09T09:00Z')[-1])
    def test_late_and_conflict(self):
        for edit in ({'approved_utc':'2026-10-09T08:30Z'},{'replaces':'A1'},{'replaces':''},{'brick_pct':'60'}):
            rows=read()
            rows[-1].update(edit)
            self.assertTrue(resolve(rows,R1)[-1])
            with self.assertRaises(ValueError):resolve(rows,R2)
    def test_missing(self):
        with self.assertRaises(ValueError):resolve(read()[1:],R2)
        with self.assertRaises(ValueError):resolve(read()[:1],R1)
