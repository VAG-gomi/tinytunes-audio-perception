#!/usr/bin/env python3
"""Ecological dev iteration v2: pluck/string + vocal-tract features.
Dev only. No sealed exam, no seed, no ear, no gate entry.
Falsifiers: repeated shuffled folds, label-shuffle, feature-group ablation,
reserve clips (acquired dev reserve, never in dev-60) as held-out material.
L2=10 fixed as adopted in dev proof (sensitivity 3/30 reported, not selected)."""
import collections, json, math, pathlib
import numpy as np
import dev_proof as d
HERE = pathlib.Path(__file__).parent
SR = d.SR
ACTIONS = ["strike", "pluck", "blow", "vocalize", "liquid-event"]
BODIES = ["metal", "membrane", "string", "vocal-tract", "liquid"]

def f0_track(x):
    """Autocorr f0 per 64ms frame, hop 16ms. Returns f0, harm, env."""
    n, hop = 1024, 256
    if len(x) < n: x = np.pad(x, (0, n - len(x)))
    idx = np.arange(0, len(x) - n + 1, hop)
    fr = x[idx[:, None] + np.arange(n)[None, :]]
    env = np.sqrt((fr ** 2).mean(1) + 1e-12)
    f0 = np.zeros(len(fr)); harm = np.zeros(len(fr))
    lo, hi = int(SR / 800), int(SR / 50)
    for i, seg in enumerate(fr):
        s = (seg - seg.mean()) * np.hanning(n)
        ac = np.correlate(s, s, "full")[n - 1:]
        if ac[0] <= 0: continue
        ac = ac / ac[0]
        lag = lo + int(np.argmax(ac[lo:hi]))
        # parabolic refine
        if 0 < lag < len(ac) - 1:
            a, b, c = ac[lag - 1], ac[lag], ac[lag + 1]
            den = a - 2 * b + c
            lag_r = lag + (0.5 * (a - c) / den if den != 0 else 0.0)
        else:
            lag_r = float(lag)
        harm[i] = ac[lag]; f0[i] = SR / max(lag_r, 1.0)
    return f0, harm, env

def spec_frames(x, n=2048, hop=512):
    if len(x) < n: x = np.pad(x, (0, n - len(x)))
    idx = np.arange(0, len(x) - n + 1, hop)
    fr = x[idx[:, None] + np.arange(n)[None, :]] * np.hanning(n)
    return np.abs(np.fft.rfft(fr, axis=1)), np.fft.rfftfreq(n, 1 / SR)

def harmonic_feats(x, f0, harm, env):
    """String/harmonic signature: partial decay slope, odd/even, HNR,
    inharmonicity proxy, f0 discreteness/glide."""
    spec, freqs = spec_frames(x)
    # map spec frame (hop512) to nearest f0 frame (hop256): index*2
    loud = env > 0.25 * (env.max() + 1e-12)
    voiced = loud & (harm > 0.55) & (f0 > 55) & (f0 < 900)
    slopes, odd_even, hnr, inharm, fund_share = [], [], [], [], []
    for i in np.where(voiced)[0][::2][:40]:
        si = min(i // 2, len(spec) - 1)
        s = spec[si]; f = f0[i]
        amps = []
        for h in range(1, 11):
            target = f * h
            if target > 7500: break
            m = (freqs > target * 0.94) & (freqs < target * 1.06)
            amps.append(s[m].max() if m.any() else 0.0)
        amps = np.array(amps)
        if len(amps) >= 5 and amps[0] > 0:
            la = np.log(amps + 1e-9)
            slopes.append(np.polyfit(np.arange(len(amps)), la, 1)[0])
            odd = amps[0::2].sum(); even = amps[1::2].sum()
            odd_even.append(math.log((odd + 1e-9) / (even + 1e-9)))
            fund_share.append(amps[0] / (amps.sum() + 1e-9))
            # noise between harmonics: median spec in 300-4000 vs harmonic peaks
            band = s[(freqs > 300) & (freqs < 4000)]
            hnr.append(math.log((np.median(amps) + 1e-9) / (np.median(band) + 1e-9)))
            # inharmonicity: peak offset of harmonics 2..6 in cents
            offs = []
            for h in range(2, 7):
                target = f * h
                if target > 6000: break
                m = np.where((freqs > target * 0.92) & (freqs < target * 1.08))[0]
                if len(m): offs.append(abs(1200 * math.log2(freqs[m[np.argmax(s[m])]] / target)))
            if offs: inharm.append(np.median(offs))
    def agg(v, default=0.0):
        v = np.array(v) if len(v) else np.array([default])
        return [float(np.median(v)), float(np.std(v))]
    # f0 contour behaviour on voiced frames
    vf = f0[voiced]
    if len(vf) > 4:
        semis = 12 * np.log2(vf / 110.0)
        d_semi = np.abs(np.diff(semis))
        # discrete notes: concentration near semitone grid + step jumps
        grid_err = np.abs(semis - np.round(semis))
        glide = float(np.median(d_semi))
        jump_frac = float((d_semi > 0.8).mean())
        stable_frac = float((d_semi < 0.15).mean())
        semi_range = float(np.percentile(semis, 90) - np.percentile(semis, 10))
        grid_med = float(np.median(grid_err))
    else:
        glide = jump_frac = stable_frac = semi_range = grid_med = 0.0
    feats = []
    feats += agg(slopes) + agg(odd_even) + agg(hnr) + agg(fund_share)
    feats += [float(np.median(inharm)) / 100.0 if inharm else 0.0,
              float(voiced.mean()), float((harm[loud] > 0.55).mean()) if loud.any() else 0.0,
              glide, jump_frac, stable_frac, semi_range / 12.0, grid_med]
    return feats  # 13

def vocal_feats(x, f0, harm, env):
    """Vocal-tract: formant-envelope peak movement independent of f0,
    syllabic modulation, envelope dips/pauses, breath noise."""
    spec, freqs = spec_frames(x)
    power = spec ** 2
    # smoothed log spectral envelope (moving avg over ~24 bins)
    ls = np.log(power + 1e-12)
    k = 25
    env_spec = np.apply_along_axis(lambda r: np.convolve(r, np.ones(k) / k, mode="same"), 1, ls)
    band = (freqs > 250) & (freqs < 3500)
    bf = freqs[band]
    peaks1, peaks2 = [], []
    for row in env_spec:
        r = row[band]
        i1 = int(np.argmax(r)); peaks1.append(bf[i1])
        r2 = r.copy(); r2[max(0, i1 - 40):i1 + 40] = -1e9
        peaks2.append(bf[int(np.argmax(r2))])
    peaks1, peaks2 = np.array(peaks1), np.array(peaks2)
    # movement only on loud spec frames
    senv = np.sqrt(power.mean(1))
    loud = senv > 0.25 * (senv.max() + 1e-12)
    def move(p):
        if loud.sum() < 4: return 0.0, 0.0
        lp = np.log(p[loud] + 1)
        return float(lp.std()), float(np.median(np.abs(np.diff(lp))))
    m1 = move(peaks1); m2 = move(peaks2)
    # envelope syllabic structure (hop 16ms env)
    le = np.log(env + 1e-9); le_c = le - le.mean()
    mod = np.abs(np.fft.rfft(le_c * np.hanning(len(le_c)))) ** 2
    mf = np.fft.rfftfreq(len(le_c), 0.016)
    def modshare(a, b):
        m = (mf >= a) & (mf < b)
        return float(mod[m].sum() / (mod.sum() + 1e-12))
    peak = env.max() + 1e-12
    active = env > 0.15 * peak
    # dips: active->inactive transitions per sec; pause fraction inside span
    trans = int(np.sum(active[1:] & ~active[:-1]))
    dur = len(x) / SR
    span = np.where(active)[0]
    pause_frac = float(1 - active[span[0]:span[-1] + 1].mean()) if len(span) > 2 else 0.0
    # breath: HF noise share on voiced-ish loud frames vs harmonic frames
    hf = power[:, (freqs > 4000) & (freqs < 7500)].sum(1)
    tot = power.sum(1) + 1e-12
    hf_share = float(np.median((hf / tot)[loud])) if loud.any() else 0.0
    # spectral tilt loud frames
    lo_e = power[:, (freqs > 100) & (freqs < 500)].sum(1)
    hi_e = power[:, (freqs > 2000) & (freqs < 6000)].sum(1)
    tilt = float(np.median(np.log((hi_e + 1e-12) / (lo_e + 1e-12))[loud])) if loud.any() else 0.0
    return [m1[0], m1[1], m2[0], m2[1], modshare(3, 8), modshare(8, 16),
            trans / max(dur, 0.1), pause_frac, hf_share, tilt]  # 10

def decay_feats(x):
    """Pluck vs strike: per-band decay tau, HF-vs-LF tau ratio, attack noise,
    centroid fall after onset, exponential-decay fit quality."""
    spec, freqs = spec_frames(x, n=1024, hop=256)
    power = spec ** 2
    bands = [(80, 300), (300, 1000), (1000, 3000), (3000, 7500)]
    taus, band_envs = [], []
    for a, b in bands:
        m = (freqs >= a) & (freqs < b)
        be = np.sqrt(power[:, m].mean(1) + 1e-12)
        band_envs.append(be)
        pk = int(np.argmax(be)); act = be > 0.12 * be[pk]
        post = np.arange(pk, len(be))[act[pk:]]
        if len(post) >= 5:
            slope = np.polyfit(post * 0.016, np.log(be[post] + 1e-9), 1)[0]
            taus.append(float(np.clip(-1 / slope, 0.02, 10.0)) if slope < -0.05 else 10.0)
        else:
            taus.append(10.0)
    taus = np.array(taus)
    env = band_envs[1] + band_envs[2]
    pk = int(np.argmax(env))
    # attack: frames 10%->peak; HF share in first 3 frames after attack start
    pre = np.where(env[:pk + 1] > 0.1 * env[pk])[0]
    start = int(pre[0]) if len(pre) else pk
    attack_frames = pk - start
    hf_share_attack = float(np.median((band_envs[3][start:start + 3] /
                                       (env[start:start + 3] + 1e-12)))) if start < len(env) else 0.0
    # centroid trajectory slope (log centroid vs time, active)
    tot = power.sum(1) + 1e-12
    cent = (power * freqs).sum(1) / tot
    act = env > 0.15 * env[pk]
    if act.sum() >= 6:
        t = np.arange(len(env))[act] * 0.016
        cent_slope = float(np.polyfit(t, np.log(cent[act] + 1), 1)[0])
        # exponential fit R2 of log env after peak
        post = np.arange(pk, len(env))[act[pk:]]
        if len(post) >= 6:
            yy = np.log(env[post] + 1e-9); tt = post * 0.016
            cf = np.polyfit(tt, yy, 1); pred = np.polyval(cf, tt)
            ss = 1 - np.sum((yy - pred) ** 2) / (np.sum((yy - yy.mean()) ** 2) + 1e-12)
            decay_r2 = float(np.clip(ss, -1, 1))
        else:
            decay_r2 = 0.0
    else:
        cent_slope, decay_r2 = 0.0, 0.0
    return list(np.log(taus)) + [float(np.log(taus[3] / taus[0])),
            float(np.log(taus[2] / taus[1])), float(taus.std() / (taus.mean() + 1e-9)),
            attack_frames * 0.016, hf_share_attack, cent_slope, decay_r2]  # 11

def new_feats(x):
    f0, harm, env = f0_track(x)
    g1 = harmonic_feats(x, f0, harm, env)
    g2 = vocal_feats(x, f0, harm, env)
    g3 = decay_feats(x)
    return np.array(g1 + g2 + g3), (len(g1), len(g2), len(g3))

def load_records():
    chosen, rejected = d.screen_and_select()
    acq = json.loads((HERE / "dev-acquisition.json").read_text())
    chosen_ids = {r["clip_id"] for r in chosen}
    reserve = []
    for r in acq["records"]:
        if r["clip_id"] in chosen_ids: continue
        x = d.decode(HERE / "dev-audio" / f"{r['clip_id']}.wav")
        dur = len(x) / SR
        rms_db = 20 * math.log10(np.sqrt((x ** 2).mean()) + 1e-12)
        if 0.3 <= dur <= 30.5 and rms_db >= -55 and float((np.abs(x) >= 0.999).mean()) <= 0.05:
            reserve.append(r)
    return chosen, reserve

def feats_for(recs):
    cache = HERE / "dev-iter-features.npz"
    data = {}
    if cache.exists():
        z = np.load(cache, allow_pickle=True)
        data = {k: z[k] for k in z.files}
    out_base, out_new = [], []
    for r in recs:
        cid = str(r["clip_id"])
        if cid in data:
            out_base.append(data[cid][:44]); out_new.append(data[cid][44:])
            continue
        x = d.decode(HERE / "dev-audio" / f"{cid}.wav")
        fb, _ = d.production_feat(x)
        fn, _ = new_feats(x)
        assert np.all(np.isfinite(fb)) and np.all(np.isfinite(fn)), cid
        data[cid] = np.concatenate([fb, fn])
        out_base.append(fb); out_new.append(fn)
    np.savez(cache, **data)
    return np.array(out_base), np.array(out_new)

def crossfit(X, y, classes, fold, l2=10.0):
    P = np.zeros((len(y), len(classes)))
    for k in sorted(set(fold)):
        tr, te = fold != k, fold == k
        m = d.LogReg(l2=l2).fit(X[tr], y[tr], classes)
        P[te] = m.predict_proba(X[te])
    return P

def score(Pa, Pb, actions, bodies, cells):
    pa = np.array(ACTIONS)[Pa.argmax(1)]; pb = np.array(BODIES)[Pb.argmax(1)]
    def macro(pred, truth, classes):
        per = {c: float((pred[truth == c] == c).mean()) for c in classes}
        return float(np.mean(list(per.values()))), per
    am, ap = macro(pa, actions, ACTIONS); bm, bp = macro(pb, bodies, BODIES)
    joint = (pa == actions) & (pb == bodies)
    return {"action_macro": am, "action_per_class": ap, "body_macro": bm,
            "body_per_class": bp, "joint": float(joint.mean()),
            "per_cell_joint": {c: float(joint[cells == c].mean()) for c in sorted(set(cells))},
            "unknown_action": float((Pa.max(1) < 0.40).mean()),
            "unknown_body": float((Pb.max(1) < 0.40).mean()),
            "confusion_action": {t: dict(collections.Counter(pa[actions == t])) for t in ACTIONS},
            "confusion_body": {t: dict(collections.Counter(pb[bodies == t])) for t in BODIES}}

def main():
    chosen, reserve = load_records()
    print("dev", len(chosen), "reserve screened", len(reserve),
          dict(collections.Counter(r["cell"] for r in reserve)))
    Xb, Xn = feats_for(chosen)
    Rb, Rn = feats_for(reserve)
    print("base dim", Xb.shape, "new dim", Xn.shape)
    actions = np.array([r["action"] for r in chosen]); bodies = np.array([r["body"] for r in chosen])
    cells = np.array([r["cell"] for r in chosen])
    ra = np.array([r["action"] for r in reserve]); rb = np.array([r["body"] for r in reserve])
    rc = np.array([r["cell"] for r in reserve])
    # original fold
    fold0 = np.zeros(len(chosen), dtype=int)
    for c in sorted(set(cells)):
        for j, i in enumerate(np.where(cells == c)[0]): fold0[i] = j % 5
    G = {"G1_harmonic": Xn[:, :13], "G2_vocal": Xn[:, 13:23], "G3_decay": Xn[:, 23:]}
    variants = {"base": Xb, "base+G1": np.hstack([Xb, G["G1_harmonic"]]),
                "base+G2": np.hstack([Xb, G["G2_vocal"]]),
                "base+G3": np.hstack([Xb, G["G3_decay"]]),
                "base+all": np.hstack([Xb, Xn]), "new_only": Xn}
    Rvariants = {"base": Rb, "base+G1": np.hstack([Rb, Rn[:, :13]]),
                 "base+G2": np.hstack([Rb, Rn[:, 13:23]]),
                 "base+G3": np.hstack([Rb, Rn[:, 23:]]),
                 "base+all": np.hstack([Rb, Rn]), "new_only": Rn}
    out = {"n_dev": len(chosen), "n_reserve": len(reserve), "variants": {}}
    for name, X in variants.items():
        Pa = crossfit(X, actions, ACTIONS, fold0); Pb = crossfit(X, bodies, BODIES, fold0)
        s = score(Pa, Pb, actions, bodies, cells)
        # repeated shuffled folds (20 seeds)
        rep = []
        for seed in range(20):
            rng = np.random.default_rng(seed)
            fold = np.zeros(len(chosen), dtype=int)
            for c in sorted(set(cells)):
                idx = np.where(cells == c)[0]; rng.shuffle(idx)
                for j, i in enumerate(idx): fold[i] = j % 5
            pa_ = crossfit(X, actions, ACTIONS, fold); pb_ = crossfit(X, bodies, BODIES, fold)
            ss = score(pa_, pb_, actions, bodies, cells)
            rep.append([ss["action_macro"], ss["body_macro"], ss["joint"],
                        ss["action_per_class"]["pluck"], ss["body_per_class"]["string"],
                        ss["body_per_class"]["vocal-tract"]])
        rep = np.array(rep)
        # reserve held-out: train all dev-60
        ma = d.LogReg().fit(X, actions, ACTIONS); mb = d.LogReg().fit(X, bodies, BODIES)
        rs = score(ma.predict_proba(Rvariants[name]), mb.predict_proba(Rvariants[name]), ra, rb, rc)
        out["variants"][name] = {
            "fold0": s,
            "repeated_folds_mean": rep.mean(0).tolist(),
            "repeated_folds_std": rep.std(0).tolist(),
            "reserve_heldout": rs}
        print(f"{name:9s} fold0 act {s['action_macro']:.3f} body {s['body_macro']:.3f} joint {s['joint']:.3f} "
              f"pluck {s['action_per_class']['pluck']:.2f} string {s['body_per_class']['string']:.2f} "
              f"vtract {s['body_per_class']['vocal-tract']:.2f} | rep joint {rep[:,2].mean():.3f}±{rep[:,2].std():.3f} "
              f"pluck {rep[:,3].mean():.2f} string {rep[:,4].mean():.2f} vtract {rep[:,5].mean():.2f} | "
              f"reserve act {rs['action_macro']:.3f} body {rs['body_macro']:.3f} joint {rs['joint']:.3f} "
              f"pluck {rs['action_per_class']['pluck']:.2f} string {rs['body_per_class']['string']:.2f} "
              f"vtract {rs['body_per_class']['vocal-tract']:.2f}")
    # label-shuffle falsifier on base+all
    rng = np.random.default_rng(99)
    sh_a, sh_b = actions.copy(), bodies.copy(); rng.shuffle(sh_a); rng.shuffle(sh_b)
    X = variants["base+all"]
    ss = score(crossfit(X, sh_a, ACTIONS, fold0), crossfit(X, sh_b, BODIES, fold0),
               sh_a, sh_b, cells)
    out["label_shuffle_base_all"] = {k: ss[k] for k in ["action_macro", "body_macro", "joint"]}
    print("label-shuffle", out["label_shuffle_base_all"])
    # L2 sensitivity base+all fold0
    out["l2_sensitivity"] = {}
    for l2 in [3.0, 30.0]:
        ss = score(crossfit(X, actions, ACTIONS, fold0, l2), crossfit(X, bodies, BODIES, fold0, l2),
                   actions, bodies, cells)
        out["l2_sensitivity"][str(l2)] = {k: ss[k] for k in ["action_macro", "body_macro", "joint"]}
        print("L2", l2, out["l2_sensitivity"][str(l2)])
    # leave-one-family-out for pluck/vocal cells (family falsifier)
    fams = np.array([r["family"] for r in chosen])
    lofo = {}
    for fam in sorted(set(fams)):
        te = fams == fam
        if te.sum() < 3 or len(set(cells[te])) > 1: continue
        ma = d.LogReg().fit(X[~te], actions[~te], ACTIONS)
        mb = d.LogReg().fit(X[~te], bodies[~te], BODIES)
        pa = np.array(ACTIONS)[ma.predict_proba(X[te]).argmax(1)]
        pb = np.array(BODIES)[mb.predict_proba(X[te]).argmax(1)]
        lofo[fam] = {"n": int(te.sum()), "cell": cells[te][0],
                     "action_acc": float((pa == actions[te]).mean()),
                     "body_acc": float((pb == bodies[te]).mean())}
    out["leave_one_family_out_base_all"] = lofo
    print("LOFO", json.dumps(lofo))
    (HERE / "dev-iter-results.json").write_text(json.dumps(out, indent=1) + "\n")

if __name__ == "__main__":
    main()
