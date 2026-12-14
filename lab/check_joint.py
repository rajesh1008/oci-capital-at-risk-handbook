"""Independent arithmetic routes. No import from the working service until comparison."""
from fractions import Fraction as F

def marks():
    result={t:[] for t in range(600,2400)}
    for ref,start,length in [('G8',900,1200),('G9',1320,480)]:
        for t in range(start,start+length):result[t].append(ref)
    return result

def wealth(pack):
    sheets={'P7':((100,200),[(94,103),(102,92),(96,95)]),
            'P8':((101,202),[(91,102),(101,87),(97,95)])}
    (a,b),prices=sheets[pack]
    def full(x,y):
        return 100000*(x+F(a,100))+80000*(y+F(b,100))
    return full(100,100),[full(x,y) for x,y in prices]

def assert_independent():
    from joint import select,cube,query
    raw=query('grants','''DELETE FROM wanted;
    WITH RECURSIVE grid(t) AS (SELECT 600 UNION ALL SELECT t+1 FROM grid WHERE t<2399)
    INSERT INTO wanted SELECT t FROM grid;''',cut=2400)
    ref=marks()
    assert len(raw)==len(ref)
    for line in raw:
        t=line['t']
        granted=ref[t]
        ids=sorted((line['grants'] or '').split(',')) if line['claims'] else []
        assert ids==granted==select(t)['refs']
        assert line['selected']==select(t)['level']=={0:250,1:275,2:None}[len(granted)]
    print(len(raw),'seconds checked against grant-first enumeration and SQL')
    for pack in ('P7','P8'):
        opening,closing=wealth(pack)
        result=cube(pack)
        assert opening-min(closing)==result['maximum']
        assert [opening-v for v in closing]==list(result['totals'].values())
        print(pack,'EUR opening',opening,'closing',*closing,'greatest loss',opening-min(closing))
if __name__=='__main__':assert_independent()
