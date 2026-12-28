"""Validation / cross-validation only: does a plain dark-blob finder (multi-scale Laplacian of Gaussian, no training) reach the
small tumours that nnU-Net never marks? Search area = automatic liver, closed and widened by 5 mm (no tumour mask used)."""
import os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy import ndimage as nd
import importlib.util as u
sp=u.spec_from_file_location("v",os.path.join(os.path.dirname(os.path.abspath(__file__)),"visible.py")); v=u.module_from_spec(sp); sp.loader.exec_module(v)
R,E,rd=v.R,v.E,v.rd; KS=(20,50,100,200)
def find(img,liv):
    b=nd.find_objects(liv.astype(np.uint8))[0]; b=tuple(slice(max(0,s.start-8),s.stop+8) for s in b); L=liv[b]; x=img[b].astype(np.float32)
    A=nd.binary_closing(np.pad(L,8),iterations=6)[8:-8,8:-8,8:-8]|L
    med=np.median(x[L]); sd=1.4826*np.median(np.abs(x[L]-med)); y=nd.gaussian_filter(x,1.5)
    A&=(y>med-75)                                   # leave out fat, air and gallbladder-like fluid at the edge
    near=nd.distance_transform_edt(A); x=np.where(A,np.clip(x,med-90,med+30),med)   # bright vessels flattened
    best=np.full(x.shape,-1e9,np.float32)
    for s in (2,3,4.5,6.5): np.maximum(best,s*s*nd.gaussian_laplace(x,s,truncate=3)/sd,out=best)
    best[near<3]=-1e9; pk=(best==nd.maximum_filter(best,7))&(best>0); z=np.argwhere(pk); o=np.argsort(-best[pk])[:max(KS)]
    return z[o]+np.array([s.start for s in b]),int((near>=3).sum())
def case(a):
    k,c,ids=a
    if k=="A": d=R+"/processed/v1/cases/"+c; img=rd(d+"/image_pvp.nii.gz"); liv=rd(d+"/liver_pvp.nii.gz")>0
    else:
        import pandas as pd
        d=E+"EXP-011b/pair_release/cases/"+c; f=R+"/processed/nnunet/nnUNet_raw/Dataset512_EXP011B_WithPrior/imagesTr/"+c+"_0000.nii.gz"
        img=rd(f); liv=rd(os.path.join(os.path.dirname(os.path.realpath(f)),"liver.nii.gz"))>0
    ins=rd(d+"/lesion_instances.nii.gz"); P,V=find(img,liv); near=nd.grey_dilation(ins,footprint=nd.generate_binary_structure(3,1)) if len(P) else ins
    lab=[int(near[tuple(p)]) for p in P]; return [(c,i,lab.index(i) if i in lab else 10**9,(near==i).sum()/V) for i in ids],len(P)
if __name__=="__main__":
    k=sys.argv[1]; W=int(sys.argv[2])
    if k=="A": st=v.status(E+"EXP-007b/score_cv",E+"EXP-007b/pass_marks.json")
    else: w=E+"EXP-011b/eval/views/strict/outputs/experiments/EXP-011b-B"; st=v.status(w+"/score_val",w+"/pass_marks.json")
    by={}
    for (c,i),s in st.items(): by.setdefault(c,[]).append(i)
    pri=[c for c in sorted(by) if any(st[(c,i)]=="never marked" for i in by[c])]
    with ProcessPoolExecutor(W) as ex: out=list(ex.map(case,[(k,c,by[c]) for c in pri]))
    rk={(c,i):(r,p) for o,_ in out for c,i,r,p in o}
    print("Paper %s data: %d scans with a never-marked small tumour, median %d blobs per scan"%(k,len(pri),np.median([n for _,n in out])))
    for g in("found","too low","never marked"):
        q=[r for x,(r,p) in rk.items() if st[x]==g]; pv=[p for x,(r,p) in rk.items() if st[x]==g]; print("   %-13s n %3d | reached by the first %s"%(g,len(q)," | ".join("%d blobs: %.0f%% (luck %.0f%%)"%(K,100*np.mean([r<K for r in q]),100*np.mean([1-(1-p)**K for p in pv])) for K in KS)))
