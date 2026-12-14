import unittest
from fractions import Fraction as F
from inlet import rules,measure,copper,cairn,noon,choose,staff,DATA
from check_inlet import rebuild

class Inlet(unittest.TestCase):
    def test_split_check(self):
        for state,values in rebuild():
            x=measure(state)
            self.assertEqual(tuple(x[k] for k in ('economic','net','after','closing','fall')),values)
            self.assertEqual(x['errors'],[])
    def test_winners(self):
        for key,state in zip(('gross','economic','net','after','capital','fall'),
                             ('Gale','Frost','Frost','Frost','Gale','Frost')):
            self.assertEqual(max(DATA,key=lambda i:measure(i)[key]),state)
    def test_clock(self):
        for t,c,expected in [(900,915,50000),(900,980,50000),(959,990,50000),(960,915,None),(960,960,60000)]:
            self.assertEqual(rules(t,c)[0]['scope'],expected)
        self.assertEqual(rules(edit="UPDATE rule SET start=900,arrived=915 WHERE ref='P2';")[1][0][:2],('scope','conflict'))
    def test_pull(self):
        for k,n in [('scope',1),('H1',2),('T1',3),('K1',4)]:
            x=measure('Gale',rules(edit=f"DELETE FROM rule WHERE kind='{k}';"))
            self.assertEqual(x['economic'],3600)
            self.assertEqual([x[u] is not None for u in ['gross','eligible','net','after','capital','fall']],[i<n for i in range(6)])
        for field in ('removal','denom'):
            x=measure('Gale',**{field:None})
            self.assertEqual(x['after'],1800)
            self.assertEqual(x['capital'] is None,field=='removal')
            self.assertIsNone(x['fall'])
    def test_zero(self):
        x=measure('Gale',rules(edit="UPDATE rule SET payload=0 WHERE kind='T1';"))
        self.assertEqual((x['after'],x['calls']['after']),(2200,True))
        x=measure('Gale',net_level=None)
        self.assertIsNone(x['calls']['net'])
        self.assertEqual(x['after'],1800)
    def test_whole(self):
        for s in [None,501]:
            x=measure('Gale',S=s)
            self.assertEqual(x['economic'],3600)
            self.assertIsNone(x['net'])
        self.assertIn(('H7','unreconciled'),measure('Gale',whole=None)['errors'])
    def test_levels(self):
        self.assertEqual(measure('Gale',price=9999)['eligible'],5)
        self.assertEqual(measure('Gale',R=950,S=550)['net'],2250)
        self.assertTrue(measure('Gale',R=950,S=550)['calls']['net'])
        self.assertTrue(measure('Gale',R=900,S=600)['calls']['after'])
        self.assertEqual(measure('Gale',R=900,S=600)['capital'],2700)
        self.assertEqual(measure('Gale',removal=1100)['capital'],2300)
        self.assertEqual(measure('Gale',S=700,whole=1700)['net'],2200)
        self.assertEqual(measure('Gale',R=4000,whole=4500)['after'],-800)
    def test_ratio(self):
        for d,flag in [(999000,False),(1000000,True),(0,None),(-100,None)]:
            self.assertEqual(measure('Gale',denom=d)['calls']['fall'],flag)
    def test_copper(self):
        self.assertEqual(copper(),{(True,False):50,(True,True):51,(False,True):100})
        self.assertEqual(copper(1200,650)[False,False],0)
        self.assertEqual(copper(1200,660)[False,False],9)
        self.assertEqual(copper(1100)[False,False],49)
    def test_exam(self):
        for rate,share,gain,whole,level,after,approx in [
            (F(1,5),F(3,5),1,F(7,5),F(16,5),3,F(147,44)),
            (F(0),F(3,5),F(-9,10),F(-6,5),F(16,5),F(-51,10),F(-501,110)),
            (F(1,4),F(1,2),1,F(7,5),F(15,4),F(15,4),F(48,11))]:
            args=rate,share,gain,whole,level
            x=cairn(*args)
            self.assertEqual(x['price']*(1+rate),110)
            self.assertEqual(x['net']+x['other'],x['whole'])
            self.assertEqual(x['after'],after)
            self.assertEqual(cairn(*args,tangent=True)['after'],approx)
            self.assertIsNone(cairn(*args,known=False)['call'])
            self.assertTrue(cairn(*args[:4],after)['call'])
            self.assertGreater(cairn(*args,tangent=True)['loss'],x['loss'])
    def test_blind_gain(self):
        for g in [F(1,2),F(1),F(13,10)]:
            self.assertEqual(cairn(F(1,4),F(1,2),g,F(7,5),F(15,4))['call'],g<=1)

class Dunlin(unittest.TestCase):
    def test_duties(self):
        a=('41','Shoal','S4',850,'>=','manager')
        b=('42',*a[1:])
        c=('43','Shoal','S5',900,'>=','manager')
        d=('44','Shoal','S8',875,'>=','manager')
        self.assertEqual(choose([a,b]),{'Shoal':'S4'})
        self.assertEqual(choose([a,(*b[:4],'>','manager')])['Shoal'],'collision')
        self.assertEqual(choose([a,c])['Shoal'],'conflict')
        auth=[('Shoal','S5','S4'),('Shoal','S8','S4')]
        self.assertEqual(choose([b,c,a],auth)['Shoal'],'S5')
        self.assertEqual(choose([a,c,d],auth)['Shoal'],'conflict')
        self.assertEqual(choose([a,c,('44','Chair',*d[2:])],auth),{'Shoal':'S5','Chair':'S8'})
    def test_two_clocks(self):
        for t in [-1,0,1]:
            a,b=noon(t,120),noon(t,300)
            self.assertEqual((a['north'],b['north']),(930,930))
            self.assertEqual(a['explain'],1 if t<0 else None)
            self.assertEqual(b['shoal']-b['level'],30 if t<0 else 90)
        self.assertEqual(noon(0,240)['explain'],1)
        self.assertIsNone(noon(0,239)['explain'])
    def test_ambiguous(self):
        for col,ref,n in [("first","S6",0),("last","S4",2)]:
            x=noon(0,300,f"UPDATE schedule SET {col}=1 WHERE ref='{ref}';")
            self.assertEqual(x['matches'],n)
            self.assertIsNone(x['explain'])
        x=noon(0,300,"UPDATE member SET first=1 WHERE ref='T2';")
        self.assertEqual(x['uncertain'],'Tern')
        self.assertEqual(noon(0,300,"UPDATE member SET book='Pier' WHERE ref='T2';")['explain'],0)
    def test_populations(self):
        x=noon(-1,120,"UPDATE lot SET loss=440 WHERE id IN ('Gull','Skua');")
        self.assertEqual(x['shoal'],880)
        x=noon(-1,120,"UPDATE lot SET loss=410 WHERE id='Tern'; UPDATE lot SET loss=160 WHERE id='Skua';")
        self.assertEqual((x['refer'],x['explain']),(1,0))
    def test_quotes(self):
        self.assertEqual(staff(90000,F('1.25'),F('1.30')),(112500,117000,True))
        self.assertEqual(staff(90000,F('1.25'),None),(112500,None,None))
        for rate,value,flag in [(F('1.2777'),114993,False),(F('1.2778'),115002,True),(F(23,18),115000,True)]:
            self.assertEqual(staff(90000,None,rate),(None,value,flag))
            self.assertEqual(90000/(1/rate),value)
        self.assertRaises(ValueError,staff,90000,F(1),F(0))
