import csv, json
from pathlib import Path
import hashlib
import numpy as np
from generate_datasets import extract_depth_features,depth_rule,depth_label,site_rule,health_rule
ROOT=Path(__file__).resolve().parent
meta=json.loads((ROOT/"dataset_metadata.json").read_text())
all_ids=set()
for model, info in meta["models"].items():
    seen=set()
    for split, n in meta["splits"].items():
        with np.load(ROOT/model/(split+".npz"),allow_pickle=False) as d:
            x=d["X"]; scores=d["y_score"]; labels=d["y_label"]; ids=d["sample_id"]
            assert x.shape==(n,len(info["features"]))
            assert list(d["feature_names"])==info["features"]
            assert np.isfinite(x).all() and np.isfinite(scores).all()
            assert np.all((scores>=0)&(scores<=1))
            assert not all_ids.intersection(ids) and len(set(ids))==n; all_ids.update(ids)
            hashes={hashlib.sha256(row.tobytes()).digest() for row in x}
            assert not seen.intersection(hashes); seen.update(hashes)
            with (ROOT/model/(split+".csv")).open(newline="") as f: rows=list(csv.DictReader(f))
            assert len(rows)==n and [r["sample_id"] for r in rows]==list(ids)
            assert [r["target_label"] for r in rows]==list(labels)
            assert np.array_equal(np.array([[float(r[k]) for k in info["features"]] for r in rows],dtype=np.float32),x)
            assert np.array_equal(np.array([float(r["target_score"]) for r in rows],dtype=np.float32),scores)
            if model=="depth_terrain_hazard":
                assert d["depth_m"].shape==(n,32,48)
                assert np.allclose(np.array([extract_depth_features(f) for f in d["depth_m"]]),x,atol=1e-6)
                expected=np.array([depth_rule(a) for a in x],dtype=np.float32)
                lab=np.array([depth_label(s) for s in expected])
            elif model=="mission_site_ranker":
                expected=np.array([site_rule(a) for a in x],dtype=np.float32)
                lab=np.where(expected>=.65,"PREFERRED","REVIEW")
            else:
                expected=np.array([health_rule(a) for a in x],dtype=np.float32)
                lab=np.where(expected>=.70,"SAFE","REVIEW")
            assert np.allclose(expected,scores,atol=1e-6)
            assert np.array_equal(lab,labels)
            assert {str(k):int(v) for k,v in zip(*np.unique(labels,return_counts=True))}==info["label_counts"][split]
            print(model, split, n, "OK")
print("Total unique IDs:",len(all_ids))
