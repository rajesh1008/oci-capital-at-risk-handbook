from joint import *
from check_joint import marks,wealth
from dataclasses import replace
from itertools import permutations,product
import unittest

class Rules(unittest.TestCase):
    def test_SQL(self):
        self.assertEqual([r['selected'] for r in query('grants',cut=2400)],[250,275,None,275,250])
        self.assertEqual([r['selected'] for r in query('grants','UPDATE permitted SET level=275;',cut=2400)][2],None)
    def test_all_seconds(self):
        for t,ids in marks().items():self.assertEqual(select(t)['refs'],ids)
    def test_changed_period(self):
        later=replace(G9,start=1920,end=2400)
        self.assertEqual(Counter(select(i,grants=(G8,later))['reason'] for i in range(600,2400)),
                         dict(B2=300,G8=1020,overlap=180,G9=300))
    def test_time(self):
        late=replace(G8,arrived=1140)
        self.assertTrue(select(900,960,(late,))['check'])
        self.assertFalse(select(900,1140,(late,))['check'])
        self.assertIsNone(select(900,960,(late,),complete=False)['check'])
    def test_power(self):
        for change in [dict(level=281),dict(chair=False),dict(duty='S6'),dict(signed=901),dict(end=2701)]:
            self.assertEqual(select(900,grants=[replace(G8,**change)])['rejected'],['G8'])
        self.assertEqual(select(900,grants=[replace(G8,level=280,end=2700)])['level'],280)
        self.assertIsNone(select(1500,grants=(G8,replace(G9,chair=None)),loss=290)['check'])
        self.assertEqual(select(1500,grants=(G8,replace(G9,chair=False)))['level'],275)
    def test_path(self):
        for node,parents,reason in [('Sound',['North','South'],'multiple parents'),('South',[],'missing parent'),
              ('South',['Sound'],'cycle'),('Sound',['North'],'owner or path')]:
            self.assertEqual(select(900,links=TREE|{node:parents})['reason'],reason)
        self.assertEqual(select(900,links=TREE|{'Sound':['North']},owner='North')['level'],300)
        self.assertTrue(select(900,owner='North',branch='Inner',loss=310)['check'])
    def test_linton(self):
        self.assertEqual(linton(),([True,False,True,False,True],[True,True],1800,True))
        self.assertEqual(linton((380,390,400,590,0)),([False,False,True,True,False],[False,False],1760,False))
        self.assertRaises(ValueError,linton,(420,390,400,180,None))

class Portfolio(unittest.TestCase):
    def test_balance(self):
        for p,n in [('P7',800000),('P8',940000)]:
            base,ends=wealth(p)
            self.assertEqual(base-min(ends),n)
            self.assertEqual(list(cube(p)['totals'].values()),[base-x for x in ends])
    def test_daily(self):
        a,b=cube('P7'),cube('P8')
        self.assertEqual((a['winners'],b['winners']),(['S1'],['R1']))
        self.assertEqual([b['totals'][i]-v for i,v in a['totals'].items()],[380000,500000,-100000])
        self.assertEqual(b['maximum']-a['maximum'],140000)
    def test_hundredths(self):
        self.assertTrue(cube('P7',limit=800000)['review'])
        self.assertFalse(cube('P7',limit=800001)['review'])
        self.assertEqual(clay(9687,9688)[0],(849600,850400))
        self.assertEqual(clay(10100,10400)[1],(800000,800000))
        self.assertEqual(clay(9700,10400)[1],(800000,840000))
        self.assertEqual(clay(9500,9600)[0],(920000,1000000))
        self.assertRaises(ValueError,clay,9688,9687)
    def test_bound(self):
        for losses in product((-2,0,1),repeat=6):
            x,y=losses[:3],losses[3:]
            top=max(x)+max(y)
            worst=max(a+b for a,b in zip(x,y))
            self.assertLessEqual(worst,top)
            self.assertEqual(top==worst,any(a==max(x) and b==max(y) for a,b in zip(x,y)))
    def test_permute(self):
        for ids in permutations((4,5,6)):
            edit='UPDATE delivery SET receipt=receipt+20 WHERE receipt BETWEEN 4 AND 6;'
            for k,r in enumerate(ids,4):edit+=f'UPDATE delivery SET receipt={r} WHERE receipt={k+20};'
            self.assertEqual(cube('P7',edit)['totals'],dict(C1=360000,R1=440000,S1=800000))
    def test_swap(self):
        x=cube('P7','UPDATE delivery SET price=CASE receipt WHEN 4 THEN 9200 ELSE 10300 END WHERE receipt IN (4,5);')
        self.assertEqual([v[2] for v in x['gaps']],['disagrees','disagrees'])
        self.assertIsNone(x['review'])
    def test_coverage(self):
        for p,i,flag in [('P7',4,None),('P8',10,True),('P8',11,None)]:
            r=cube(p,f'DELETE FROM delivery WHERE receipt={i};')
            self.assertEqual(r['review'],flag)
            self.assertIsNone(r['maximum'])
        self.assertEqual(cube('P8',"DELETE FROM delivery WHERE asset='Orchard';")['totals'],{})
        self.assertEqual(len(cube('P7',"UPDATE delivery SET pack='projected' WHERE receipt=4;")['gaps']),1)
    def test_duplicate(self):
        for identity,price,flag in [('k',8700,True),('m',8700,None),('k',8701,None)]:
            r=cube('P8',f"INSERT INTO delivery VALUES (13,'P8','Mill','R1','{identity}',{price},11);")
            self.assertEqual(r['review'],flag)
    def test_cuts(self):
        edit="""UPDATE delivery SET accepted=55 WHERE receipt=10;
        INSERT INTO delivery VALUES (13,'P8','Orchard','R1','different',10100,10);"""
        fixed=edit+'DELETE FROM delivery WHERE receipt=13;'
        self.assertEqual(cube('P8',edit,20)['largest_complete'],700000)
        self.assertTrue(cube('P8',fixed,40)['review'])
        self.assertIsNone(cube('P8',fixed,40)['maximum'])
        self.assertEqual(cube('P8',fixed,55)['maximum'],940000)
    def test_sign(self):
        self.assertEqual([signed(240,'gain'),signed(0,'flat'),signed(640,'loss')],[-240,0,640])
        for a,d in [(0,'gain'),(1,'flat'),(240,None),(-240,'loss')]:
            self.assertRaises(ValueError,signed,a,d)
        self.assertEqual(oriented(240,'change'),oriented(-240,'loss'))
        self.assertEqual([sum(abs(r['loss']) for r in cube('P7')['cells'] if r['sid']==s)
                           for s in ('C1','R1','S1')],[840000,840000,800000])
    def test_currency(self):
        self.assertEqual(away(),[80,82,39])
        self.assertEqual(away(50)[0],85)
        self.assertEqual(away(accrued=0),[78,83,39])
        self.assertEqual(away(F(40,3))[0],away(F(40,3))[1])
    def test_referral(self):
        self.assertEqual([breakwater(t)[2] for t in (5,7,11)],[False,True,True])
        self.assertFalse(breakwater(7,1291)[2])
        self.assertFalse(breakwater(7,require_all=True)[2])
        self.assertEqual(max(breakwater(11)[0].values()),340)
    def test_slips(self):
        r=episodes()
        self.assertEqual((len(r['receipts']),len(r['versions']),r['work']),(4,3,[('open',(1,2)),('amend',(1,3))]))
        late=episodes(SLIPS[:2]+SLIPS[2:][::-1])
        self.assertEqual(late['latest'],r['latest'])
        self.assertEqual(late['work'],r['work'])
        self.assertEqual(episodes(SLIPS+[('D5',1,2,301,'Flood',False)])['faults'],['D5'])
        self.assertRaises(ValueError,episodes,SLIPS+[('D6',3,1,299,'Slack',True)])

class Handover(unittest.TestCase):
    def test_generated(self):
        from joint_trials import challenge
        for seed in range(1300,1400):
            _,level,losses,_=challenge(seed)
            self.assertGreater(level,0)
            self.assertLessEqual(abs(level-max(losses)),1)
    def test_unchanged_amount(self):
        x=episodes(SLIPS+[('D5',1,4,340,'Flood',True)])
        self.assertEqual(len(x['work']),3)
        self.assertEqual(x['latest'],(300,'Flood',True))
    def test_worksheet(self):
        import csv
        with (BASE.parent/'assessor/joint.csv').open() as f:
            for r in csv.DictReader(f):
                edit={'none':'','Mill C1':"DELETE FROM delivery WHERE asset='Mill' AND sid='C1';",
                      'Mill R1':"DELETE FROM delivery WHERE asset='Mill' AND sid='R1';",
                      'Orchard all':"DELETE FROM delivery WHERE asset='Orchard';"}[r['missing']]
                x=cube(r['pack'],edit)
                for key,col in [('C1','Clay_EUR'),('R1','Reed_EUR'),('S1','Span_EUR')]:
                    self.assertEqual(str(x['totals'].get(key,'')),r[col])
                self.assertEqual({True:'yes',False:'no',None:'unknown'}[x['review']],r['review'])
                self.assertEqual('yes' if x['gaps'] else 'no',r['coverage_issue'])
                self.assertEqual(str(x['maximum']) if x['maximum'] is not None else '',r['certified_max'])
    def test_power_conflict_equal_amount(self):
        self.assertEqual(select(1500,grants=(G8,replace(G9,level=275)))['reason'],'overlap')
