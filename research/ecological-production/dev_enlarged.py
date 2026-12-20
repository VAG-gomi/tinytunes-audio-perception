#!/usr/bin/env python3
"""Ecological enlarged dev evaluation (shadow, dev only).
180 dev (30/cell family-balanced) after same-family reserve replacement.
Features base44 / base+all81 / log-mel baseline; L2=10, UNKNOWN<0.40.
Repeated grouped-by-uploader folds + leave-one-family-out + label shuffle.
No sealed exam, no seed, no ear, no freeze, no gate entry, no CORA."""
import collections, json, math, pathlib
import numpy as np
import dev_proof as d
import dev_iter as it
HERE = pathlib.Path(__file__).parent
SR = d.SR
ACTIONS = it.ACTIONS
BODIES = it.BODIES


def screen_records():
    acq = json.loads((HERE / "dev-enlarged-acquisition.json").read_text())
    if acq["failures"]:
        raise SystemExit(f"acquisition failures: {acq['failures']}")
    by = collections.defaultdict(list)
    for r in acq["records"]:
        by[(r["cell"], r["tranche"])].append(r)
    chosen, rejected, replacements = [], [], []
    for cell in sorted({r["cell"] for r in acq["records"]}):
        dev = sorted(by[(cell, "dev")], key=lambda r: r["rank"])
        reserve = sorted(by[(cell, "dev_reserve")], key=lambda r: r["rank"])
        quota = collections.Counter(r["family"] for r in dev)
        kept = []
        pool = dev + reserve
        # first pass dev in rank order; reserve only same-family replacement
        for r in pool:
            fam = r["family"]
            if sum(k["family"] == fam for k in kept) >= quota[fam]:
                continue
            if r["tranche"] == "dev_reserve" and not any(
                    x["cell"] == cell and x["family"] == fam
                    for x in rejected):
                continue
            x = d.decode(HERE / "dev-audio" / f"{r['clip_id']}.wav")
            dur = len(x) / SR
            rms_db = 20 * math.log10(np.sqrt((x ** 2).mean()) + 1e-12)
            clip_frac = float((np.abs(x) >= 0.999).mean())
            r = {**r, "duration_s": round(dur, 3),
                 "rms_dbfs": round(rms_db, 2),
                 "clip_frac": round(clip_frac, 5)}
            reason = None
            if not (0.3 <= dur <= 30.5):
                reason = "duration"
            elif rms_db < -55:
                reason = "too quiet"
            elif clip_frac > 0.05:
                reason = "clipping"
            if reason:
                rejected.append({**r, "reason": reason})
                continue
            kept.append(r)
            if r["tranche"] == "dev_reserve":
                replacements.append({"cell": cell, "family": fam,
                                     "clip_id": r["clip_id"]})
        chosen += kept
        print(cell, "kept", len(kept),
              dict(sorted(collections.Counter(
                  k["family"] for k in kept).items())))
    return chosen, rejected, replacements


def feats_for(recs):
    cache = HERE / "dev-enlarged-features.npz"
    data = {}
    if cache.exists():
        z = np.load(cache, allow_pickle=True)
        data = {k: z[k] for k in z.files}
    # reuse dev-iter cache where present (same feature definitions)
    old = HERE / "dev-iter-features.npz"
    if old.exists():
        z = np.load(old, allow_pickle=True)
        for k in z.files:
            data.setdefault(k, z[k])
    Xb, Xn, Xl = [], [], []
    for r in recs:
        cid = str(r["clip_id"])
        if cid in data and len(data[cid]) >= 81 + 78:
            v = data[cid]
        else:
            x = d.decode(HERE / "dev-audio" / f"{cid}.wav")
            fb, _ = d.production_feat(x)
            fn, _ = it.new_feats(x)
            fl = d.baseline_feat(x)
            assert np.all(np.isfinite(fb)) and np.all(np.isfinite(fn)) \
                and np.all(np.isfinite(fl)), cid
            v = np.concatenate([fb, fn, fl])
            data[cid] = v
        Xb.append(v[:44]); Xn.append(v[44:81]); Xl.append(v[81:])
    np.savez(cache, **data)
    return np.array(Xb), np.array(Xn), np.array(Xl)


def grouped_folds(recs, seed, k=5):
    """Assign uploaders to folds, balancing per-cell counts.
    Uploader is within one cell by selection; no uploader split."""
    rng = np.random.default_rng(seed)
    by_up = collections.defaultdict(list)
    for i, r in enumerate(recs):
        by_up[r["uploader"]].append(i)
    ups = list(by_up)
    rng.shuffle(ups)
    # largest uploader groups first for balance, shuffled tie-break kept
    ups.sort(key=lambda u: -len(by_up[u]))
    fold = np.zeros(len(recs), dtype=int)
    cell_fold = collections.Counter()
    fold_n = np.zeros(k, dtype=int)
    for u in ups:
        cell = recs[by_up[u][0]]["cell"]
        scores = [(cell_fold[(cell, j)], fold_n[j], rng.random())
                  for j in range(k)]
        j = int(np.argmin([s[0] * 1000 + s[1] for s in scores]))
        for i in by_up[u]:
            fold[i] = j
        cell_fold[(cell, j)] += len(by_up[u])
        fold_n[j] += len(by_up[u])
    return fold


def crossfit(X, y, classes, fold, l2=10.0):
    P = np.zeros((len(y), len(classes)))
    for k in sorted(set(fold)):
        tr, te = fold != k, fold == k
        m = d.LogReg(l2=l2).fit(X[tr], y[tr], classes)
        P[te] = m.predict_proba(X[te])
    return P


def score(Pa, Pb, recs):
    actions = np.array([r["action"] for r in recs])
    bodies = np.array([r["body"] for r in recs])
    cells = np.array([r["cell"] for r in recs])
    fams = np.array([r["family"] for r in recs])
    pa = np.array(ACTIONS)[Pa.argmax(1)]
    pb = np.array(BODIES)[Pb.argmax(1)]

    def macro(pred, truth, classes):
        per = {c: float((pred[truth == c] == c).mean())
               for c in classes if (truth == c).any()}
        return float(np.mean(list(per.values()))), per
    am, ap = macro(pa, actions, ACTIONS)
    bm, bp = macro(pb, bodies, BODIES)
    joint = (pa == actions) & (pb == bodies)

    def tercile(P, pred, truth):
        conf = P.max(1); order = np.argsort(conf); n = len(conf)
        lo, hi = order[:n // 3], order[-n // 3:]
        return {"bottom": float((pred[lo] == truth[lo]).mean()),
                "top": float((pred[hi] == truth[hi]).mean())}
    return {
        "action_macro": am, "action_per_class": ap,
        "body_macro": bm, "body_per_class": bp,
        "joint": float(joint.mean()),
        "per_cell_joint": {c: float(joint[cells == c].mean())
                           for c in sorted(set(cells))},
        "per_family": {f: {"n": int((fams == f).sum()),
                           "action": float((pa[fams == f] ==
                                            actions[fams == f]).mean()),
                           "body": float((pb[fams == f] ==
                                          bodies[fams == f]).mean()),
                           "joint": float(joint[fams == f].mean())}
                       for f in sorted(set(fams))},
        "unknown_action": float((Pa.max(1) < 0.40).mean()),
        "unknown_body": float((Pb.max(1) < 0.40).mean()),
        "confidence_tercile_action": tercile(Pa, pa, actions),
        "confidence_tercile_body": tercile(Pb, pb, bodies),
        "confusion_action": {t: dict(collections.Counter(pa[actions == t]))
                             for t in ACTIONS},
        "confusion_body": {t: dict(collections.Counter(pb[bodies == t]))
                           for t in BODIES},
    }


def lofo(X, recs):
    actions = np.array([r["action"] for r in recs])
    bodies = np.array([r["body"] for r in recs])
    cells = np.array([r["cell"] for r in recs])
    fams = np.array([r["family"] for r in recs])
    out, ja, jb, jj = {}, [], [], []
    for fam in sorted(set(fams)):
        te = fams == fam
        ma = d.LogReg().fit(X[~te], actions[~te], ACTIONS)
        mb = d.LogReg().fit(X[~te], bodies[~te], BODIES)
        pa = np.array(ACTIONS)[ma.predict_proba(X[te]).argmax(1)]
        pb = np.array(BODIES)[mb.predict_proba(X[te]).argmax(1)]
        a = float((pa == actions[te]).mean())
        b = float((pb == bodies[te]).mean())
        j = float(((pa == actions[te]) & (pb == bodies[te])).mean())
        out[fam] = {"n": int(te.sum()), "cell": cells[te][0],
                    "action": a, "body": b, "joint": j,
                    "pred_action": dict(collections.Counter(pa)),
                    "pred_body": dict(collections.Counter(pb))}
        ja += [a] * int(te.sum()); jb += [b] * int(te.sum())
        jj += [j] * int(te.sum())
    out["_pooled"] = {"action": float(np.mean(ja)),
                      "body": float(np.mean(jb)),
                      "joint": float(np.mean(jj))}
    out["_family_macro"] = {
        k: float(np.mean([v[k] for f, v in out.items()
                          if not f.startswith("_")]))
        for k in ["action", "body", "joint"]}
    return out


def main():
    chosen, rejected, replacements = screen_records()
    print("chosen", len(chosen), "rejected", len(rejected),
          "replacements", replacements)
    for r in rejected:
        print("REJECT", r["cell"], r["family"], r["clip_id"], r["reason"])
    Xb, Xn, Xl = feats_for(chosen)
    print("dims base", Xb.shape, "new", Xn.shape, "logmel", Xl.shape)
    actions = np.array([r["action"] for r in chosen])
    bodies = np.array([r["body"] for r in chosen])
    variants = {"base": Xb, "base+all": np.hstack([Xb, Xn]),
                "logmel_baseline": Xl}
    out = {"n_dev": len(chosen),
           "cells": dict(sorted(collections.Counter(
               r["cell"] for r in chosen).items())),
           "families": dict(sorted(collections.Counter(
               r["family"] for r in chosen).items())),
           "uploaders": len({r["uploader"] for r in chosen}),
           "licences": dict(sorted(collections.Counter(
               "CC0" if "publicdomain" in r["license"] else "CC-BY"
               for r in chosen).items())),
           "rejected": [{k: r.get(k) for k in
                         ["cell", "family", "tranche", "reason",
                          "duration_s", "rms_dbfs"]} for r in rejected],
           "replacements_n": len(replacements),
           "variants": {}}
    for name, X in variants.items():
        fold0 = grouped_folds(chosen, 0)
        s0 = score(crossfit(X, actions, ACTIONS, fold0),
                   crossfit(X, bodies, BODIES, fold0), chosen)
        rep = []
        for seed in range(20):
            fold = grouped_folds(chosen, seed)
            ss = score(crossfit(X, actions, ACTIONS, fold),
                       crossfit(X, bodies, BODIES, fold), chosen)
            rep.append([ss["action_macro"], ss["body_macro"], ss["joint"],
                        ss["action_per_class"]["pluck"],
                        ss["body_per_class"]["string"],
                        ss["body_per_class"]["vocal-tract"],
                        ss["unknown_action"], ss["unknown_body"]])
        rep = np.array(rep)
        lf = lofo(X, chosen)
        out["variants"][name] = {
            "grouped_fold0": s0,
            "repeated_grouped_mean": rep.mean(0).tolist(),
            "repeated_grouped_std": rep.std(0).tolist(),
            "repeated_columns": ["action_macro", "body_macro", "joint",
                                 "pluck", "string", "vocal-tract",
                                 "unknown_action", "unknown_body"],
            "lofo": lf}
        print(f"{name:15s} fold0 act {s0['action_macro']:.3f} "
              f"body {s0['body_macro']:.3f} joint {s0['joint']:.3f} "
              f"pluck {s0['action_per_class']['pluck']:.2f} "
              f"string {s0['body_per_class']['string']:.2f} "
              f"vtract {s0['body_per_class']['vocal-tract']:.2f} | "
              f"rep act {rep[:,0].mean():.3f}±{rep[:,0].std():.3f} "
              f"body {rep[:,1].mean():.3f}±{rep[:,1].std():.3f} "
              f"joint {rep[:,2].mean():.3f}±{rep[:,2].std():.3f} "
              f"pluck {rep[:,3].mean():.2f} string {rep[:,4].mean():.2f} "
              f"vtract {rep[:,5].mean():.2f} | "
              f"LOFO pooled act {lf['_pooled']['action']:.3f} "
              f"body {lf['_pooled']['body']:.3f} "
              f"joint {lf['_pooled']['joint']:.3f} "
              f"fam-macro joint {lf['_family_macro']['joint']:.3f}")
        print("  LOFO", {f: (v["n"], round(v["action"], 2),
                             round(v["body"], 2), round(v["joint"], 2))
                         for f, v in lf.items() if not f.startswith("_")})
    # label-shuffle falsifier on base+all, grouped fold0
    rng = np.random.default_rng(99)
    sh_a, sh_b = actions.copy(), bodies.copy()
    rng.shuffle(sh_a); rng.shuffle(sh_b)
    X = variants["base+all"]
    fold0 = grouped_folds(chosen, 0)
    ss = score(crossfit(X, sh_a, ACTIONS, fold0),
               crossfit(X, sh_b, BODIES, fold0), chosen)
    # score() compares to true labels; recompute shuffle accuracy directly
    pa = np.array(ACTIONS)[crossfit(X, sh_a, ACTIONS, fold0).argmax(1)]
    pb = np.array(BODIES)[crossfit(X, sh_b, BODIES, fold0).argmax(1)]
    out["label_shuffle_base_all"] = {
        "action_vs_shuffled": float((pa == sh_a).mean()),
        "body_vs_shuffled": float((pb == sh_b).mean()),
        "joint_vs_shuffled": float(((pa == sh_a) & (pb == sh_b)).mean())}
    print("label-shuffle", out["label_shuffle_base_all"])
    (HERE / "dev-enlarged-results.json").write_text(
        json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
