"""Grouped, out-of-fold replay. Simulated record discrepancies never touch a device."""
from pathlib import Path
from collections import defaultdict
import csv
import numpy as np
from evidence import Record,ThermalReview,reconcile
ROOT=Path(__file__).resolve().parent
def save(name,rows):
    with (ROOT/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def run():
    raw=np.loadtxt(ROOT/'cycles.csv',delimiter=',',skiprows=1)
    groups=raw[:,4];stable=raw[:,5]==0;reduced=(raw[:,1]!=100).astype(int)
    X=raw[:,6:]
    rng=np.random.default_rng(461291)
    rows=[];audit=[];comparisons=[]
    for hold in sorted(set(groups)):
        train=stable&(groups!=hold)
        model=ThermalReview(X[train],reduced[train])
        test=np.flatnonzero((groups==hold)&stable)
        assert set(np.flatnonzero(train)).isdisjoint(test)
        def evaluate(case,i,x,dash,changed='',pair=''):
            predictions,probe,d=model.baselines(x,dash)
            row=dict(test=case,cycle=i+1,holdout=int(hold),pair=pair,truth=reduced[i],
                changed_probe=changed,**dict(zip(('T1','T2','T3','T4'),x)),display_C=dash,
                **predictions,suspect=probe,fit_full=d[0].min(),fit_reduced=d[1].min())
            rows.append(row)
            return row
        for i in np.flatnonzero(groups==hold):
            t=X[i];delta=t[2]-t[3]
            evaluate('measured_stable' if stable[i] else 'measured_transient',i,t,delta)
            if not stable[i]:continue
            # Stress tests: artificial changes to in-memory temperature readings.
            for scenario,count in [('offset_one',1),('offset_two',2)]:
                a=t.copy()
                idx=rng.choice(4,count,replace=False)
                a[idx]+=rng.uniform(.6,2.,count)*rng.choice([-1,1],count)
                evaluate(scenario,i,a,a[2]-a[3],','.join('TS'+str(j+1) for j in idx))
            drift=t+rng.uniform(-10,10)
            evaluate('common_and_one',i,drift+np.eye(4)[3]*1.2,drift[2]-drift[3]-1.2,'TS4')
        # Matched physical condition and normal partner, same non-cooler profile.
        full=test[reduced[test]==0]
        used=defaultdict(int)
        for j,i in enumerate(test[reduced[test]==1]):
            pool=full[(raw[full,2:4]==raw[i,2:4]).all(axis=1)]
            assert len(pool)>0
            profile=tuple(raw[i,2:4])
            k=pool[used[profile]%len(pool)]
            used[profile]+=1
            cold=X[i].copy();healthy=X[k].copy()
            low=cold[2]-cold[3];normal=healthy[2]-healthy[3];pair=str(i+1)+'-'+str(k+1)
            # Three views of the exact same displayed scalar, two aligned controls.
            altered=healthy.copy();altered[3]=altered[2]-low
            for case,ix,v,dsp,channel in [
              ('pair_physical',i,cold,low,''),('pair_probe',k,altered,low,'TS4'),
              ('pair_record',k,healthy,low,''),('pair_masked',i,cold,normal,''),
              ('pair_full',k,healthy,normal,'')]:
                evaluate(case,ix,v,dsp,channel,pair)
            # Independent, fabricated permission examples. No UCI permission labels exist.
            gap=low-normal
            when=100+j
            event=Record('HX1','temperature difference',gap,when,when+2)
            permit=Record('HX1',event.field,gap,when-10,when+5)
            decoys=[
              Record('HX2',event.field,gap,when-10,when+5),
              Record('HX1','unrelated field',gap,when-10,when+5),
              Record('HX1',event.field,gap+.3,when-10,when+5),
              Record('HX1',event.field,gap,when-20,when-10)]
            for mode,ev,permits,complete,indep in [
             ('covered',event,decoys+[permit],True,True),
             ('outside_scope',event,decoys,True,True),
             ('incomplete',event,decoys,False,True),
             ('no_event',None,decoys,True,True),
             ('same_origin',event,decoys,True,False)]:
                answer=reconcile(normal,low,when,ev,permits,complete,indep)
                audit.append(dict(pair=pair,fixture=mode,action=answer))
    save('decisions',rows);save('authorization_checks',audit)
    for scenario in dict.fromkeys(r['test'] for r in rows):
        q=[r for r in rows if r['test']==scenario]
        for m in ['display','local_delta','centroid','all_four','trimmed_nearest','review']:
            ans=np.array([r[m] for r in q]);truth=np.array([r['truth'] for r in q])
            comparisons.append(dict(test=scenario,method=m,n=len(q),correct=sum(ans==truth),
               wrong=sum((ans!=-1)&(ans!=truth)),deferred=sum(ans==-1),
               false_reduced=sum((ans==1)&(truth==0)),false_full=sum((ans==0)&(truth==1))))
    save('comparison',comparisons)
    for r in comparisons:
        if r['method']=='review' or r['test'] in ['measured_stable','offset_one','common_and_one']:
            print(*r.values())
    for scenario in ['offset_one','common_and_one','pair_probe']:
        q=[r for r in rows if r['test']==scenario]
        print(scenario,len(q),sum(r['suspect']==r['changed_probe'] for r in q),
            sum(r['suspect'].startswith('TS') and r['suspect']!=r['changed_probe'] for r in q))
    sensitivity=[]
    for scenario in ['measured_stable','measured_transient','offset_one','offset_two','pair_probe']:
        q=[r for r in rows if r['test']==scenario]
        for tol in [.05,.10,.15,.20,.25,.30,.40]:
            a=np.array([r['fit_full'] for r in q])<=tol
            b=np.array([r['fit_reduced'] for r in q])<=tol
            y=np.array([r['truth'] for r in q])
            sensitivity.append(dict(scenario=scenario,tol=tol,correct=sum((a!=b)&(b==y)),
               wrong=sum((a!=b)&(b!=y)),defer=sum(a==b)))
    save('sensitivity',sensitivity)
if __name__=='__main__':run()
