"""Stage datasets. 0a: generator A only. 0b: perturbed parameters,
alternate-synthesis mismatch fraction, channel strata (reverb/EQ/
lowpass/gain/mu-law/MP3/AAC), generated after freeze with a seed
derived from the freeze hash. Layout is identical so bars compare
like with like; mix proportions are pre-registered here."""
import numpy as np
from . import generator as G
from .ministries import SR

CHANNELS_0B = [None, None, None, 'reverb', 'eq', 'lowpass', 'mulaw',
               'gain_up', 'gain_down', 'mp3', 'aac', 'reverb']


def build_dataset(stage, seed):
    """Returns list of dicts {x, gt, family, sr}. stage in {0a,0b}."""
    rng = np.random.default_rng(seed)
    mismatch = stage == '0b'
    perturb = 1.0 if mismatch else 0.0
    clips = []
    def add(x, gt, sr=SR):
        gt = dict(gt); gt['stage'] = stage
        clips.append(dict(x=x, gt=gt, sr=sr))
    # mix: count strata 0..4 x 64
    for count in range(5):
        for k in range(64):
            hard = k >= 48
            alt = mismatch and (k % 20 < 7)
            channel = CHANNELS_0B[k % len(CHANNELS_0B)] if mismatch else None
            if channel in ('gain_up', 'gain_down'):
                # gain invariance needs headroom: generate then scale in
                # channel step of scene_mix (peak finalize after channel
                # would undo gain, so apply gain post-hoc below)
                x, gt = G.scene_mix(rng, count, alt=alt, perturb=perturb,
                                    channel=None, hard=hard)
                x = x * (4.0 if channel == 'gain_up' else 0.25)
                gt['channel'] = channel
            else:
                x, gt = G.scene_mix(rng, count, alt=alt, perturb=perturb,
                                    channel=channel, hard=hard)
            add(x, gt)
    # no-target backgrounds x16 each (8 s)
    for kind in ['silence', 'rain', 'wash', 'babble', 'pad_bg']:
        for k in range(32):
            x, gt = G.scene_notarget(rng, kind, alt=mismatch and k%3==0, perturb=perturb)
            add(x, gt)
    # crossings: 50 distinct, 40 identical, 10 duplicate
    for kind, n in [('distinct', 50), ('identical', 40), ('duplicate', 10)]:
        for k in range(n):
            x, gt = G.scene_crossing(rng, kind, alt=mismatch and k%3==0, perturb=perturb)
            add(x, gt)
    # buried second + coda controls
    for level in [-6, -12]:
        for k in range(50):
            x, gt = G.scene_buried(rng, level, alt=mismatch and k % 3 == 0,
                                   perturb=perturb)
            add(x, gt)
    for k in range(100):
        x, gt = G.scene_buried(rng, 0, alt=mismatch and k % 3 == 0,
                               perturb=perturb, control=True)
        add(x, gt)
    # SNR strata
    for snr in [6, 10, 15]:
        for k in range(40):
            x, gt = G.scene_snr(rng, snr, alt=mismatch and k % 3 == 0,
                                perturb=perturb)
            add(x, gt)
    # linguistics: synthetic continua + mismatch speech mixes
    for k in range(40):
        x, gt = G.scene_linguistics(rng, mismatch=False, perturb=perturb)
        gt['ling_family'] = 'synthetic'
        add(x, gt)
    for k in range(40):
        x, gt = G.scene_linguistics(rng, mismatch=True, perturb=perturb)
        gt['ling_family'] = 'mismatch_alt_synthesis'
        add(x, gt)
    # transformation pairs (same seed per pair -> same vowels/timing)
    pair_id = 0
    for kind in ['f0_up', 'f0_down', 'formant_08', 'formant_125']:
        for k in range(10):
            pair_seed = int(rng.integers(1 << 30))
            xb, gtb = G.scene_transform(np.random.default_rng(pair_seed),
                                        'base', perturb=perturb)
            xv, gtv = G.scene_transform(np.random.default_rng(pair_seed),
                                        kind, perturb=perturb)
            gtb['pair_id'] = pair_id; gtv['pair_id'] = pair_id
            add(xb, gtb); add(xv, gtv)
            pair_id += 1
    # sham / falsifier suite
    sham_kinds = ['time_reverse', 'phase_scramble', 'shuffle_slices',
                  'swell', 'single_harmonic', 'octave_pair', 'clipping_dc',
                  'mono_cancel', 'gain_up', 'gain_down', 'codec_mp3',
                  'reverb']
    sham_pair = 0
    for kind in sham_kinds:
        for k in range(16):
            if kind in ('swell', 'single_harmonic', 'octave_pair'):
                x, gt = G.scene_special(rng, kind)
            else:
                x, gt = G.scene_mix(rng, 2, alt=False, perturb=perturb)
                if kind in ('time_reverse', 'clipping_dc', 'gain_up',
                            'gain_down', 'codec_mp3', 'reverb'):
                    # paired reference: invariance/preservation is the
                    # measurand (card S8), not absolute count accuracy
                    gt_ref = dict(gt); gt_ref['family'] = 'sham'
                    gt_ref['sham'] = 'ref_' + kind
                    gt_ref['sham_pair'] = sham_pair
                    add(x.copy(), gt_ref)
                    gt = dict(gt); gt['sham_pair'] = sham_pair
                    sham_pair += 1
                gt = dict(gt); gt['family'] = 'sham_base'
                if kind == 'time_reverse':
                    x = x[::-1].copy()
                    gt['events'] = [dict(e, t=gt['dur'] - e['t'])
                                    for e in gt['events']]
                elif kind == 'phase_scramble':
                    spec = np.fft.rfft(x)
                    ph = rng.uniform(0, 2 * np.pi, len(spec))
                    x = np.fft.irfft(np.abs(spec) * np.exp(1j * ph), len(x))
                elif kind == 'shuffle_slices':
                    n = (len(x) // 500) * 500
                    chunks = x[:n].reshape(-1, 500)
                    x = np.concatenate([chunks[rng.permutation(len(chunks))].ravel(),
                                        x[n:]])
                elif kind == 'clipping_dc':
                    x = np.clip(x * 2.2, -0.7, 0.7) + 0.08
                elif kind == 'mono_cancel':
                    x = np.stack([x, -x], axis=1)
                elif kind == 'gain_up':
                    x = x * 4.0
                elif kind == 'gain_down':
                    x = x * 0.25
                elif kind == 'codec_mp3':
                    x = G.apply_channel(x, rng, 'mp3')
                elif kind == 'reverb':
                    x = G.apply_channel(x, rng, 'reverb')
            gt = dict(gt); gt['sham'] = kind
            if gt['family'] not in ('special',):
                gt['family'] = 'sham'
            add(x, gt)
    return clips


LAYOUT = dict(mix_per_count=64, notarget_per_family=32, crossing_distinct=50,
              crossing_identical=40, crossing_duplicate=10,
              buried_per_level=50, coda=100, snr_per_stratum=40,
              linguistics_synthetic=40, linguistics_mismatch=40,
              transform_pairs=40, sham_per_kind=16, sham_kinds=12)
