"""EXP-013 pre-test, validation / cross-validation only: are missed tumours "never marked" or "marked but scored too low"?"""
import csv, json, os
R=os.environ["HOPE_ROOT"]+"/outputs/experiments/"
S=[("EXP-007a cv (4 phases)",R+"EXP-007a/score_cv",R+"EXP-007a/pass_marks.json"),("EXP-007b cv (PVP)",R+"EXP-007b/score_cv",R+"EXP-007b/pass_marks.json")]
V=R+"EXP-011b/eval/views/strict/outputs/experiments/"
for m in "AB": S.append(("EXP-011b-%s val"%m,V+"EXP-011b-%s/score_val"%m,V+"EXP-011b-%s/pass_marks.json"%m))
for n,d,p in S:
    t=json.load(open(p))["lesion_threshold"]
    L=list(csv.DictReader(open(d+"/lesions.csv"))); C=list(csv.DictReader(open(d+"/candidates.csv")))
    for lab,f in (("all",lambda r:True),("<20",lambda r:r["stratum"] in("<10","10-19"))):
        x=[r for r in L if f(r)]; sc=[None if r["matched_score"] in("","None") else float(r["matched_score"]) for r in x]
        found=sum(s is not None and s>=t for s in sc); low=sum(s is not None and s<t for s in sc); none=sum(s is None for s in sc)
        print("%-24s %-4s targets %4d | found %4d (%.0f%%) | candidate exists but below mark %4d (%.0f%%) | no candidate %4d (%.0f%%)"%(n,lab,len(x),found,100*found/len(x),low,100*low/len(x),none,100*none/len(x)))
    st={}
    for r in C: st.setdefault(r["status"],[0,0]); st[r["status"]][0]+=1; st[r["status"]][1]+=float(r["score"])>=t
    cases=len(set(r["case_id"] for r in C)|set(r["case_id"] for r in L)); print("    candidates total/above mark:",st,"cases",cases)
