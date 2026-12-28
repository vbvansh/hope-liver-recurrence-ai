"""Validation / cross-validation patients only. For small malignant tumours (< 20 mm): can they be told from healthy liver
by brightness, (a) on the portal-venous scan alone, (b) with the patient's other scans? Healthy control spots = the same
tumour shape moved to random tumour-free liver places of the same patient; a tumour is 'visible' when its measure beats
95 % of the control spots of all patients. Numbers only."""
import csv, os, sys, json, numpy as np, SimpleITK as sitk
from concurrent.futures import ProcessPoolExecutor
from scipy import ndimage as nd
R=os.environ["HOPE_ROOT"]; E=R+"/outputs/experiments/"; NS=6
rd=lambda p: sitk.GetArrayFromImage(sitk.ReadImage(p))
def status(d,p):
    t=json.load(open(p))["lesion_threshold"]; o={}
    for r in csv.DictReader(open(d+"/lesions.csv")):
        if r["stratum"] in ("<10","10-19"):
            s=None if r["matched_score"] in ("","None") else float(r["matched_score"])
            o[(r["case_id"],int(r["lesion_id"]))]="never marked" if s is None else ("found" if s>=t else "too low")
    return o
def measure(vols,mask,liver,les,rng):
    """per volume: (spot mean - ring mean)/noise at the tumour and at NS healthy places"""
    b=nd.find_objects(mask.astype(np.uint8))[0]; sh=mask[b]; P=8
    def at(o):
        s=tuple(slice(max(0,x-P),x+n+P) for x,n in zip(o,sh.shape)); m=np.zeros([q.stop-q.start for q in s],bool)
        i=tuple(slice(x-q.start,x-q.start+n) for x,n,q in zip(o,sh.shape,s))
        if any(j.stop>k for j,k in zip(i,m.shape)): return None
        m[i]=sh; L=liver[s]; m=m[tuple(slice(0,n) for n in L.shape)]
        if m.shape!=L.shape: return None
        ring=nd.binary_dilation(m,iterations=7)&~nd.binary_dilation(m,iterations=2)&L&~les[s]
        if ring.sum()<60: return None
        out=[]
        for v in vols:
            w=v[s].astype(np.float32); r=w[ring]; sd=1.4826*np.median(np.abs(r-np.median(r)))+1e-3; out.append((w[m].mean()-np.median(r))/max(sd,3))
        return out
    o=tuple(x.start for x in b); T=at(o); C=[]; H=liver&~nd.binary_dilation(les,iterations=5); z=np.argwhere(H[::3,::3,::3])*3
    if not len(z): return T,C
    for k in range(60):
        if len(C)>=NS: break
        c=z[rng.integers(len(z))]; oo=tuple(int(a-n//2) for a,n in zip(c,sh.shape))
        if min(oo)<0 or any(a+n>q for a,n,q in zip(oo,sh.shape,liver.shape)): continue
        q=H[tuple(slice(a,a+n) for a,n in zip(oo,sh.shape))][sh].mean()
        if q>.95:
            m=at(oo); C+= [m] if m else []
    return T,C
def caseA(a):
    c,ids=a; d=R+"/processed/v1/cases/"+c; rng=np.random.default_rng(0); ins=rd(d+"/lesion_instances.nii.gz"); lab=rd(d+"/lesion_label.nii.gz")
    if not all(os.path.exists(d+"/image_%s.nii.gz"%p) for p in("nc","ap","pvp","dp")): return []
    V=[rd(d+"/image_%s.nii.gz"%p) for p in("pvp","nc","ap","dp")]; liv=rd(d+"/liver_pvp.nii.gz")>0
    return [(c,i,)+measure(V,ins==i,liv|(lab>0),lab>0,rng) for i in ids if (ins==i).any()]
def caseB(a):
    c,ids=a; T=R+"/processed/nnunet/nnUNet_raw/Dataset512_EXP011B_WithPrior/imagesTr/"; d=E+"EXP-011b/pair_release/cases/"+c; rng=np.random.default_rng(0)
    ins=rd(d+"/lesion_instances.nii.gz"); lab=rd(d+"/lesion_label.nii.gz"); now=rd(T+c+"_0000.nii.gz"); was=rd(T+c+"_0001.nii.gz")
    al=E+"EXP-011a/aligned/"+c+"/"; liv=rd(al+"prior_liver_on_current.nii.gz")>0; old=rd(al+"prior_instances_on_current.nii.gz")>0
    dif=nd.gaussian_filter(now.astype(np.float32),1)-nd.gaussian_filter(was.astype(np.float32),1)
    return [(c,i,)+measure([now,dif],ins==i,liv|(lab>0),(lab>0)|old,rng) for i in ids if (ins==i).any()]
def table(name,st,res,combos):
    ok=[(st[(c,i)],T,C) for c,i,T,C in res if T and C]; Cs=np.array([x for _,_,C in ok for x in C])
    print(name,"| tumours measured",len(ok),"| healthy spots",len(Cs))
    for lab,cols in combos:
        # each extra scan is standardised on healthy spots, then the most unusual one counts
        mu,sd=Cs[:,cols].mean(0),Cs[:,cols].std(0); f=lambda X: np.abs((np.array(X)[...,cols]-mu)/sd).max(-1); t=np.quantile(f(Cs),.95)
        s={g:[f(T)>t for q,T,_ in ok if q==g] for g in("found","too low","never marked")}
        print("   %-34s visible: "%lab+" | ".join("%s %d/%d (%.0f%%)"%(g,sum(v),len(v),100*sum(v)/max(1,len(v))) for g,v in s.items()))
if __name__=="__main__":
    lim=int(sys.argv[2]); W=int(sys.argv[3])
    if sys.argv[1]=="A":
        st=status(E+"EXP-007b/score_cv",E+"EXP-007b/pass_marks.json"); f=caseA
    else:
        v=E+"EXP-011b/eval/views/strict/outputs/experiments/EXP-011b-B"; st=status(v+"/score_val",v+"/pass_marks.json"); f=caseB
    by={}
    for (c,i),s in st.items(): by.setdefault(c,[]).append(i)
    pri=sorted(by,key=lambda c:(-any(st[(c,i)]=="never marked" for i in by[c]),c))[:lim]
    with ProcessPoolExecutor(W) as ex: res=[x for r in ex.map(f,[(c,by[c]) for c in pri]) for x in r]
    if sys.argv[1]=="A": table("Paper A data, %d of %d patients"%(len(pri),len(by)),st,res,[("portal-venous alone",[0]),("+ the 3 other phases",[0,1,2,3])])
    else: table("Paper B data, %d of %d pairs"%(len(pri),len(by)),st,res,[("later scan alone",[0]),("+ change since the earlier scan",[0,1]),("change only",[1])])
