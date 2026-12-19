#!/usr/bin/env python3
"""Ecological production v6.1 DEV proof (shadow). Dev material only.
No sealed exam, no seed, no ear, no gate entry. Truth = Tier-A metadata
labels (two-annotator truth NOT ESTABLISHED). Cross-fitted 5-fold by cell.
Heads: action (5) + body (5) separate, production features.
Baseline: log-mel DCT + same logistic head. UNKNOWN abstain maxprob<0.40
(predeclared here before first run)."""
import collections, json, math, pathlib, subprocess
import numpy as np
HERE = pathlib.Path(__file__).parent
SR = 16000

def decode(path):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1",
                          "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, timeout=120)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.decode()[:200])
    return np.frombuffer(out.stdout, dtype=np.float32).astype(np.float64)

def frames(x, n=512, hop=256):
    if len(x) < n: x = np.pad(x, (0, n - len(x)))
    idx = np.arange(0, len(x) - n + 1, hop)
    return x[idx[:, None] + np.arange(n)[None, :]] * np.hanning(n)

def mel_filterbank(nfilt=26, nfft=512):
    lo, hi = 2595 * math.log10(1 + 50 / 700), 2595 * math.log10(1 + 8000 / 700)
    pts = 700 * (10 ** (np.linspace(lo, hi, nfilt + 2) / 2595) - 1)
    bins = np.floor((nfft + 1) * pts / SR).astype(int)
    fb = np.zeros((nfilt, nfft // 2 + 1))
    for i in range(nfilt):
        for j in range(bins[i], bins[i + 1]):
            if bins[i + 1] > bins[i]: fb[i, j] = (j - bins[i]) / (bins[i + 1] - bins[i])
        for j in range(bins[i + 1], bins[i + 2]):
            if bins[i + 2] > bins[i + 1]: fb[i, j] = (bins[i + 2] - j) / (bins[i + 2] - bins[i + 1])
    return fb
FB = mel_filterbank()

def logmel(x):
    fr = frames(x); spec = np.abs(np.fft.rfft(fr, axis=1)) ** 2
    lm = np.log(spec @ FB.T + 1e-10)
    return lm

def baseline_feat(x):
    lm = logmel(x)
    # DCT-II over mel axis, 13 coeffs, mean+std
    n = lm.shape[1]; k = np.arange(13)[:, None]; nn = np.arange(n)[None, :]
    dct = np.cos(math.pi * k * (2 * nn + 1) / (2 * n))
    c = lm @ dct.T
    return np.concatenate([c.mean(0), c.std(0), lm.mean(0), lm.std(0)])

def production_feat(x):
    fr = frames(x); spec = np.abs(np.fft.rfft(fr, axis=1))
    power = spec ** 2; freqs = np.fft.rfftfreq(512, 1 / SR)
    tot = power.sum(1) + 1e-12
    cent = (power * freqs).sum(1) / tot
    flat = np.exp(np.log(power + 1e-12).mean(1)) / (power.mean(1) + 1e-12)
    cum = np.cumsum(power, axis=1) / tot[:, None]
    roll = freqs[np.argmax(cum >= 0.85, axis=1)]
    bands = [(50, 125), (125, 250), (250, 500), (500, 1000), (1000, 2000),
             (2000, 4000), (4000, 6000), (6000, 8000)]
    band_e = []
    for a, b in bands:
        m = (freqs >= a) & (freqs < b)
        band_e.append(np.log(power[:, m].sum(1) / tot + 1e-9))
    band_e = np.array(band_e).T
    # envelope (hop 16ms)
    env = np.sqrt((fr ** 2).mean(1) + 1e-12)
    logenv = np.log(env + 1e-9)
    peak_i = int(np.argmax(env)); peak = env[peak_i]
    active = env > 0.1 * peak
    # attack: time from 10% to peak before peak_i
    pre = np.where(active[:peak_i + 1])[0]
    attack = (peak_i - pre[0]) * 0.016 if len(pre) else 0.0
    # decay slope after peak (log env per sec, active frames)
    post = np.arange(peak_i, len(env))[active[peak_i:]]
    if len(post) >= 4:
        slope = np.polyfit(post * 0.016, logenv[post], 1)[0]
    else:
        slope = 0.0
    decay_tau = float(np.clip(-1.0 / slope, 0.01, 10.0)) if slope < -0.05 else 10.0
    # onsets: spectral flux peaks
    flux = np.maximum(np.diff(np.log(spec + 1e-9), axis=0), 0).sum(1)
    thr = flux.mean() + 1.5 * flux.std()
    onsets = int(np.sum((flux[1:-1] > thr) & (flux[1:-1] >= flux[:-2]) & (flux[1:-1] >= flux[2:]))) if len(flux) > 2 else 0
    dur = len(x) / SR
    # harmonicity / f0 via autocorrelation on loudest 20 frames
    order = np.argsort(env)[-20:]
    f0s, harm = [], []
    for i in order:
        seg = fr[i] - fr[i].mean()
        ac = np.correlate(seg, seg, "full")[len(seg) - 1:]
        if ac[0] <= 0: continue
        ac = ac / ac[0]
        lo, hi = int(SR / 1000), int(SR / 50)
        lag = lo + int(np.argmax(ac[lo:hi]))
        harm.append(ac[lag]); f0s.append(SR / lag)
    harm = np.array(harm) if harm else np.array([0.0])
    f0s = np.array(f0s) if f0s else np.array([0.0])
    voiced = harm > 0.5
    # modulation spectrum of log envelope (0.5-20 Hz)
    le = logenv - logenv.mean()
    mod = np.abs(np.fft.rfft(le * np.hanning(len(le)))) ** 2
    mfreq = np.fft.rfftfreq(len(le), 0.016)
    mod_bands = []
    for a, b in [(0.5, 2), (2, 4), (4, 8), (8, 16), (16, 31)]:
        m = (mfreq >= a) & (mfreq < b)
        mod_bands.append(np.log(mod[m].sum() / (mod.sum() + 1e-12) + 1e-9))
    zcr = (np.abs(np.diff(np.sign(fr), axis=1)) > 0).mean(1)
    crest = peak / (np.sqrt((x ** 2).mean()) + 1e-12)
    feats = [
        np.log(dur), active.mean(), attack, slope, math.log(decay_tau),
        onsets / max(dur, 0.1), crest, env.std() / (env.mean() + 1e-12),
        np.log(cent.mean() + 1), cent.std() / (cent.mean() + 1), flat.mean(), flat.std(),
        np.log(roll.mean() + 1), zcr.mean(), zcr.std(),
        harm.mean(), harm.max(), voiced.mean(),
        np.log(np.median(f0s[voiced]) + 1) if voiced.any() else 0.0,
        (np.std(np.log(f0s[voiced] + 1)) if voiced.sum() > 2 else 0.0),
        peak_i / max(len(env), 1),
    ]
    feats += list(band_e.mean(0)) + list(band_e.std(0))
    feats += mod_bands
    # cross-band envelope correlation (common fate)
    be = np.log(np.exp(band_e) * tot[:, None] + 1e-12)
    if be.shape[0] > 4:
        cc = np.corrcoef(be.T); iu = np.triu_indices(8, 1)
        feats += [np.nanmean(cc[iu]), np.nanstd(cc[iu])]
    else:
        feats += [0.0, 0.0]
    return np.array(feats, dtype=np.float64), decay_tau

class LogReg:
    def __init__(self, l2=10.0, iters=600, lr=0.5):
        self.l2, self.iters, self.lr = l2, iters, lr
    def fit(self, X, y, classes):
        self.classes = classes
        self.mu, self.sd = X.mean(0), X.std(0) + 1e-9
        Z = np.hstack([(X - self.mu) / self.sd, np.ones((len(X), 1))])
        Y = np.zeros((len(X), len(classes)))
        for i, c in enumerate(classes): Y[y == c, i] = 1
        W = np.zeros((Z.shape[1], len(classes)))
        for _ in range(self.iters):
            P = np.exp(Z @ W - (Z @ W).max(1, keepdims=True)); P /= P.sum(1, keepdims=True)
            G = Z.T @ (P - Y) / len(X) + self.l2 / len(X) * np.vstack([W[:-1], np.zeros((1, len(classes)))])
            W -= self.lr * G
        self.W = W; return self
    def predict_proba(self, X):
        Z = np.hstack([(X - self.mu) / self.sd, np.ones((len(X), 1))])
        P = np.exp(Z @ self.W - (Z @ self.W).max(1, keepdims=True)); return P / P.sum(1, keepdims=True)

def screen_and_select():
    acq = json.loads((HERE / "dev-acquisition.json").read_text())
    by_cell = collections.defaultdict(list)
    for r in acq["records"]: by_cell[r["cell"]].append(r)
    chosen, rejected = [], []
    for cell, recs in sorted(by_cell.items()):
        recs.sort(key=lambda r: r["rank"])
        kept = []
        for r in recs:
            try:
                x = decode(HERE / "dev-audio" / f"{r['clip_id']}.wav")
            except Exception as e:
                rejected.append({**r, "reason": f"decode {e}"}); continue
            dur = len(x) / SR; rms_db = 20 * math.log10(np.sqrt((x ** 2).mean()) + 1e-12)
            clip_frac = float((np.abs(x) >= 0.999).mean())
            r = {**r, "duration_s": round(dur, 3), "rms_dbfs": round(rms_db, 2),
                 "clip_frac": round(clip_frac, 5)}
            if not (0.3 <= dur <= 30.5): rejected.append({**r, "reason": "duration"}); continue
            if rms_db < -55: rejected.append({**r, "reason": "too quiet"}); continue
            if clip_frac > 0.05: rejected.append({**r, "reason": "clipping"}); continue
            kept.append(r)
            if len(kept) == 10: break
        chosen += kept
        print(cell, "kept", len(kept), "families", dict(collections.Counter(k["family"] for k in kept)))
    return chosen, rejected

def evaluate(chosen):
    Xp, Xb, decays = [], [], []
    for r in chosen:
        x = decode(HERE / "dev-audio" / f"{r['clip_id']}.wav")
        f, tau = production_feat(x); Xp.append(f); decays.append(tau); Xb.append(baseline_feat(x))
    Xp, Xb = np.array(Xp), np.array(Xb)
    cells = np.array([r["cell"] for r in chosen])
    actions = np.array([r["action"] for r in chosen]); bodies = np.array([r["body"] for r in chosen])
    ACTIONS = ["strike", "pluck", "blow", "vocalize", "liquid-event"]
    BODIES = ["metal", "membrane", "string", "vocal-tract", "liquid"]
    # 5 folds stratified by cell, deterministic order as selected
    fold = np.zeros(len(chosen), dtype=int)
    for c in sorted(set(cells)):
        idx = np.where(cells == c)[0]
        for j, i in enumerate(idx): fold[i] = j % 5
    def crossfit(X, y, classes):
        P = np.zeros((len(y), len(classes)))
        for k in range(5):
            tr, te = fold != k, fold == k
            m = LogReg().fit(X[tr], y[tr], classes)
            P[te] = m.predict_proba(X[te])
        return P
    res = {}
    for name, X in [("production", Xp), ("logmel_baseline", Xb)]:
        Pa = crossfit(X, actions, ACTIONS); Pb = crossfit(X, bodies, BODIES)
        pa = np.array(ACTIONS)[Pa.argmax(1)]; pb = np.array(BODIES)[Pb.argmax(1)]
        res[name] = {"Pa": Pa, "Pb": Pb, "pa": pa, "pb": pb}
    # cell classifier + lookup comparator (seen joint only)
    cell_list = sorted(set(cells))
    Pc = crossfit(Xp, cells, cell_list)
    lookup = {r["cell"]: (r["action"], r["body"]) for r in chosen}
    comp_joint = np.array([lookup[cell_list[i]] == (actions[j], bodies[j])
                           for j, i in enumerate(Pc.argmax(1))])
    def metrics(pa, pb, Pa, Pb):
        def per_class(pred, truth, classes):
            return {c: float((pred[truth == c] == c).mean()) if (truth == c).any() else None
                    for c in classes}
        ac, bc = per_class(pa, actions, ACTIONS), per_class(pb, bodies, BODIES)
        joint = (pa == actions) & (pb == bodies)
        unk_a = Pa.max(1) < 0.40; unk_b = Pb.max(1) < 0.40
        def tercile(P, pred, truth):
            conf = P.max(1); order = np.argsort(conf); n = len(conf)
            lo, hi = order[:n // 3], order[-n // 3:]
            return {"bottom": float((pred[lo] == truth[lo]).mean()),
                    "top": float((pred[hi] == truth[hi]).mean())}
        return {"action_macro": float(np.mean(list(ac.values()))), "action_per_class": ac,
                "body_macro": float(np.mean(list(bc.values()))), "body_per_class": bc,
                "joint": float(joint.mean()),
                "per_cell_joint": {c: float(joint[cells == c].mean()) for c in cell_list},
                "unknown_rate_action": float(unk_a.mean()), "unknown_rate_body": float(unk_b.mean()),
                "confidence_tercile_action": tercile(Pa, pa, actions),
                "confidence_tercile_body": tercile(Pb, pb, bodies),
                "confusion_action": {t: dict(collections.Counter(pa[actions == t])) for t in ACTIONS},
                "confusion_body": {t: dict(collections.Counter(pb[bodies == t])) for t in BODIES}}
    out = {name: metrics(r["pa"], r["pb"], r["Pa"], r["Pb"]) for name, r in res.items()}
    out["cell_lookup_comparator_joint_seen"] = float(comp_joint.mean())
    out["decay_tau_s_median_by_cell"] = {c: float(np.median(np.array(decays)[cells == c])) for c in cell_list}
    out["n"] = len(chosen)
    out["predictions"] = [{**{k: r[k] for k in ["clip_id", "cell", "family", "action", "body", "duration_s"]},
                           "pred_action": res["production"]["pa"][i],
                           "pred_body": res["production"]["pb"][i],
                           "conf_action": round(float(res["production"]["Pa"][i].max()), 4),
                           "conf_body": round(float(res["production"]["Pb"][i].max()), 4)}
                          for i, r in enumerate(chosen)]
    return out

if __name__ == "__main__":
    chosen, rejected = screen_and_select()
    print("chosen", len(chosen), "rejected-screened", len(rejected))
    for r in rejected: print("REJECT", r["cell"], r["clip_id"], r["reason"])
    result = evaluate(chosen)
    result["rejected"] = [{k: r.get(k) for k in ["clip_id", "cell", "family", "reason", "duration_s", "rms_dbfs"]} for r in rejected]
    result["chosen_families"] = {c: dict(collections.Counter(r["family"] for r in chosen if r["cell"] == c))
                                 for c in sorted({r["cell"] for r in chosen})}
    (HERE / "dev-results.json").write_text(json.dumps(result, indent=1) + "\n")
    for name in ["production", "logmel_baseline"]:
        m = result[name]
        print(name, "action_macro", round(m["action_macro"], 3), "body_macro", round(m["body_macro"], 3),
              "joint", round(m["joint"], 3), "per_cell", {k: round(v, 2) for k, v in m["per_cell_joint"].items()})
    print("comparator joint", result["cell_lookup_comparator_joint_seen"])
