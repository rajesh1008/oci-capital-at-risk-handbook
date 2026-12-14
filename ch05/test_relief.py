import unittest
from relief import *
class Relief(unittest.TestCase):
    def test_documents(self):
        rows=data()
        for cut in range(20):self.assertIsNone(admitted(rows,'2026-09-16',cut))
        self.assertEqual(admitted(rows+[('22','Q18','2026-09-16','99.50','yes')],'2026-09-16',22),(20,'Q18',D('99.5')))
        with self.assertRaises(ValueError):admitted(rows+[('22','Q19','2026-09-16','99.60','yes')],'2026-09-16',22)
        self.assertIsNone(admitted([('8','Q18','2026-09-16','99.50','no')],'2026-09-16',8))
    def test_custody(self):
        for c in (0,35,40):
            self.assertEqual(regional(160,c,160+c,'98.25'),D('5.02'))
        with self.assertRaises(ValueError):regional(160,35,200,'98.25')
    def test_reserve_difference(self):
        for cents in range(9500,10001):
            # independent cents bridge. Face 120, stressed net reserve deficit 5.40
            existing=120*(10000-cents)
            net=existing-min(6000,existing*15//100)
            self.assertEqual(regional(120,40,160,D(cents)/100)*10000,54000-net)
    def test_calls(self):
        self.assertEqual(timetable(8),(15,21,24))
        self.assertEqual(timetable(8,(17,22)),(15,28,31))
        self.assertEqual(timetable(8,(21,23)),(15,21,24))
        self.assertEqual(thursday(20)['chair'],36)
        self.assertIsNone(thursday(None)['chair'])
        for t in range(2,31):
            d=thursday(t)
            self.assertEqual(d['service_missed'],t>10)
            self.assertEqual(d['chair']<=30,t<=14)
            self.assertIsNone(d['current'])
    def test_pair(self):
        self.assertEqual(group()['pair'],D('8.40')-D('1.11'))
        self.assertEqual(group('1.2')['pair'],D('7.194'))
        self.assertTrue(group(threshold='8')['local'])
        self.assertFalse(group(threshold='8')['refer'])
        self.assertIsNone(group(signed_at=51)['refer'])
        self.assertIsNone(group(support=None)['pair'])
        self.assertIsNone(group()['capital_ratio'])
        self.assertEqual([group(x,t)['pair'] for x in ('1.25','1') for t in ('0','.2')],list(map(D,['7.89','7.29','7.29','6.81'])))
    def test_deputy(self):
        f=[(8,'F1',ferry(80,101,'98.5','.2'))]
        r=[(10,'F1','assistant'),(14,'F1','manager')]
        self.assertEqual(duties(f,r),(12,'F1',14,True))
        self.assertFalse(duties(f,r[:1])[-1])
        f.append((11,'F2',ferry(80,'101.25','98.5','.2')))
        self.assertEqual(duties(f,r),(11,'F2',17,False))
        self.assertEqual(duties([(6,'R1',ferry(60,100,97,'.1')),(9,'R2',ferry(60,'100.25',97,'.1'))],[(10,'R1','manager')]),(9,'R2',15,False))
