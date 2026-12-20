"""Cross-check exact costs by brute force for every four-recorder start and three policies."""
from plan import *
def test():
    accepted,rows=plans()
    assert len(accepted)==7 and len(rows)==30
    prior=list(csv.DictReader((P/'audit_groups.csv').read_text().splitlines()))
    for a,b in combinations(range(5),2):
        start=canonical(tuple(a if i==b else i for i in range(5)))
        pair=TAGS[a]+'+'+TAGS[b]
        votes=[r['separated']=='True' for r in prior if r['group']==pair]
        assert len(votes)==4 and all(v==(start in accepted) for v in votes)
        for r in (r for r in rows if r['pair']==pair):
            prices=[2,4,3,1,5] if r['policy']=='unequal effort' else [1]*5
            best=10**6
            for z in product(range(5),repeat=5):
                if r['policy']=='spare slot' and 4 in z:continue
                if any(z.count(i)>2 for i in z): continue
                if r['policy']=='no spare slot' and any(u!=v and v!=4 for u,v in zip(start,z)): continue
                if canonical(z) not in accepted:continue
                cost=sum(w for w,u,v in zip(prices,start,z) if u!=v)+4*(4 in z)
                best=min(best,cost)
            assert best==r['effort'],(r,best)
    assert solve((0,1,2,0,3),set()) is None
    assert solve((0,1,2,0,3),accepted,locked=tuple(range(5))) is None
    print('All 30 minimum costs verified. Prior audit and infeasible cases checked.')
if __name__=='__main__':test()
