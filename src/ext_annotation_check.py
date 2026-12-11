#!/usr/bin/env python3
# FirstWords - Extension (interview only): does our outside-lab result depend on transcriber annotations?
#
# Found 2026-12 (ISS-37): in the Gillam corpus, codes for omitted words (e.g. "0ed", "0is") appear in
# 44% of impaired children's transcripts but in only 1 of 493 typical children's. ENNI and Conti4 never
# use omission codes. Whether that reflects real grammar errors or coding practice, it is EXPERT human
# annotation, so a screen that reads it is not a screen that works from plain speech.
# Check: strip every omission code and "[* ...]" error code from Gillam, re-extract our features, and
# re-score the ENNI-trained model. If the AUC does not move, our result does not ride on annotations.
# USAGE: .venv/bin/python src/ext_annotation_check.py
import glob, os, re, shutil, sys, tempfile
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ext_crosscorpus as cc
import stage3_delay_classifier as s3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GILLAM = os.path.join(ROOT, "data", "childes", "Gillam")
OMIT = re.compile(r"(?<![\w&])0[a-z']+")
ERR = re.compile(r"\[\* [^\]]*\]")


def chi_text(path):
    s = open(path, errors="ignore").read()
    return " ".join(l for l in s.split("\n*") if l.startswith("CHI:"))


def main():
    groups = {os.path.basename(f): f.split(os.sep)[-3] for f in glob.glob(GILLAM + "/*/*/*.cha")}
    counts = pd.DataFrame([{"group": g, "omission": bool(OMIT.search(chi_text(os.path.join(GILLAM, g, f.split(os.sep)[-2], f))))}
                           for f, g in ((p, groups[os.path.basename(p)]) for p in glob.glob(GILLAM + "/*/*/*.cha"))
                           if g in ("TD", "SLI")])
    print("Gillam transcripts with at least one omission code:")
    for g, d in counts.groupby("group"):
        print(f"  {g:3s}: {d.omission.sum()} of {len(d)} ({d.omission.mean():.1%})")

    tmp = tempfile.mkdtemp(); clean = os.path.join(tmp, "Gillam")
    shutil.copytree(GILLAM, clean)
    for f in glob.glob(clean + "/**/*.cha", recursive=True):
        lines = open(f, errors="ignore").read().split("\n")
        open(f, "w").write("\n".join(OMIT.sub("", ERR.sub("", l)) if l.startswith("*CHI:") else l for l in lines))

    enni = s3.load_enni()
    for F in (["mluw", "mlum", "mattr50", "age_months"], ["mluw", "mattr50", "age_months"]):
        m = make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=2000)).fit(enni[F], enni.y)
        res = []
        for path in (GILLAM, clean):
            g = cc.extract_corpus(path); g = g[g.group.isin(["TD", "SLI"])].dropna(subset=F)
            res.append(roc_auc_score((g.group == "SLI").astype(int), m.predict_proba(g[F])[:, 1]))
        print(f"ENNI-trained {'+'.join(F)} on Gillam: original AUC {res[0]:.3f} | annotations removed {res[1]:.3f}")
    shutil.rmtree(tmp, ignore_errors=True)
    print("\nRead: identical AUC means our outside-lab result comes from the words themselves, not from")
    print("expert annotations that a recording would never have.")


if __name__ == "__main__":
    main()
