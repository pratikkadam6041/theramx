from certificate import *
from collections import Counter
def read(name):
    with (ROOT/(name+'.csv')).open() as f: return list(csv.DictReader(f))
def check():
    rows=read('reference_margins')
    assert len(rows)==64 and {p['panel'] for p in rows if p['separated']=='True'}=={'12345'}
    assert sum(r['separated']=='True' for r in rows)==4
    for r in read('five_channel_summary'):
        assert sum(int(r[k]) for k in ('correct','wrong','unresolved'))==int(r['n'])
    modes={'covered':'scope match','outside_scope':'scope conflict','incomplete':'insufficient','same_origin':'insufficient','no_event':'unexplained'}
    audits=read('authorization_checks')
    assert all(r['action']==modes[r['fixture']] for r in audits) and len(audits)==4800
    # Independent interval-intersection feasibility test on random small libraries.
    rng=np.random.default_rng(424)
    for _ in range(200):
        T=rng.normal(0,.18,(9,4));F=rng.normal(0,.12,9);Y=np.arange(9)%2
        z=rng.normal(0,.14,4);q=rng.normal(0,.08)
        support=set()
        for i,(t,f) in enumerate(zip(T,F)):
            for omit in range(5):
                if omit!=4 and abs(f-q)>FLOW:continue
                intervals=[(v-TOL,v+TOL) for j,v in enumerate(z-t) if omit!=j]
                if max(a for a,b in intervals)<=min(b for a,b in intervals): support.add(Y[i])
        pred=match(T,F,Y,z,q)[0]
        assert pred==(next(iter(support)) if len(support)==1 else -1)
    print('Panel enumeration, totals, scope fixtures and 200 interval checks passed.')
if __name__=='__main__':check()
