"""Offline commissioning examples on the UCI cooler reference library.
Evaluate hypothetical measurement arrangements, never communicate with a device.
"""
import csv
import sys
from pathlib import Path
from itertools import combinations, product
from functools import lru_cache
import numpy as np
HERE=Path(__file__).resolve().parent
P=HERE.parent
sys.path.insert(0,str(P))
from certificate import TAGS,match
RAW=np.loadtxt(P/'cycles.csv',delimiter=',',skiprows=1)
X=RAW[:,6:]; F=np.loadtxt(P/'flow.csv',skiprows=1)
STABLE=RAW[:,5]==0
Y=(RAW[:,1]!=100).astype(int)
FOLDS=(90,100,115,130)
def dump(file,rows):
    with (HERE/file).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def margins(train,flow=.10):
    """Max exclusive temperature error for each subset of retained channels."""
    normal=train&(Y==0); low=train&(Y==1)
    d=X[normal,None,:]-X[None,low,:]
    gap=abs(F[normal,None]-F[None,low])
    # A surviving flow measurement can itself separate every pair.
    out={}
    for mask in range(32):
        ids=[i for i in range(4) if mask & (1<<i)]
        if mask&16 and gap.min()>2*flow:
            out[mask]=float('inf');continue
        width=np.ptp(d[:,:,ids],axis=2)/4 if len(ids)>=2 else np.zeros_like(gap)
        if mask&16:width=np.where(gap>2*flow,np.inf,width)
        out[mask]=float(width.min())
    return out
def separation(layout,table):
    """Worst limit when each alternative can discard one whole recording group."""
    masks=[sum(1<<i for i,g in enumerate(layout) if g==source) for source in set(layout)]
    masks.append(0)
    return min(table[31 & ~(a|b)] for a in masks for b in masks)
def canonical(layout):
    used=[]
    for i in layout:
        if i not in used:used.append(i)
    return tuple(used.index(i) for i in layout)
def layouts(n=5):
    if n==1:yield (0,);return
    for tail in layouts(n-1):
        for item in range(max(tail)+2):
            yield tail+(item,)
def describe(layout):
    return ' / '.join('+'.join(TAGS[i] for i,g in enumerate(layout) if g==s) for s in sorted(set(layout)))
def solve(start,accepted,move=(1,1,1,1,1),new_price=4,cap=2,allow_new=True,locked=()):
    """Enumerate assignments by increasing paid effort with branch-and-bound pruning.
    Recorder IDs are physical resources. Existing inputs can move to a spare slot.
    Units are illustrative. Capacity applies to every final group.
    """
    existing=max(start)+1
    if min(move)<0 or new_price<0: raise ValueError('nonnegative costs required')
    best=None
    def search(part,cost,changed):
        nonlocal best
        if best is not None and cost>best[0]:return
        i=len(part)
        if i==len(start):
            if canonical(part) in accepted:
                new=len(set(part)-set(range(existing)))
                key=(cost,changed,new,part)
                if best is None or key<best:best=key
            return
        # New resources are interchangeable. Only the first unused ID is needed.
        stop=max(existing,max(part,default=-1)+1)+1 if allow_new else existing
        order=[start[i]]+[j for j in range(stop) if j!=start[i] and i not in locked]
        for dest in order:
            if part.count(dest)>=cap:continue
            extra=move[i]*(dest!=start[i])+new_price*(dest>=existing and dest not in part)
            search(part+(dest,),cost+extra,changed+(dest!=start[i]))
    search((),0,0)
    return best
def plans():
    libs=[margins(STABLE&(RAW[:,4]!=g)) for g in FOLDS]
    limits={layout:min(separation(layout,t) for t in libs) for layout in layouts()}
    accepted={k for k,v in limits.items() if v>.10}
    dump('all_layouts.csv',[dict(layout=describe(k),groups=len(set(k)),limit_exclusive_C=v,
                              passes_at_0_10=v>.1) for k,v in limits.items()])
    rows=[]
    for u,v in combinations(range(5),2):
        start=canonical(tuple(u if i==v else i for i in range(5)))
        for policy,kwargs in [('spare slot',dict(allow_new=False)),('no spare slot',dict(cap=1)),
                               ('unequal effort',dict(move=(2,4,3,1,5)))]:
            # No spare slot: only offer moving one of the shared pair to a new recorder.
            if policy=='no spare slot':
                # Every passing five-source result needs one new recorder in this scenario.
                # A passing original configuration is always retained.
                if start in accepted: sol=(0,0,0,start)
                else: sol=solve(start,accepted,**kwargs)
            else:sol=solve(start,accepted,**kwargs)
            row=dict(pair=TAGS[u]+'+'+TAGS[v],policy=policy,before=describe(start),passed=start in accepted,
                     effort='',moves='',new_recorders='',action='no feasible option',after='',limit_after_C='')
            if sol:
                cost,moved,new,arr=sol
                changes=[]
                for j,(before,after) in enumerate(zip(start,arr)):
                    if before==after:continue
                    others=[TAGS[k] for k in range(5) if start[k]==after and k!=j]
                    changes.append(TAGS[j]+' to '+('recorder with '+' + '.join(others) if others else 'new recorder'))
                row.update(effort=cost,moves=moved,new_recorders=new,action=', '.join(changes) or 'keep layout',
                           after=describe(arr),limit_after_C=limits[canonical(arr)])
            rows.append(row)
    dump('plans.csv',rows)
    print('pass',len(accepted),'of',len(limits),'used at 0.15',sum(v>.15 for v in limits.values()))
    for r in rows:
        if r['policy']=='spare slot':print(r['pair'],r['action'],r['effort'])
    return accepted,rows
def time_check():
    order=np.arange(len(Y))
    end=int(len(Y)*.8)
    split=[('strict first 80%',STABLE&(order<end),STABLE&(order>=end))]
    early=np.zeros(len(Y),bool);late=early.copy()
    for state in [3,20,100]:
        ix=np.flatnonzero(STABLE&(RAW[:,1]==state))
        early[ix[:len(ix)//2]]=True
        late[ix[len(ix)//2:]]=True
    split.append(('first half within state',early,late))
    rows=[]
    for label,train,test in split:
        T=X[train];f=F[train];y=Y[train]
        for scenario in ['as measured','single offset']:
            rng=np.random.default_rng(6007)
            for i in np.flatnonzero(test):
                values=np.r_[X[i],F[i]]
                for j in (range(5) if scenario=='single offset' else [-1]):
                    copy=values.copy()
                    if j!=-1:copy[j]+=rng.choice([-1.,1.])*rng.uniform(.6,2.)
                    a,probe,_,b,_=match(T,f,y,copy[:4],copy[4])
                    rows.append(dict(split=label,scenario=scenario,cycle=i+1,truth=Y[i],offset=j,
                                     strict=a,closest=b,probe=probe))
    dump('time_checks.csv',rows)
    for s in sorted(set((r['split'],r['scenario']) for r in rows)):
        sub=[r for r in rows if (r['split'],r['scenario'])==s]
        print(s,'n',len(sub),'reduced',sum(r['truth'] for r in sub))
        for field in ['strict','closest']:
            print(field,'correct',sum(r[field]==r['truth'] for r in sub),'wrong',sum(r[field]>=0 and r[field]!=r['truth'] for r in sub),'defer',sum(r[field]<0 for r in sub))
if __name__=='__main__':
    plans();time_check()
