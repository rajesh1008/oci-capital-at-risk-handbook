"""Reproducible challenge and fault evidence. No live data."""
from itertools import permutations
from dataclasses import replace
from random import Random
from pathlib import Path
import csv,sys
from joint import cube,select,G8,episodes,SLIPS,linton

def trial(seed):
    rng=Random(seed)
    prices=[[rng.randrange(9150,10451) for _ in range(3)] for _ in range(2)]
    opening=18260000
    totals=[opening-(1000*(p+100)+800*(q+200)) for p,q in zip(*prices)]
    if max(totals)<=1:
        prices[0][0]=9150
        totals[0]=opening-(1000*9250+800*(prices[1][0]+200))
    level=max(totals)+rng.choice([-1,0,1])
    winners=[k for k,v in zip(('C1','R1','S1'),totals) if v==max(totals)]
    return prices,level,totals,winners

def challenge(seed):
    px,level,totals,winners=trial(seed)
    sql=''
    for book,row in zip(('Orchard','Mill'),px):
        for state,value in zip(('C1','R1','S1'),row):
            for table in ('approved','delivery'):
                sql+=f"UPDATE {table} SET price={value} WHERE pack='P7' AND asset='{book}' AND sid='{state}';"
    x=cube('P7',sql,limit=level)
    assert list(x['totals'].values())==totals and x['winners']==winners and x['review']==(max(totals)>=level)
    return px,level,totals,winners

def make(seed,folder):
    px,level,totals,winners=challenge(seed)
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=False)
    with (folder/'candidate.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['book','C1_cents','R1_cents','S1_cents','inclusive_EUR'])
        for k,row in zip(('Orchard','Mill'),px):w.writerow([k,*row,level])
    (folder/'assessor').mkdir()
    (folder/'assessor'/'key.txt').write_text(f'Seed {seed}. EUR losses {totals}. Winners {winners}. Review {max(totals)>=level}.\n')

def evidence():
    counts={-1:0,0:0,1:0}
    for seed in range(1300,1400):
        px,level,totals,winners=challenge(seed)
        counts[level-max(totals)]+=1
    print('100 generated packs checked, level minus maximum in EUR',counts)
    for title,sql in [
        ('baseline',''),('repeat',"INSERT INTO delivery SELECT 13,pack,asset,sid,source,price,accepted FROM delivery WHERE receipt=11;"),
        ('competition',"INSERT INTO delivery VALUES(13,'P8','Mill','R1','second',8700,11);"),
        ('swapped',"UPDATE delivery SET price=CASE receipt WHEN 10 THEN 8700 ELSE 10200 END WHERE receipt IN (10,11);"),
        ('office absent',"DELETE FROM delivery WHERE asset='Orchard';"),
        ('wrong horizon',"UPDATE delivery SET pack='projection' WHERE receipt=10;"),
        ('one cent',"INSERT INTO delivery VALUES(13,'P8','Mill','R1','k',8701,11);")]:
        x=cube('P8',sql)
        print(title,x['totals'],x['maximum'],x['review'],x['gaps'])
    for t in (20,40,55):
        edit="""UPDATE delivery SET accepted=55 WHERE receipt=10;
        INSERT INTO delivery VALUES(13,'P8','Orchard','R1','extra',10100,10);"""
        if t>=40:edit+='DELETE FROM delivery WHERE receipt=13;' # separate replay snapshots only
        x=cube('P8',edit,t)
        print('snapshot',t,x['largest_complete'],x['review'],x['gaps'])
    x=cube('P7')
    for i,v in x['totals'].items():
        gross=sum(abs(c['loss']) for c in x['cells'] if c['sid']==i)
        print(i,'signed',v,'magnitudes',gross,'error',gross-v)
    p=[600,-200,400]
    for mill in permutations([-240,640,400]):
        bad=[a+b for a,b in zip(p,mill)]
        print('by position, Mill order',mill,'totals',bad,'sum',sum(bad),'review',max(bad)>=850)
    print('late and incomplete',select(900,960,(replace(G8,arrived=1140),),complete=False))
    print('known invalid grant',select(900,grants=(replace(G8,level=281),)))
    print('before and after wrong transfer',linton(),linton((420,390,400,590,0)))
    print('contradicted receipt',episodes(SLIPS+[('D5',1,2,301,'Flood',False)]))
if __name__=='__main__':
    if len(sys.argv)==3:make(int(sys.argv[1]),sys.argv[2])
    else:evidence()
