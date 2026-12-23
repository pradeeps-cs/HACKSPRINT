"""Export existing synthetic depth arrays as 16-bit metric PNGs."""
from pathlib import Path
import csv,numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent
out=ROOT/'synthetic_depth_png'
rows=[]
for split in ('train','validation','test'):
    folder=out/split;folder.mkdir(parents=True,exist_ok=True)
    with np.load(ROOT/'LunaNav-X_Datasets'/'depth_terrain_hazard'/f'{split}.npz',allow_pickle=False) as d:
        for i,(sample,frame,label,score,scenario) in enumerate(zip(d['sample_id'],d['depth_m'],d['y_label'],d['y_score'],d['scenario'])):
            valid=np.isfinite(frame)&(frame>=.15)&(frame<=12)
            # 0 = invalid; other pixels store millimeters.
            mm=np.zeros(frame.shape,dtype=np.uint16)
            mm[valid]=np.rint(frame[valid]*1000).astype(np.uint16)
            file=folder/f'{sample}.png'
            Image.fromarray(mm).save(file,optimize=True)
            assert np.array_equal(np.array(Image.open(file)),mm)
            rows.append([str(file.relative_to(ROOT)),sample,split,scenario,label,float(score)])
with (out/'manifest.csv').open('w',newline='') as f:
 w=csv.writer(f); w.writerow(['path','sample_id','split','scenario','synthetic_label','synthetic_score']);w.writerows(rows)
print(len(rows),'PNG depth frames')
