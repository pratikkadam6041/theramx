"""Review of the audit claims. Offline synthetic fault assumptions only."""
from itertools import combinations, combinations_with_replacement
from certificate import ROOT, TAGS, TOL, FLOW, save, match
import numpy as np

def recheck():
    data=np.loadtxt(ROOT/'cycles.csv',delimiter=',',skiprows=1)
    flow=np.loadtxt(ROOT/'flow.csv',skiprows=1)
    stable=data[:,5]==0
    x=data[:,6:];y=(data[:,1]!=100).astype(int)
    rng=np.random.default_rng(6007)
    panels=[];stats=[]
    for g in [90,100,115,130]:
        tr=stable&(data[:,4]!=g)
        T,F,Y=x[tr],flow[tr],y[tr]
        diff=T[Y==0,None,:]-T[None,Y==1,:]
        flowdiff=np.abs(F[Y==0,None]-F[None,Y==1])
        def overlaps(shared):
            ids=[i for i in shared if i<4]
            ok=flowdiff<=2*FLOW if 4 in shared else np.ones_like(flowdiff,dtype=bool)
            if len(ids)>=2:ok&=np.ptp(diff[:,:,ids],axis=2)<=4*TOL
            return bool(np.any(ok))
        # Count one failed data source, where the source can own several records.
        idx=set(range(5))
        singles=[{i} for i in idx]
        def audit(groups,q,known=False):
            # Removing additional evidence cannot restore separation. It suffices
            # to test the maximum allowed number of removals in each explanation.
            out=[set().union(*a) for a in combinations(groups,q)]
            choices = zip(out,out) if known else combinations_with_replacement(out,2)
            return not any(overlaps(sorted(idx-a-b)) for a,b in choices)
        def record(name,groups,q):
            # Retain "separated" for existing consumers (unknown source).
            panels.append(dict(fold=g,group=name,q=q,separated=audit(groups,q),
                               separated_if_source_known=audit(groups,q,known=True)))
        for q in [1,2]:
            record('none',singles,q)
        for i,j in combinations(range(5),2):
            groups=[{i,j}]+[{k} for k in sorted(idx-{i,j})]
            record(TAGS[i]+'+'+TAGS[j],groups,1)
        for i in np.flatnonzero(stable&(data[:,4]==g)):
            noise=rng.uniform(-.06,.06,5)
            v=np.r_[x[i]+rng.uniform(-10,10),flow[i]]+noise
            for j in range(5):
                w=v.copy()
                w[j]+=rng.choice([-1.,1.])*rng.uniform(.6,2.)
                answer,probe,_,orig,_=match(T,F,Y,w[:4],w[4])
                # Same closest-trimmed metric. Retain the identity of the omitted channel.
                r=T-w[:4];fc=np.abs(F-w[4])/FLOW
                scores=np.column_stack([np.maximum(np.ptp(np.delete(r,k,axis=1),axis=1)/(2*TOL),fc)
                            for k in range(4)]+[np.ptp(r,axis=1)/(2*TOL)])
                row,col=np.unravel_index(scores.argmin(),scores.shape)
                assert Y[row]==orig
                ties=np.flatnonzero(np.isclose(scores.min(axis=0),scores.min(),rtol=0,atol=1e-10))
                stats.append(dict(fold=g,cycle=i+1,offset=TAGS[j],strict=probe,
                        nearest=TAGS[col],tie=len(ties)>1,strict_class=answer,closest_class=orig))
    save('audit_groups',panels);save('localization_comparison',stats)
    print('Passed conditions',[(p['fold'],p['group'],p['q']) for p in panels if p['separated']])
    for k in ['strict','nearest']:
        hits=sum(s[k]==s['offset'] for s in stats)
        errs=sum(s[k] in TAGS and s[k]!=s['offset'] for s in stats)
        print(k,hits,errs,len(stats)-hits-errs)
    print('tied channel scores',sum(s['tie'] for s in stats))
    assert len(stats)==7245
if __name__=='__main__':recheck()
