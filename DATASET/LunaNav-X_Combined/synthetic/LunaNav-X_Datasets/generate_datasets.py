"""Generate synthetic LunaNav-X engineering baseline datasets (NumPy only)."""
from pathlib import Path
import csv, json, numpy as np
ROOT=Path(__file__).resolve().parent
SEED=20261223
SPLITS={"train":1800,"validation":300,"test":300}
DEPTH_FEATURES=["valid_depth_fraction","mean_depth_m","depth_std_m","center_median_depth_m","median_depth_gradient_m_per_pixel","median_local_roughness_m","near_depth_fraction","invalid_depth_fraction"]
SITE_FEATURES=["science_value","distance_cost","terrain_risk","slope_risk","thermal_margin","battery_reserve","communications_margin","uncertainty"]
HEALTH_FEATURES=["battery_margin","thermal_margin","communication_margin","localization_quality","sensor_freshness","tilt_risk"]
def extract_depth_features(frame):
    valid=np.isfinite(frame)&(frame>=.15)&(frame<=12)
    d=frame[valid].astype(float)
    h,w=frame.shape
    cv=valid[h//4:3*h//4,w//4:3*w//4]
    center=frame[h//4:3*h//4,w//4:3*w//4][cv]
    hm=valid[:,1:]&valid[:,:-1]; vm=valid[1:,:]&valid[:-1,:]
    gx=np.abs(frame[:,1:][hm]-frame[:,:-1][hm])
    gy=np.abs(frame[1:,:][vm]-frame[:-1,:][vm])
    grad=np.concatenate([gx,gy])
    # Local residual from median of fully-valid 3x3 neighborhoods.
    patches=np.lib.stride_tricks.sliding_window_view(frame,(3,3))
    pm=np.lib.stride_tricks.sliding_window_view(valid,(3,3)).all(axis=(-2,-1))
    p=patches[pm]; rough=np.abs(p[:,1,1]-np.median(p,axis=(1,2))) if len(p) else np.array([])
    frac=float(valid.mean())
    return [frac,float(d.mean()) if len(d) else 0.,float(d.std()) if len(d) else 0.,float(np.median(center)) if len(center) else 0.,float(np.median(grad)) if len(grad) else 0.,float(np.median(rough)) if len(rough) else 0.,float((d<1.5).sum()/len(d)) if len(d) else 0.,1-frac]
def depth_frame(rng, scenario):
    h,w=32,48
    yy,xx=np.mgrid[-1:1:complex(h),-1:1:complex(w)]
    z=rng.uniform(3,8)+rng.uniform(-.3,.3)*xx+rng.uniform(-.45,.45)*yy+rng.normal(0,rng.uniform(.01,.07),(h,w))
    p=rng.uniform(0,.035)
    if scenario=="scattered_rocks":
        z+=rng.normal(0,rng.uniform(.12,.36),(h,w))
        for _ in range(rng.integers(2,7)):
            mask=(xx-rng.uniform(-.9,.9))**2+(yy-rng.uniform(-.9,.9))**2<rng.uniform(.03,.13)**2
            z[mask]=rng.uniform(.9,2.4)
    elif scenario=="near_obstacle":
        mask=(np.abs(xx-rng.uniform(-.15,.15))<rng.uniform(.33,.64))&(np.abs(yy-rng.uniform(-.15,.15))<rng.uniform(.45,.85))
        z[mask]=rng.uniform(.3,1.05)+rng.normal(0,.03,mask.sum())
    elif scenario=="rough_terrain":
        z+=rng.normal(0,rng.uniform(.48,1.2),(h,w))
    elif scenario=="sensor_dropout":
        p=rng.uniform(.35,.95)
    elif scenario=="slope":
        z+=rng.uniform(1.1,2.7)*xx+rng.uniform(-.5,.5)*yy
    z=np.clip(z,.15,12).astype(np.float32)
    invalid=rng.random((h,w))<p
    z[invalid]=rng.choice(np.array([0.,15.,np.nan],dtype=np.float32),size=invalid.sum())
    return z
def depth_rule(a):
    v,mean,std,center,grad,rough,near,invalid=a
    # This is an authored teaching rule, not a repository-verified rule.
    if v==0: return 1.
    return float(np.clip(max(1.55*invalid,2.5*near, .82*np.clip((2.-center)/1.7,0,1),.95*np.clip((grad-.06)/.75,0,1),.95*np.clip((rough-.03)/.50,0,1),.65*np.clip((std-.20)/1.7,0,1)),0,1))
def depth_label(s):
    return "CLEAR" if s<.3 else ("CAUTION" if s<.65 else "HAZARD")
def site_rule(a):
    science,distance,terrain,slope,thermal,battery,comms,uncertainty=a
    s=.30*science+.10*(1-distance)+.15*(1-terrain)+.12*(1-slope)+.10*thermal+.10*battery+.08*comms+.05*(1-uncertainty)
    return float(s)
def health_rule(a):
    battery,thermal,comms,localization,freshness,tilt=a
    weighted=.22*battery+.19*thermal+.14*comms+.15*localization+.20*freshness+.10*(1-tilt)
    return float(min(weighted,min(battery,thermal,freshness,1-tilt)+.25))
def make_vector(rng,n,dim):
    # mixture produces good, poor and ambiguous operating conditions
    x=rng.uniform(0,1,(n,dim))
    return x
def write_csv(path, headers, rows):
    with path.open("w",newline="") as f:
        writer=csv.writer(f); writer.writerow(headers); writer.writerows(rows)
def save(model,split,names,x,y,labels,scenario=None,depth=None):
    out=ROOT/model; out.mkdir(exist_ok=True)
    ids=np.array([f"{model}-{split}-{i:04d}" for i in range(len(x))])
    extras={} if scenario is None else {"scenario":scenario}
    if depth is not None: extras["depth_m"]=depth
    np.savez_compressed(out/f"{split}.npz",X=x.astype(np.float32),y_score=y.astype(np.float32),y_label=labels,sample_id=ids,feature_names=np.array(names),**extras)
    headers=["sample_id"]+([] if scenario is None else ["scenario"])+names+["target_score","target_label"]
    rows=[[ids[i]]+([] if scenario is None else [scenario[i]])+list(map(float,x[i]))+[float(y[i]),labels[i]] for i in range(len(x))]
    write_csv(out/f"{split}.csv",headers,rows)
    return {str(k):int(v) for k,v in zip(*np.unique(labels,return_counts=True))}
def main():
    rngs=np.random.SeedSequence(SEED).spawn(9)
    summary={"seed":SEED,"provenance":"Generated synthetic examples; rule labels authored for this package; not original repository data.","repository_commit":"d76c93eb12740388949b05881e24f3c8fe01e78a","splits":SPLITS,"models":{}}
    for m,(name,features) in enumerate([("depth_terrain_hazard",DEPTH_FEATURES),("mission_site_ranker",SITE_FEATURES),("system_health",HEALTH_FEATURES)]):
        info=summary["models"][name]={"features":features,"label_counts":{}}
        for j,(split,n) in enumerate(SPLITS.items()):
            rng=np.random.default_rng(rngs[m*3+j])
            scenario=depth=None
            if m==0:
                kinds=np.array(["clear","scattered_rocks","near_obstacle","rough_terrain","sensor_dropout","slope"])
                scenario=np.resize(kinds,n); rng.shuffle(scenario)
                depth=np.stack([depth_frame(rng,s) for s in scenario])
                x=np.array([extract_depth_features(d) for d in depth],dtype=np.float32)
                y=np.array([depth_rule(a) for a in x],dtype=np.float32); labels=np.array([depth_label(s) for s in y])
            elif m==1:
                x=make_vector(rng,n,8)
                # Add candidates with strong science value, margins and low costs.
                k=n//3; x[:k]=rng.uniform(.65,1,(k,8)); x[:k,[1,2,3,7]]=rng.uniform(0,.32,(k,4)); rng.shuffle(x)
                y=np.array([site_rule(a) for a in x],dtype=np.float32); labels=np.where(y>=.65,"PREFERRED","REVIEW")
            else:
                x=make_vector(rng,n,6)
                k=n//2; x[:k]=rng.uniform(.70,1,(k,6)); x[:k,5]=rng.uniform(0,.30,k); rng.shuffle(x)
                y=np.array([health_rule(a) for a in x],dtype=np.float32); labels=np.where(y>=.70,"SAFE","REVIEW")
            x=x.astype(np.float32)
            info["label_counts"][split]=save(name,split,features,x,y,labels,scenario,depth)
            if split=="train":
                mean=x.mean(axis=0,dtype=np.float64); scale=x.std(axis=0,dtype=np.float64); scale[scale<1e-8]=1
                info["training_normalization"]={"mean":mean.tolist(),"scale":scale.tolist(),"note":"Fit only on training inputs. Use for new MLPs; not original saved model normalization."}
    (ROOT/"dataset_metadata.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps({k:v["label_counts"] for k,v in summary["models"].items()},indent=2))
if __name__=="__main__": main()
