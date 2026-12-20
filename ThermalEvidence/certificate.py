"""Finite reference-set separation under arbitrary common temperature offset and one bad source.
No controller access. The interval bounds below are illustrative stress parameters.
"""
from itertools import combinations
import csv
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parent
TOL=.10
FLOW=.10
TAGS=['TS1','TS2','TS3','TS4','FS2']

def margin_library(t,f,y):
    # An ambiguous observation can drop a different channel for each cause.
    # At least m-2 channels must agree for a panel of m. For two temperature
    # templates, their differences must fit a common offset within +/-2*tol.
    # Thus the span must be <=4*tol. For flow, absolute gap must be <=2*FLOW.
    d=t[y==0,None,:]-t[None,y==1,:]
    flow_gap=abs(f[y==0,None]-f[None,y==1])
    minimum={}
    for n in range(1,4):
        for shared in combinations(range(5),n):
            idx=[k for k in shared if k<4]
            v=np.ptp(d[:,:,idx],axis=2)/4 if len(idx)>1 else np.zeros(flow_gap.shape)
            if 4 in shared:v=np.where(flow_gap>2*FLOW,np.inf,v)
            minimum[shared]=float(v.min())
    for n in (3,4,5):
        for panel in combinations(range(5),n):
            limit,witness=min((minimum[s],s) for s in combinations(panel,n-2))
            yield ''.join(str(i+1) for i in panel),limit,witness,float(flow_gap.min())

def match(T,F,Y,x,flow,tol=TOL):
    """Review all five channels. Compare with forced minimum residual and no trimming."""
    r=(T-x).T.copy()
    def span(a,b,c):
        return np.maximum(np.maximum(a,b),c)-np.minimum(np.minimum(a,b),c)
    width=np.ptp(r,axis=0)
    four=width<=2*tol
    widths=np.stack([span(*[r[k] for k in range(4) if k!=j]) for j in range(4)])
    one_out=(widths<=2*tol).T
    possible=np.unique(Y[one_out.any(axis=1)])
    need=len(possible)>1
    # Compare the same evidence with the closest allowed reference and no rejection.
    # The optimum common shift centers the range. Normalize flow separately.
    flow_cost=np.abs(F-flow)/FLOW
    all_cost=np.maximum(width/(2*tol),flow_cost)
    trim_cost=np.minimum(width/(2*tol),np.maximum(widths.min(axis=0)/(2*tol),flow_cost))
    agrees=np.abs(F-flow)<=FLOW
    survivors=np.column_stack([one_out&agrees[:,None],four])
    good=survivors.any(axis=1)
    labels=np.unique(Y[good])
    answer=int(labels[0]) if len(labels)==1 else -1
    probe='inconclusive'
    if answer>=0:
        ids=np.flatnonzero(survivors.any(axis=0))
        if (four&agrees).any(): probe='none required'
        elif len(ids)==1:probe=TAGS[ids[0]]
        else:probe='multiple possible'
    return answer,probe,need,int(Y[trim_cost.argmin()]),int(Y[all_cost.argmin()])

def save(name,rows):
    with (ROOT/(name+'.csv')).open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def run():
    x=np.loadtxt(ROOT/'cycles.csv',delimiter=',',skiprows=1)
    f=np.loadtxt(ROOT/'flow.csv',skiprows=1)
    y=(x[:,1]!=100).astype(int)
    t=x[:,6:]
    stable=x[:,5]==0
    with (ROOT/'decisions.csv').open() as fp:
        inputs=list(csv.DictReader(fp))
    rng=np.random.default_rng(6007)
    margins=[];out=[]
    for g in [90,100,115,130]:
        train=stable&(x[:,4]!=g)
        T,F,Y=t[train],f[train],y[train]
        for panel,limit,shared,fg in margin_library(T,F,Y):
            margins.append(dict(holdout=g,panel=panel,noise_limit_exclusive=limit,
                 paired_sources='/'.join(TAGS[j] for j in shared),min_flow_gap=fg,separated=limit>TOL))
        ctr=(np.median(F[Y==0])+np.median(F[Y==1]))/2
        centers=np.array([np.median(T[Y==j],axis=0) for j in [0,1]])
        def add(name,cycle,temp,flow,channel,tol=TOL):
            ix=cycle-1
            assert not train[ix]
            a,probe,need,trim,untrim=match(T,F,Y,temp,flow,tol)
            out.append(dict(scenario=name,cycle=cycle,holdout=g,actual=y[ix],review=a,
                flow_only=int(flow<ctr),temperature_centroid=int(np.argmin(np.linalg.norm(centers-temp,axis=1))),
                changed=channel,localized=probe,temperature_ambiguous=int(need),
                closest_trimmed=trim,closest_all=untrim))
        for r in inputs:
            if int(r['holdout'])!=g: continue
            ci=int(r['cycle'])
            add(r['test'],ci,np.array([float(r['T'+str(i)]) for i in range(1,5)]),
                f[ci-1],r['changed_probe'])
        for i in np.flatnonzero(stable&(x[:,4]==g)):
            noise=rng.uniform(-.06,.06,5)
            v=np.r_[t[i]+rng.uniform(-10,10),f[i]]+noise
            # Exhaust each sensor position once per cycle. A single offset, no plant interface.
            for j in range(5):
                w=v.copy()
                w[j]+=rng.choice([-1.,1.])*rng.uniform(.6,2.)
                add('five_positions',i+1,w[:4],w[4],TAGS[j])
            for tol in [.05,.10,.15,.20,.30]:
                add('tolerance_'+str(tol),i+1,w[:4],w[4],TAGS[j],tol)
    save('reference_margins',margins)
    save('five_channel_decisions',out)
    print('separated panels per fold:',[r['panel'] for r in margins if r['separated']])
    summary=[]
    for key in dict.fromkeys(r['scenario'] for r in out):
        sub=[r for r in out if r['scenario']==key]
        for m in ('review','flow_only','temperature_centroid','closest_trimmed','closest_all'):
            a=np.array([r[m] for r in sub]);u=np.array([r['actual'] for r in sub])
            z=dict(scenario=key,method=m,n=len(sub),correct=sum(a==u),wrong=sum((a!=u)&(a!=-1)),
                 unresolved=sum(a==-1),probe_hits='',wrong_probes='')
            if m=='review':
                z['probe_hits']=sum(r['localized']==r['changed'] for r in sub)
                z['wrong_probes']=sum(r['localized'] in TAGS and r['localized']!=r['changed'] for r in sub) if key in ('offset_one','common_and_one','five_positions','pair_probe') else ''
            summary.append(z)
            if m=='review' or key=='five_positions':print(*z.values())
    save('five_channel_summary',summary)
if __name__=='__main__':run()
