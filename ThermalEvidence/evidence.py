"""Offline evidence review, separate from benchmark generation. All inputs are aggregates."""
from dataclasses import dataclass
import numpy as np

# Compare temperature geometry allowing an unknown common offset.
# A cluster fits if residuals lie in an interval of width 2*tolerance.
class ThermalReview:
    def __init__(self,temperatures,reduced,tol=.15):
        self.tol=tol
        self.templates=[np.asarray(temperatures)[reduced==c] for c in [0,1]]
        self.centers=np.array([np.median(x,axis=0) for x in self.templates])
        self.drop=np.array([np.median(x[:,2]-x[:,3]) for x in self.templates])
    def review(self,probe):
        # No label, work order, operating group, cycle index or scenario ID is used.
        r=np.asarray(probe)[None,:]-np.concatenate(self.templates)
        # Distances to every reference, for intact and each possible missing probe.
        cols=[[0,1,2,3],[1,2,3],[0,2,3],[0,1,3],[0,1,2]]
        widths=np.stack([np.ptp(r[:,idx],axis=1) for idx in cols],axis=1)
        distance=np.array([a.min(axis=0)/2 for a in np.split(widths,[len(self.templates[0])])])
        ok=distance<=self.tol
        possible=np.where(ok.any(axis=1))[0]
        answer=int(possible[0]) if len(possible)==1 else -1
        suspect='ambiguous'
        if answer!=-1:
            if ok[answer,0]: suspect='none required'
            elif sum(ok[answer])==1:suspect='TS'+str(np.argmax(ok[answer]))
            else:suspect='multiple possible'
        return answer,suspect,distance
    def baselines(self,probe,display):
        # 0 full, 1 reduced, -1 abstain
        methods={'display':int(np.argmin(abs(self.drop-display))),
                 'local_delta':int(np.argmin(abs(self.drop-(probe[2]-probe[3])))),
                 'centroid':int(np.argmin(np.linalg.norm(self.centers-probe,axis=1)))}
        ans,probe_name,d=self.review(probe)
        methods['all_four']=int(d[:,0].argmin())
        methods['trimmed_nearest']=int(d.min(axis=1).argmin())
        methods['review']=ans
        return methods,probe_name,d

@dataclass(frozen=True)
class Record:
    equipment:str
    field:str
    delta:float
    start:int
    end:int

def reconcile(local,display,when,event,permits,complete,independent=True):
    # An explicit complete register is required to call a discrepancy out of scope.
    if not independent or local is None: return 'insufficient'
    gap=display-local
    if abs(gap)<=.10: return 'consistent'
    if event is None or not (event.start<=when<=event.end) or abs(gap-event.delta)>.10:
        return 'unexplained'
    matches=any(p.equipment==event.equipment and p.field==event.field and
                abs(p.delta-event.delta)<=.05 and p.start<=event.start<=event.end<=p.end for p in permits)
    if matches:return 'scope match'
    return 'scope conflict' if complete else 'insufficient'
