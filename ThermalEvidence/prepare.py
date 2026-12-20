"""Extract only cycle-level aggregates from the official UCI archive. No other data sources."""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import csv
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    with ZipFile(ROOT/'hydraulic.zip') as z:
        def data(name):return np.loadtxt(z.open(name+'.txt'))
        profile=data('profile')
        temps=np.column_stack([data('TS'+str(i)).mean(1) for i in range(1,5)])
        flow=data('FS2').mean(1)
    assert temps.shape==(2205,4)
    with (ROOT/'cycles.csv').open('w',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['cycle_1based','cooler_pct','valve_pct','pump','accumulator_bar','unstable','TS1','TS2','TS3','TS4'])
        for i,(row,x) in enumerate(zip(profile,temps)):
            w.writerow([i+1,*map(int,row),*x])
    np.savetxt(ROOT/'flow.csv',flow,header='FS2_cycle_mean_l_per_min',comments='')
