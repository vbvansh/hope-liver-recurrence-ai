#!/usr/bin/env python3
"""EXP-012: model B and the new model at the same share of found new tumours (main test pairs): false alarms on the main,
clean and gone pairs, appearing tumours found. Reads the scorer outputs of evaluate_012.sh; prints counts only.
Usage: HOPE_ROOT=<storage> python -I equal_share.py"""
import csv,os,numpy as np
V=os.environ["HOPE_ROOT"]+"/outputs/experiments/EXP-012/eval/views/strict/outputs/experiments/"; R=lambda p:list(csv.DictReader(open(p)))
def L(m,s): return np.array([float(r["matched_score"]) if r["matched_score"] not in("","None") else -1 for r in R(V+m+"/score_%s/lesions.csv"%s)])
def F(m,s): return [(r["case_id"],float(r["score"])) for r in R(V+m+"/score_%s/candidates.csv"%s) if r["status"] not in("TP","neutral")]
n={s:len([l for l in open(V+"EXP-012/%s_cases.txt"%s) if l.strip()]) for s in("test","clean","gone","appears")}
for share in(.61,.65,.69,.73):
    o=[]
    for m in("EXP-011b-B","EXP-012"):
        l=np.sort(L(m,"test"))[::-1]; t=l[int(round(share*len(l)))-1]; f=lambda s:[c for c,x in F(m,s) if x>=t]
        o.append("%s: false alarms per main pair %.2f, clean pairs with an alarm %.0f%%, gone %.0f%%, appearing tumours found %.0f%%"%(m,len(f("test"))/n["test"],100*len(set(f("clean")))/n["clean"],100*len(set(f("gone")))/n["gone"],100*(L(m,"appears")>=t).mean()))
    print("both find %.0f%% of the new tumours | "%(100*share)+" || ".join(o))
