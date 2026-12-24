#!/usr/bin/env python3
"""One clean data folder for the team: six folders with the datasets' original names, one simple README each.

What (data lead, 24 Dec 2026): <HOPE_ROOT>/processed/team_repository/ with README.md and
  MCT-LTDiag/ PLC-CECT/ WAW-TACE/ TCIA-Colorectal-Liver-Metastases/ LiTS/ CancerVerse/
Each folder: README.md (what it is, numbers counted from the tables, how it was prepared, what to know, licence),
manifest.csv (one row per case), lesions.csv (one row per tumour), train / val / test.txt (WAW-TACE, TCIA and LiTS: test.txt
only), excluded.csv (what was left out and why), cases/ and checksums.md5. CancerVerse joins the HCC patients and all other
patients (processed/cancerverse_v1 + cancerverse_v2) and also has patients.csv.
Only usable cases are in cases/ (the releases also keep the folders of excluded patients). The case files are not copied:
cases/<id> is a link to the checked release folder, and rclone follows the links when it uploads.
Why: teammates find every dataset under its own name, without our internal release numbers.

checksums.md5 reuses the releases' lists (their files are unchanged); files without a known checksum are hashed (--hash; for
CancerVerse's second part, 66 GB: run it as a job). Rerunning rebuilds tables, READMEs and links.
Usage: python -I team_repository.py [--project P] [--out DIR] [--only NAME ...] [--hash] [--workers 8]
Prints counts only.
"""
import argparse
import hashlib
import json
import os
import random
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
STRATA = ["<10", "10-19", "20-29", ">=30"]
SPLITS = ["train", "val", "test"]
FIVE = {"MCT-LTDiag": ("v1", "MCT-LTDiag"), "PLC-CECT": ("v1", "PLC-CECT"), "WAW-TACE": ("v2_external", "WAW-TACE"),
        "TCIA-Colorectal-Liver-Metastases": ("v2_external", "TCIA-CRLM"), "LiTS": ("v2_external", "LiTS")}
TUMOURS = {"HCC": "hepatocellular carcinoma", "ICC": "intrahepatic cholangiocarcinoma", "CHCC": "combined HCC-cholangiocarcinoma",
           "CRLM": "colorectal cancer liver metastasis", "BCLM": "breast cancer liver metastasis",
           "HH": "haemangioma, benign", "CN": "control, no tumour"}
CHANGE = {"stray_piece": "ignore: mask piece off the liver", "mct_lt10mm": "ignore: < 10 mm on 5 mm slices",
          "lits_lt10mm_thick": "ignore: < 10 mm on slices > 2 mm", "stray_segment": "ignore: segment outside the liver"}
WHY_OUT = [("field of view", "the tumour lies outside the reference scan"), ("not alignable", "the tumours were drawn on a phase that could not be aligned"),
           ("became ignore", "all tumours are smaller than 10 mm (not reliable on 5 mm slices)"), ("outside the liver tissue", "the tumour is not inside the liver tissue")]


def rd(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def save(df, path):
    df.to_csv(path + ".part", index=False, lineterminator="\n")
    os.replace(path + ".part", path)


def write(path, text):
    with open(path + ".part", "w") as f:
        f.write(text.rstrip() + "\n")
    os.replace(path + ".part", path)


def link_cases(out, pairs):
    """pairs: {case_id: source folder}. Exactly these links."""
    d = os.path.join(out, "cases")
    os.makedirs(d, exist_ok=True)
    for name in set(os.listdir(d)) - set(pairs):
        os.unlink(os.path.join(d, name))                       # only links live here; unlink refuses a real folder
    for c, src in pairs.items():
        p, t = os.path.join(d, c), os.path.relpath(src, d)
        if os.path.islink(p) and os.readlink(p) == t:
            continue
        if os.path.lexists(p):
            os.unlink(p)
        os.symlink(t, p)


def gb(n):
    return "%.1f GB" % (n / 1e9)


def size_of(pairs):
    n = b = 0
    for src in pairs.values():
        for e in os.scandir(src):
            n += 1
            b += e.stat().st_size
    return n, b


def size_row(les):
    c = les["size_stratum"].value_counts()
    return " / ".join("%d" % c.get(s, 0) for s in STRATA)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def checksums(out, sources, pairs, do_hash, workers):
    """checksums.md5 of one dataset folder: known checksums of the releases + newly hashed files."""
    known = {}
    for s in sources:
        p = os.path.join(s, "checksums.md5")
        if os.path.exists(p):
            for line in open(p):
                known[os.path.join(os.path.realpath(s), line[34:].rstrip("\n"))] = line[:32]
    want, todo = [], []
    for c, src in sorted(pairs.items()):
        for f in sorted(os.listdir(src)):
            full = os.path.join(os.path.realpath(src), f)
            want.append(("cases/%s/%s" % (c, f), full))
            if full not in known:
                todo.append(full)
    if todo and not do_hash:
        return "checksums.md5 not written: %d files without a known checksum (run with --hash in a job)" % len(todo)
    old = [f for _, f in want if f in known]
    sample = random.Random(0).sample(old, min(12, len(old)))
    if any(md5(f) != known[f] for f in sample):
        sys.exit("STOP: a file differs from its release checksum")
    with ThreadPoolExecutor(workers) as ex:
        known.update(zip(todo, ex.map(md5, todo)))
    lines = ["%s  %s" % (known[f], rel) for rel, f in want]
    for f in sorted(os.listdir(out)):
        if os.path.isfile(os.path.join(out, f)) and f != "checksums.md5" and not f.endswith(".part"):
            lines.append("%s  %s" % (md5(os.path.join(out, f)), f))
    write(os.path.join(out, "checksums.md5"), "\n".join(lines))
    return "checksums.md5: %d files (%d hashed now, %d known ones re-checked)" % (len(lines), len(todo), len(sample))


# ------------------------------------------------------------------------------------------- texts

FORMAT = """## The files of one case

{files}

All files of a case lie on the same grid, so they fit on top of each other voxel by voxel.

| Property | Value |
|---|---|
| Voxel size | 1 x 1 x 1 mm |
| Orientation | LPS (identity direction) |
| CT values | HU, clipped to -200 ... 200, int16 |
| Area | the liver plus 20 mm on every side |

**Label values** in `lesion_label.nii.gz`: 0 = background, 1 = {one}, {two}3 = ignore (do not count it as right or wrong)."""

TABLES = """## The tables

- `manifest.csv`: one row per case (diagnosis, split, phases, slice thickness, number of tumours, largest tumour).
- `lesions.csv`: one row per tumour. **Count the rows with `class` = 1{cls2} and `in_release` = True.** Sizes are measured on the original scan; the size group uses the largest diameter on one slice.
- {lists}
- `excluded.csv`: what was left out, with the reason.
- `checksums.md5`: check your download with `md5sum -c checksums.md5`."""

LOAD = """## Load a case (Python, SimpleITK)

```python
import SimpleITK as sitk
case = "cases/<case_id>"                       # a line of {lst}
image = sitk.GetArrayFromImage(sitk.ReadImage(f"{{case}}/{img}"))      # order z, y, x
label = sitk.GetArrayFromImage(sitk.ReadImage(f"{{case}}/lesion_label.nii.gz")){note}
```"""

COMMON_KNOW = ["**The liver masks are automatic** (TotalSegmentator) and can leave out tumours at the edge of the liver. Search the whole image, and do not delete detections outside the liver mask.",
               "**Keep all data of a patient in one split.** Use the lists given here, so that everyone's results can be compared."]

FIVE_TEXT = {
    "MCT-LTDiag": dict(
        what="Four-phase CT of patients with different liver tumours, each patient with one examination. We use it for **training, validation and internal testing**.",
        prep=[("Read the four phases", "non-contrast (nc), arterial (ap), portal-venous (pvp) and delayed (dp), one examination per patient"),
              ("Aligned the phases", "the authors had already aligned them to the portal-venous phase. In 142 phases the liver did not fit well, so we aligned those again"),
              ("Cleaned the tumour masks", "small mask pieces, pieces off the liver and tumours under 10 mm became *ignore*. The slices are 5 mm thick and the authors did not draw tumours under 1 cm, so tiny labels are not reliable"),
              ("Made one format", "1 mm voxels, HU -200 ... 200, cropped to the liver + 20 mm. The crop comes from the automatic liver mask, never from a tumour"),
              ("Added healthy-liver masks", "the liver without any tumour, with and without a 5 mm safety margin"),
              ("Checked everything", "automatic checks on every case, and pictures looked at by the data lead")],
        know=["**5 mm slices:** small tumours are hard to see and tumours under 10 mm are set to ignore.",
              "One patient has no non-contrast phase, because that scan is broken in the original data.",
              "**Haemangiomas are benign** (class 2). Our experiments count cancers only (class 1) and treat haemangiomas as neutral."],
        lic="CC0 (free to use)", cite="Wu et al., *Scientific Data* 2025; Harvard Dataverse, doi:10.7910/DVN/S3RW15"),
    "PLC-CECT": dict(
        what="Four-phase CT of patients with primary liver cancer, plus control patients without a tumour. We use it for **training, validation and internal testing**.",
        prep=[("Repaired the scans", "the published files had a wrong voxel size, most volumes were upside down and the CT values were stored as 0-255. We restored the size, the direction and the HU values (tool: LiverPreprocessing by Yifan Li)"),
              ("Aligned the phases", "every phase was aligned to the portal-venous phase: first by the centre of the liver, then with a flexible (B-spline) registration"),
              ("Left out unsuitable patients", "31 patients whose tumour is not inside the liver tissue (for example in the bile duct)"),
              ("Made one format", "1 mm voxels, HU -200 ... 200, cropped to the liver + 20 mm. The crop comes from the automatic liver mask, never from a tumour"),
              ("Added healthy-liver masks", "the liver without any tumour, with and without a 5 mm safety margin"),
              ("Checked everything", "automatic checks on every case, and pictures looked at by the data lead")],
        know=["**The voxel size is an estimate** (about +-10 % between slices), because the original size was lost.",
              "The lowest CT value is -160 HU. A value of -200 in the nc, ap or dp phase means that scan did not cover this place.",
              "4 patients have no delayed phase, because the published file was a copy of another phase.",
              "Haemangiomas and cysts are not drawn in this dataset."],
        lic="CC BY 4.0", cite="Luo et al., *Scientific Data* 2025; Science Data Bank, doi:10.57760/sciencedb.12207"),
    "WAW-TACE": dict(
        what="CT of patients with HCC who were treated with TACE (a treatment through the liver artery). We use it for **external testing only: never train on it and never tune settings on it**.",
        prep=[("Read the phases each patient has", "most patients have all four phases, some have fewer"),
              ("Aligned the phases", "each phase was aligned to the portal-venous phase in two ways, and the better one was kept. Phases that could not be aligned were left out"),
              ("Moved the tumour masks", "each tumour was drawn on one phase and was moved together with that phase"),
              ("Left out 4 patients", "2 had no usable tumour left, and in 2 the tumour lies outside the portal-venous scan"),
              ("Made one format", "1 mm voxels, HU -200 ... 200, cropped to the liver + 20 mm. The crop comes from the automatic liver mask, never from a tumour"),
              ("Checked everything", "automatic checks on every case, and pictures looked at by the data lead")],
        know=["`phases_present` in `manifest.csv` tells you which phases a patient has. 2 patients have no portal-venous phase.",
              "Benign lesions are not drawn, so some \"false alarms\" may be real benign lesions."],
        lic="CC BY 4.0", cite="Zenodo record 12741586 and its publication"),
    "TCIA-Colorectal-Liver-Metastases": dict(
        what="Portal-venous CT of patients with colorectal cancer that has spread to the liver. We use it for **external testing only: never train on it and never tune settings on it**.",
        prep=[("Converted the scans", "from DICOM files to NIfTI, with every tumour kept as its own mask"),
              ("Cleaned the tumour masks", "3 segments that lie outside the liver became *ignore*"),
              ("Made one format", "1 mm voxels, HU -200 ... 200, cropped to the liver + 20 mm. The crop comes from the automatic liver mask, never from a tumour"),
              ("Kept the dataset's own masks", "its liver mask and its hepatic and portal veins"),
              ("Checked everything", "automatic checks on every case, and pictures looked at by the data lead")],
        know=["Only the portal-venous phase exists.",
              "`liver_reference.nii.gz` is the dataset's own liver mask and includes the tumours: a safer search area than `liver_pvp.nii.gz`.",
              "In some patients one tumour is drawn inside another; the inner one is in `lesions.csv` with `in_release` = False."],
        lic="CC BY 4.0", cite="Simpson et al., *Scientific Data* 2024; doi:10.7937/QXK2-QG03"),
    "LiTS": dict(
        what="CT of patients with primary or secondary liver tumours, from the Liver Tumor Segmentation challenge. We use it for **external testing only: never train on it and never tune settings on it**.",
        prep=[("Took the 131 labelled scans", "from the Medical Segmentation Decathlon copy (Task03_Liver)"),
              ("Repaired 20 scans", "cases 28-47 had a wrong voxel size (1 x 1 x 1 mm). They are the patients of the 3D-IRCADb-01 dataset, so we took the true size from there"),
              ("Cleaned the tumour masks", "tumours under 10 mm on scans with slices thicker than 2 mm became *ignore*"),
              ("Made one format", "1 mm voxels, HU -200 ... 200, cropped to the liver + 20 mm. The crop comes from the automatic liver mask, never from a tumour"),
              ("Kept the dataset's own liver mask", "as `liver_reference.nii.gz`"),
              ("Checked everything", "automatic checks on every case, and pictures looked at by the data lead")],
        know=["One scan per patient. The phase is not stated; we treat it as portal-venous.",
              "13 scans have no tumour. The tumour type is not given.",
              "`liver_reference.nii.gz` is the dataset's own liver mask and includes the tumours: a safer search area than `liver_pvp.nii.gz`."],
        lic="non-commercial use only", cite="Bilic et al., *Medical Image Analysis* 2023; Antonelli et al., *Nature Communications* 2022; for cases 28-47 also 3D-IRCADb-01 (IRCAD, Strasbourg)")}

FILES_FIVE = """| File | Content |
|---|---|
| `image_<phase>.nii.gz` | the CT ({phases}) |
| `liver_<phase>.nii.gz` | automatic liver mask, 0 / 1 |
| `lesion_label.nii.gz` | the tumours, see the label values below |
| `lesion_instances.nii.gz` | each tumour with its own number (= `lesion_id` in `lesions.csv`) |
| `lesion_free_<phase>.nii.gz` | healthy liver: the liver without tumours and a 5 mm margin around them |
| `lesion_free_nomargin_<phase>.nii.gz` | the same without the margin |
{extra}| `case.json` | details: original voxel size, alignment quality, crop, diagnosis |"""


def know_list(items):
    return "\n".join("%d. %s" % (i, t) for i, t in enumerate(items, 1))


def prep_table(steps):
    return "| Step | What we did and why |\n|---|---|\n" + "\n".join("| %d. %s | %s |" % (i, a, b) for i, (a, b) in enumerate(steps, 1))


# ------------------------------------------------------------------------------------------- the five one-visit datasets

def build_five(name, project, root):
    rel, ds = FIVE[name]
    src = os.path.join(project, "processed", rel)
    out = os.path.join(root, name)
    os.makedirs(out, exist_ok=True)
    m, l, x = (rd(os.path.join(src, f + ".csv")) for f in ("manifest", "lesions", "exclusion"))
    m, l, x = m[m["dataset"] == ds], l[l["dataset"] == ds], x[x["dataset"] == ds]
    split = {}
    for s in (SPLITS if rel == "v1" else ["test"]):
        f = os.path.join(src, "splits", s + ".txt") if rel == "v1" else os.path.join(src, "lists", "test_%s.txt" % ds)
        split.update({c: s for c in open(f).read().split()})
    use = m[m["case_id"].isin(split)].copy()
    if set(use["case_id"]) != set(m[m["excluded"] != "True"]["case_id"]):
        sys.exit("STOP: the lists and the excluded flags of %s disagree" % name)
    use["split"] = use["case_id"].map(split)
    mc = ["case_id", "dataset", "diagnosis", "split", "phases_present", "phase_notes", "native_slice_mm", "liver_dice_nc", "liver_dice_ap",
          "liver_dice_dp", "registration_failed_phases", "n_malignant_lesions", "n_haemangiomas", "n_ignore_regions", "lesion_count_group",
          "max_diameter_bin"]
    man = use[mc].rename(columns={"registration_failed_phases": "weakly_aligned_phases"})
    if name != "MCT-LTDiag":
        man = man.drop(columns="n_haemangiomas")
    if name in ("TCIA-Colorectal-Liver-Metastases", "LiTS"):
        man = man.drop(columns=["liver_dice_nc", "liver_dice_ap", "liver_dice_dp", "weakly_aligned_phases", "phase_notes"])
    les = l[l["case_id"].isin(split)].copy()
    les["class_original"] = les["class_v1"] if "class_v1" in les else les["class_source"]
    les["change"] = (les["change_v1_1"] if "change_v1_1" in les else les["label_change"]).map(lambda v: CHANGE.get(v, v))
    lc = ["case_id", "lesion_id", "class", "class_original", "change", "drawn_phase", "inplane_max_diameter_mm", "max3d_diameter_mm",
          "equivalent_diameter_mm", "volume_ml", "size_stratum", "native_slice_mm", "liver_overlap_pvp", "in_release"]
    if "not_on_grid_reason" in les:
        lc.append("not_on_grid_reason")
    les = les[lc]
    gone = x[x["excluded_from_split"] == "True"]
    exc = pd.DataFrame({"case_id": gone["case_id"], "reason": [next((t for k, t in WHY_OUT if k in r), r) for r in gone["reason"]]}).drop_duplicates("case_id")
    if len(exc) != int((m["excluded"] == "True").sum()):
        sys.exit("STOP: %d excluded patients but %d reasons (%s)" % (int((m["excluded"] == "True").sum()), len(exc), name))
    for f in os.listdir(out):
        if f.endswith((".csv", ".txt", ".md", ".md5")):
            os.remove(os.path.join(out, f))
    save(man, os.path.join(out, "manifest.csv"))
    save(les, os.path.join(out, "lesions.csv"))
    if len(exc):
        save(exc, os.path.join(out, "excluded.csv"))
    used = [s for s in SPLITS if (use["split"] == s).any()]
    for s in used:
        write(os.path.join(out, s + ".txt"), "\n".join(sorted(use[use["split"] == s]["case_id"])))
    pairs = {c: os.path.join(src, "cases", c) for c in sorted(use["case_id"])}
    link_cases(out, pairs)

    n, b = size_of(pairs)
    cnt = les[(les["in_release"] == "True")]
    mal, hae, ign = cnt[cnt["class"] == "1"], cnt[cnt["class"] == "2"], pd.to_numeric(use["n_ignore_regions"]).sum()
    ph = Counter()
    for v in use["phases_present"]:
        ph.update(v.split("|"))
    scans = sum(ph.values())
    thick = pd.to_numeric(use["native_slice_mm"])
    T = FIVE_TEXT[name]
    diag = Counter(use["diagnosis"])
    rows = [("Patients", "**%d**%s" % (len(use), "" if used == ["test"] else " (train %d / validation %d / test %d)" % tuple(int((use["split"] == s).sum()) for s in SPLITS))),
            ("CT scans (phases)", "%d: %s" % (scans, ", ".join("%s %d" % (p, ph[p]) for p in ("nc", "ap", "pvp", "dp") if ph[p])))]
    if name != "LiTS":
        rows.append(("Patients by tumour type", ", ".join("%s (%s) %d" % (d, TUMOURS.get(d, d), k) if d in TUMOURS else "%s %d" % (d, k) for d, k in diag.most_common())))
    rows += [("Cancer tumours", "**%d**" % len(mal)), ("... by size < 10 / 10-19 / 20-29 / 30 mm and more", size_row(mal))]
    if len(hae):
        rows.append(("Haemangiomas (benign)", "%d" % len(hae)))
    no = int((pd.to_numeric(use["n_malignant_lesions"]) + pd.to_numeric(use["n_haemangiomas"].replace("", "0")) == 0).sum())
    rows += [("Patients without a tumour", "%d" % no), ("Ignore regions", "%d" % ign),
             ("Original slice thickness", "%.2g mm" % thick.median() if thick.min() == thick.max() else "%.2g to %.2g mm (median %.2g)" % (thick.min(), thick.max(), thick.median())),
             ("Left out", "%d patients (`excluded.csv`)" % len(exc) if len(exc) else "none"), ("Size", "%s, %d files" % (gb(b), n))]
    extra = ""
    if name in ("TCIA-Colorectal-Liver-Metastases", "LiTS"):
        extra = "| `liver_reference.nii.gz` | the dataset's own liver mask, tumours included |\n"
    if name.startswith("TCIA"):
        extra += "| `hepatic_vein.nii.gz`, `portal_vein.nii.gz` | the dataset's own vessel masks |\n"
    phases = "phases: " + ", ".join("`%s`" % p for p in ("nc", "ap", "pvp", "dp") if ph[p]) if len(ph) > 1 else "phase: `pvp`"
    lists = "`train.txt`, `val.txt`, `test.txt`: the split, by patient." if len(used) == 3 else "`test.txt`: every case. There is no training part on purpose."
    know = T["know"] + (COMMON_KNOW if len(used) == 3 else COMMON_KNOW[:1])
    tab = TABLES.format(cls2=" or 2" if len(hae) else "", lists=lists)
    if not len(exc):
        tab = "\n".join(q for q in tab.split("\n") if "excluded.csv" not in q)
    write(os.path.join(out, "README.md"), "\n\n".join([
        "# %s" % name.replace("TCIA-", "TCIA ", 1) if name.startswith("TCIA") else "# %s" % name, T["what"],
        "## The numbers\n\n| | |\n|---|---|\n" + "\n".join("| %s | %s |" % r for r in rows),
        "## How we prepared it\n\n" + prep_table(T["prep"]),
        FORMAT.format(files=FILES_FIVE.format(phases=phases, extra=extra), one="cancer", two="2 = haemangioma (benign), " if len(hae) else ""), tab,
        "## Good to know\n\n" + know_list(know),
        LOAD.format(lst="train.txt" if len(used) == 3 else "test.txt", img="image_pvp.nii.gz", note=""),
        "## Licence and citation\n\n- Licence of the original dataset: **%s**. We changed the data as described above.\n- Please cite: %s.\n- Liver masks: TotalSegmentator (Wasserthal et al., *Radiology: AI* 2023).\n\nQuestions: Vansh (HOPE data lead)." % (T["lic"], T["cite"])]))
    stat = {"name": name, "patients": len(use), "scans": scans, "tumours": len(mal), "sizes": size_row(mal), "bytes": b, "files": n, "out": len(exc),
            "split": " / ".join(str(int((use["split"] == s).sum())) for s in SPLITS) if len(used) == 3 else "test only",
            "use": "training + testing" if len(used) == 3 else "external test only", "extra": "%d haemangiomas" % len(hae) if len(hae) else ""}
    return stat, [src], pairs


# ------------------------------------------------------------------------------------------- CancerVerse

def build_cancerverse(project, root):
    out = os.path.join(root, "CancerVerse")
    os.makedirs(out, exist_ok=True)
    M, L, P, X, pairs, srcs = [], [], [], [], {}, []
    for v in ("cancerverse_v1", "cancerverse_v2"):
        src = os.path.join(project, "processed", v)
        if "FAIL |" in open(os.path.join(src, "qc", "checks.md")).read():
            sys.exit("STOP: %s has failed checks" % v)
        m, l, p, x = (rd(os.path.join(src, f + ".csv")) for f in ("manifest", "lesions", "patients", "exclusion"))
        p["diagnosis"] = p["patient"].map(dict(zip(m["patient"], m["diagnosis"])))
        u = m[m["excluded"] != "True"]
        pairs.update({c: os.path.join(src, "cases", c) for c in u["case_id"]})
        M.append(u); L.append(l[l["case_id"].isin(set(u["case_id"]))]); P.append(p); X.append(x[x["excluded_from_split"] == "True"]); srcs.append(src)
    m, l, p, x = (pd.concat(t, ignore_index=True) for t in (M, L, P, X))
    if m["case_id"].duplicated().any() or p["patient"].duplicated().any():
        sys.exit("STOP: a scan or a patient appears twice")
    man = m[["case_id", "patient", "split", "diagnosis", "date", "day", "phase", "outlined", "native_slice_mm", "native_spacing_mm", "liver_ml_grid", "n_tumours"]
            + ["n_" + s for s in STRATA] + ["max_diameter_bin", "n_fragments_ignore", "n_review_ignore", "flags"]].rename(columns={"outlined": "tumour_outlined"})
    man.insert(1, "dataset", "CancerVerse")
    les = l[["case_id", "patient", "split", "date", "day", "phase", "lesion_id", "class", "class_source", "change", "inplane_max_diameter_mm", "max3d_diameter_mm",
             "equivalent_diameter_mm", "volume_ml", "size_stratum", "in_release"]].rename(columns={"class_source": "class_original"})
    pat = p[["patient", "split", "diagnosis", "scan_dates", "course", "scans_usable", "outlined_scans", "tumours_counted", "phases", "span_days"]].rename(
        columns={"scans_usable": "scans", "outlined_scans": "scans_with_tumour_outline"})
    pat = pat[pd.to_numeric(pat["scans"]) > 0]
    for f in os.listdir(out):
        if f.endswith((".csv", ".txt", ".md", ".md5")):
            os.remove(os.path.join(out, f))
    save(man, os.path.join(out, "manifest.csv"))
    save(les, os.path.join(out, "lesions.csv"))
    save(pat, os.path.join(out, "patients.csv"))
    save(x[["case_id", "patient", "reason"]], os.path.join(out, "excluded.csv"))
    for s in SPLITS:
        write(os.path.join(out, s + ".txt"), "\n".join(sorted(m[m["split"] == s]["case_id"])))
    link_cases(out, pairs)
    n, b = size_of(pairs)
    c = les[les["in_release"] == "True"]
    dates = pd.to_numeric(pat["scan_dates"])
    with_t = int((m["outlined"] == "True").sum())
    tri = lambda d, k: " / ".join(str(int((d["split"] == s).sum())) for s in SPLITS)  # noqa: E731
    dg = Counter(pat["diagnosis"])
    label = {"HCC": "HCC", "ICC": "bile-duct cancer in the liver (ICC)", "liver metastases": "liver metastases (coded)", "other cancer code": "another cancer's code, mostly metastases",
             "no code": "no diagnosis code", "non-cancer code": "non-cancer code only", "other primary liver cancer": "other primary liver cancer"}
    thick = pd.to_numeric(m["native_slice_mm"])
    why = Counter(x["reason"])
    nk, ni = int((les["change"] == "outline review: keep").sum()), int((les["change"] == "outline review: ignore").sum())
    text = "\n\n".join([
        "# CancerVerse (liver part)",
        "CT scans of cancer patients with a tumour in the liver. **Half of the patients were scanned on two or more dates**, so this is our dataset for follow-up questions, such as finding new tumours. "
        "It holds every CancerVerse patient with a liver tumour outline on at least one scan. Every visit has one CT phase.",
        "## The numbers\n\n| | |\n|---|---|\n" + "\n".join("| %s | %s |" % r for r in [
            ("Patients", "**%d** (train / validation / test %s)" % (len(pat), tri(pat, 0))),
            ("... by diagnosis code", ", ".join("%s %d" % (label.get(d, d), k) for d, k in dg.most_common())),
            ("... with 2 or more scan dates", "%d" % int((dates >= 2).sum())),
            ("CT scans", "**%d** (train / validation / test %s)" % (len(m), tri(m, 0))),
            ("... with a tumour outline / no liver tumour found", "%d / %d" % (with_t, len(m) - with_t)),
            ("... by phase", ", ".join("%s %d" % (k.replace("_", " "), v) for k, v in Counter(m["phase"]).most_common())),
            ("Tumours", "**%d** (a tumour seen on 3 dates counts 3 times)" % len(c)),
            ("... by size < 10 / 10-19 / 20-29 / 30 mm and more", size_row(c)),
            ("Original slice thickness", "median %.2g mm" % thick.median()),
            ("Left out", "%d scans: %s" % (len(x), "; ".join("%s %d" % kv for kv in why.most_common()))), ("Size", "%s, %d files" % (gb(b), n))]),
        "## How we prepared it\n\n" + prep_table([
            ("Chose the patients", "all with a liver tumour outline, with every one of their CT scans"),
            ("Found the liver", "automatically with TotalSegmentator, because CancerVerse gives no liver mask here"),
            ("Made one format", "1 mm voxels, HU -200 ... 200, cropped to the liver + 20 mm. The crop comes from the automatic liver mask, never from a tumour"),
            ("Cleaned the tumour outlines", "tiny pieces (one slice or under 5 mm) became *ignore*"),
            ("Checked doubtful outlines by eye", "the data lead looked at outlines larger than 20 cm or reaching outside the liver area: %d were kept, %d became *ignore* (outlines far from the liver are ignored by rule since the fourth download batch)" % (nk, ni)),
            ("Split by patient", "70 / 10 / 20 %, so no patient is in two parts"),
            ("Checked everything", "automatic checks on every scan")]),
        FORMAT.format(files="""| File | Content |
|---|---|
| `image.nii.gz` | the CT |
| `liver.nii.gz` | automatic liver mask, 0 / 1 |
| `lesion_label.nii.gz` | the tumours, see the label values below (only for scans with a tumour) |
| `lesion_instances.nii.gz` | each tumour with its own number (= `lesion_id` in `lesions.csv`; only for scans with a tumour) |
| `case.json` | details: patient, date, phase, original voxel size, crop |""", one="tumour", two=""),
        TABLES.format(cls2="", lists="`patients.csv`: one row per patient (number of scans, time span; `course` has one letter per date: T = tumour, - = none).\n- `train.txt`, `val.txt`, `test.txt`: the split; each line is one scan.")
        + "\n- In `manifest.csv`, `day` counts the days since the patient's first scan, so you can put the scans in order.",
        "## Good to know\n\n" + know_list([
            "**No lesion files = no liver tumour found.** The CancerVerse radiologists checked these scans.",
            "**The same tumour is not linked between dates.** Each scan was outlined on its own, often by another doctor.",
            "Tumours under 10 mm and treated tumours may be missing in the outlines, so not every \"false alarm\" is a real one.",
            "The phase comes from the scan header and can be wrong. The diagnosis comes from hospital codes and is not a pathology result.",
            "The older name `cancerverse_v1` or `cancerverse_v2` inside `case.json` only says in which of our two processing rounds the scan was prepared."] + COMMON_KNOW),
        LOAD.format(lst="train.txt", img="image.nii.gz", note="   # only if the file exists"),
        "## Licence and citation\n\n- **CC BY-NC-ND 4.0: research only, not commercial.** The CancerVerse authors allowed us to share these prepared files **inside the HOPE team only**. "
        "Do not pass them on, do not publish them and do not share models trained on them outside the team without asking.\n"
        "- Please cite: CancerVerse (MICCAI 2026), https://papers.miccai.org/miccai-2026/0148-Paper0562.html; data: https://huggingface.co/datasets/BodyMaps/CancerVerse.\n"
        "- Liver masks: TotalSegmentator (Wasserthal et al., *Radiology: AI* 2023).\n\nQuestions: Vansh (HOPE data lead)."])
    write(os.path.join(out, "README.md"), text)
    stat = {"name": "CancerVerse", "patients": len(pat), "scans": len(m), "tumours": len(c), "sizes": size_row(c), "bytes": b, "files": n, "out": len(x),
            "split": tri(pat, 0), "use": "follow-up research (several dates per patient)", "extra": "%d patients with >= 2 dates" % int((dates >= 2).sum())}
    return stat, srcs, pairs


def main_readme(root, stats):
    order = list(FIVE) + ["CancerVerse"]
    S = [stats[k] for k in order if k in stats]
    row = "\n".join("| [%s](%s/README.md) | %d | %d | %d | %s | %s |" % (s["name"], s["name"], s["patients"], s["scans"], s["tumours"], s["use"], gb(s["bytes"])) for s in S)
    write(os.path.join(root, "README.md"), """# HOPE liver CT data

Six public CT datasets of liver tumours, all prepared in **the same simple format** (1 mm voxels, HU -200 ... 200, cropped to the liver). One folder per dataset. **Start with the README in the folder you need.**

| Dataset | Patients | CT scans | Cancer tumours | We use it for | Size |
|---|---|---|---|---|---|
%s
| **Together** | **%d** | **%d** | **%d** | | **%s** |

## Which one should I use?

- **To train a detector:** MCT-LTDiag and PLC-CECT (`train.txt`, `val.txt`). They have up to four contrast phases per patient.
- **For the final test on other hospitals:** WAW-TACE, TCIA-Colorectal-Liver-Metastases and LiTS. Never train or tune on them.
- **For follow-up questions** (is there a new tumour?): CancerVerse, where half of the patients have two or more scan dates.

## Rules for everyone

1. Use the split lists in each folder and do not make your own split. Then our results can be compared.
2. Label 3 means *ignore*: it is neither right nor wrong, in training and in testing.
3. Please do not change files here. Copy them to your own computer or cluster first.
4. **CancerVerse is only for our team.** Its authors allowed sharing inside HOPE, not outside.

## Download

Copy the folder you need, then check it with `md5sum -c checksums.md5` inside that folder. For whole datasets use a tool like rclone: they have thousands of small files, and a browser download often stops.

Questions: Vansh (HOPE data lead).""" % (row, sum(s["patients"] for s in S), sum(s["scans"] for s in S), sum(s["tumours"] for s in S), gb(sum(s["bytes"] for s in S))))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=os.environ.get("HOPE_ROOT") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "others")))
    ap.add_argument("--out", default=None, help="default <project>/processed/team_repository")
    ap.add_argument("--only", nargs="+", default=None, choices=list(FIVE) + ["CancerVerse"])
    ap.add_argument("--hash", action="store_true", help="hash files that have no known checksum (CancerVerse: in a job)")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    root = a.out or os.path.join(a.project, "processed", "team_repository")
    os.makedirs(root, exist_ok=True)
    keep = os.path.join(a.project, "outputs", "team_repository_stats.json") if not a.out else os.path.join(root, ".stats.json")
    stats = json.load(open(keep)) if os.path.exists(keep) else {}
    for name in a.only or list(FIVE) + ["CancerVerse"]:
        stat, srcs, pairs = build_cancerverse(a.project, root) if name == "CancerVerse" else build_five(name, a.project, root)
        msg = checksums(os.path.join(root, name), srcs, pairs, a.hash, a.workers)
        stats[name] = stat
        print("%s: %d patients, %d scans, %d cancer tumours (%s), %s, %d files, left out %d, split %s %s | %s" % (
            name, stat["patients"], stat["scans"], stat["tumours"], stat["sizes"], gb(stat["bytes"]), stat["files"], stat["out"], stat["split"], stat["extra"], msg), flush=True)
    main_readme(root, stats)
    with open(keep, "w") as f:
        json.dump(stats, f, indent=1)
    print("datasets in the repository: %d of 6" % len(stats))


if __name__ == "__main__":
    main()
