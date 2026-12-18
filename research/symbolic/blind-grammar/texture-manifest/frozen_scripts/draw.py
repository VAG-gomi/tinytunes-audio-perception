#!/usr/bin/env python3
"""Frozen exact draw algorithm (v6, X1/X3). Pure functions; main() refuses.

X1 exchangeability: uploaders are ordered by a seed rank of the
CANONICAL uploader identity alone (uniform, independent of how many
clips that uploader has -- never best-clip rank, which sorts by
uploader size). At each uploader the legal options (A/B/calibration/
unused, contribution 1..2) are tried in a per-uploader seeded random
order, and the first option that keeps an exact completion feasible
(suffix DP over (A,B,calibration) counts) is taken: a legal partition
is found iff one exists, with no systematic preference for A, for
larger contributions, or for occasional/prolific uploaders. After the
partition is complete, a seeded post-partition coin (independent hash
domain) swaps the A and B labels wholesale, so A and B are
exchangeable ex ante: uploader size cannot sort occasional uploaders
into A and prolific ones into B (v5 measured A inclusion 0.76 vs 0.01
by size; v6 synthetic probe must show A~B within each size class).
Cap 2/uploader/set => >=10 distinct uploaders per 20-clip set;
calibration 1 from a further distinct uploader; minima 41 cap-2
clips / 21 uploaders per stratum.

Canonical identity (X1): clip and uploader keys are NFC + strip +
zero-width removal + casefold everywhere (draw, allocation, burned
screen, hash). Alice/alice and NFC/NFD variants are ONE uploader;
canonical-duplicate clip_ids raise.

Seed entropy (X3): format is not entropy. The seed must be GENERATED
by the pinned procedure and shown to the owner (seed_from_entropy_
bytes / manifest seed_procedure_X3): 16 CSPRNG bytes
(secrets.token_bytes(16), 128 bits) rendered as 32 hex chars, or 8
words drawn by CSPRNG/dice from a >=7776-word list (~103 bits).
Owner-invented seeds are not the procedure. validate_seed rejects
weak material mechanically: repeated characters/substrings,
common-password/common-word class, sequences, keyboard walks, low
distinct-symbol count, repeated words. Int/favourite seeds raise.
Infeasible returns None = STOP before prediction, seed burned as
draw seed, attempt not consumed. Ear: first 3 A by texture-ear-v6.
Quarantine: same seed on pool minus quarantined, max 3 rounds.
"""
import collections
import hashlib
import re
import sys
import unicodedata

CAPS = {"A": 20, "B": 20, "calibration": 1}
MAX_PER_UPLOADER = 2
MIN_DISTINCT_UPLOADERS = {"A": 10, "B": 10, "calibration": 1}
_ZERO_WIDTH = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff"), None)
_COMMON = set("""
password passwd letmein qwerty admin welcome monkey dragon football
baseball iloveyou sunshine princess superman batman shadow master
killer hunter charlie thomas jordan michael michelle jessica pepper
ginger maggie computer internet samsung naruto secret summer winter
spring autumn orange banana apple strawberry chocolate coffee music
happy smile love correct horse battery staple the and you that was
for are with his they this have from one had word what were your
when there use each which she how their will other about out many
then them these two more write like see him has look day could come
did number sound most people over know water than call first who
may down side been now find any new work part take get place made
live where after back little only round man year came show every
good give our under name very through just form great think say
help low line turn cause much mean before move right boy old too
same tell does set three want air well also play small end put home
read hand large spell add even land here must big high such follow
act why ask men change went light kind off need house picture try
again animal point mother world near build self earth father head
stand own page should country found answer school grow study still
learn plant cover food sun four between state keep eye never last
let thought city tree cross farm hard start might story saw far sea
draw left late run while press close night real life few north open
seem together next white children begin got walk example ease paper
group always those both mark often letter until mile river car feet
care second book carry took science eat room friend began idea fish
mountain stop once base hear horse cut sure watch color face wood
main enough plain girl usual young ready above ever red list though
feel talk bird soon body dog family direct pose leave song measure
door product black short class wind question happen complete ship
area half rock order fire south problem piece told knew pass since
top whole king space heard best hour better true during hundred
five remember step early hold west ground interest reach fast verb
sing listen six table travel less morning ten simple several vowel
toward war lay against pattern slow center person money serve
appear road map rain rule govern pull cold notice voice unit power
town fine certain fly fall lead cry dark machine note wait plan
figure star box noun field rest able pound done beauty drive stood
contain front teach week final gave green quick develop ocean warm
free minute strong special mind behind clear tail produce fact
street inch multiply nothing course stay wheel full force blue
object decide surface deep moon island foot system busy test record
boat common gold possible plane dry wonder laugh thousand ago ran
check game shape hot miss brought heat snow tire bring yes distant
fill east paint language among grand ball yet wave drop heart
present heavy dance engine position arm wide sail material size
vary settle speak weight general ice matter circle pair include
divide felt perhaps pick sudden count square reason length art
subject region energy hunt probable bed brother egg ride cell
believe fraction forest sit race window store train sleep prove
lone leg exercise wall catch mount wish sky board joy sat written
wild instrument kept glass grass cow job edge sign visit past soft
fun bright gas weather month million bear finish hope flower
strange gone jump baby eight village meet root buy raise solve
metal whether push seven paragraph third shall held hair describe
cook floor either result burn hill safe cat century consider type
law bit coast copy phrase silent tall sand soil roll temperature
finger industry value fight lie beat excite natural view sense
capital chair danger fruit rich thick soldier process operate
practice separate difficult doctor please protect noon whose locate
ring character insect caught period indicate radio spoke atom human
history effect electric expect crop modern element hit student
corner party supply bone rail imagine provide agree thus tinytunes
texture blind exam freesound shariya kabir alpha bravo charlie
delta echo foxtrot golf hotel india juliet kilo lima mike november
oscar papa quebec romeo sierra tango uniform victor whiskey xray
yankee zulu
""".split())
_SEQUENCES = ("abcdefghijklmnopqrstuvwxyz", "0123456789",
              "qwertyuiop", "asdfghjkl", "zxcvbnm")


def identity_key(s):
    """Canonical identity: NFC, strip, zero-width removed, casefold."""
    if not isinstance(s, str):
        raise ValueError(f"identity must be str: {s!r}")
    return unicodedata.normalize("NFC", s).translate(_ZERO_WIDTH) \
        .strip().casefold()


def _weak_reason(seed):
    low = seed.casefold()
    compact = re.sub(r"[^a-z0-9]", "", low)
    if len(set(compact)) < 10:
        return "fewer than 10 distinct symbols"
    if re.search(r"(.)\1{3,}", compact):
        return "repeated character run"
    for period in range(1, 9):
        if len(compact) >= 2 * period and compact == (
                compact[:period]
                * (len(compact) // period + 1))[:len(compact)]:
            return "repeated substring pattern"
    for seq in _SEQUENCES:
        for i in range(len(seq) - 5):
            frag = seq[i:i + 6]
            if frag in compact or frag[::-1] in compact:
                return "sequence/keyboard walk"
    words = re.findall(r"[a-z]+", low) if re.search(r"[ -]", low) else []
    if any(w in _COMMON for w in words):
        return "common-password/common-word class"
    if len(words) >= 4 and len(words) != len(set(words)):
        return "repeated word"
    if any(c in compact for c in ("password", "letmein", "qwerty")):
        return "common-password class"
    return None


def validate_seed(seed):
    if not isinstance(seed, str):
        raise ValueError("seed must be str (int seeds forbidden)")
    if seed != seed.strip() \
            or seed != unicodedata.normalize("NFC", seed):
        raise ValueError("seed must be NFC with no surrounding space")
    token = re.fullmatch(r"[A-Za-z0-9_-]{24,}", seed)
    hex_token = re.fullmatch(r"[0-9a-f]{32,}", seed)
    words = re.fullmatch(r"[A-Za-z]{3,}([ -][A-Za-z]{3,}){7,}", seed)
    if not (token or words):
        raise ValueError(
            "seed format: >=24-char token (procedure: 32 hex from "
            "16 CSPRNG bytes) or >=8 words (CSPRNG/dice wordlist); "
            "favourite-number/short seeds are enumerable, forbidden")
    if token and not hex_token:
        classes = sum(bool(re.search(p, seed)) for p in
                      (r"[a-z]", r"[A-Z]", r"[0-9]", r"[_-]"))
        if classes < 3:
            raise ValueError("token seed needs >=3 character classes "
                             "(or 32+ lowercase hex from CSPRNG)")
    weak = _weak_reason(seed)
    if weak:
        raise ValueError(f"weak seed rejected ({weak}); seed must be "
                         "CSPRNG/dice-generated and shown to owner, "
                         "not owner-invented (X3)")
    if words:
        ws = re.findall(r"[A-Za-z]+", seed.casefold())
        if len(ws) < 8 or len(set(ws)) < 8:
            raise ValueError("word seed needs >=8 distinct words")
    return seed


def seed_from_entropy_bytes(raw):
    """Pinned rendering: exactly 16 CSPRNG bytes -> 32 hex (128 bits).

    Caller obtains raw via secrets.token_bytes(16) in the authorized
    seed ceremony and shows the rendered seed to the owner before
    commitment; this pure function never generates entropy itself.
    """
    if not isinstance(raw, (bytes, bytearray)) or len(raw) != 16:
        raise ValueError("seed entropy must be exactly 16 bytes")
    if len(set(raw)) < 8:
        raise ValueError("seed entropy bytes degenerate (repeated)")
    return validate_seed(bytes(raw).hex())


def _rank(seed, stratum, key, domain="texture-draw-v6"):
    return hashlib.sha256(
        f"{domain}:{seed}:{stratum}:{key}".encode()).hexdigest()


def _validate(clips):
    seen = set()
    out = []
    for clip_id, uploader in clips:
        if not isinstance(clip_id, str) or not identity_key(clip_id):
            raise ValueError(
                f"clip_id must be non-empty str: {clip_id!r}")
        if not isinstance(uploader, str) or not identity_key(uploader):
            raise ValueError(
                f"uploader must be non-empty str: {uploader!r}")
        ck = identity_key(clip_id)
        if ck in seen:
            raise ValueError(f"duplicate canonical clip_id: {clip_id!r}")
        seen.add(ck)
        out.append((clip_id, identity_key(uploader)))
    return out


def assign(seed, stratum, clips):
    """Exact A20/B20/calibration1 cap-2 partition or None (X1)."""
    seed = validate_seed(seed)
    clips = _validate(clips)
    by_uploader = collections.defaultdict(list)
    for clip_id, uploader_key in clips:
        by_uploader[uploader_key].append(clip_id)
    for ids in by_uploader.values():
        ids.sort(key=lambda c: _rank(
            seed, stratum, identity_key(c), "texture-clip-v6"))
    uploaders = sorted(by_uploader, key=lambda u: (
        _rank(seed, stratum, u, "texture-uploader-v6"), u))
    suffix = [None] * (len(uploaders) + 1)
    suffix[len(uploaders)] = {(0, 0, 0)}
    for i in range(len(uploaders) - 1, -1, -1):
        total = len(by_uploader[uploaders[i]])
        caps = list(range(1, min(MAX_PER_UPLOADER, total) + 1))
        states = set()
        for a, b, c in suffix[i + 1]:
            states.add((a, b, c))
            for k in caps:
                if a + k <= CAPS["A"]:
                    states.add((a + k, b, c))
                if b + k <= CAPS["B"]:
                    states.add((a, b + k, c))
            if c < CAPS["calibration"]:
                states.add((a, b, c + 1))
        suffix[i] = states
    goal = (CAPS["A"], CAPS["B"], CAPS["calibration"])
    if goal not in suffix[0]:
        return None
    chosen = {}
    filled = (0, 0, 0)
    for i, uploader in enumerate(uploaders):
        total = len(by_uploader[uploader])
        options = [(None, 0), ("calibration", 1)]
        for target in ("A", "B"):
            for k in range(1, min(MAX_PER_UPLOADER, total) + 1):
                options.append((target, k))
        options.sort(key=lambda ok: _rank(
            seed, stratum, f"{uploader}|{ok[0]}|{ok[1]}",
            "texture-option-v6"))
        a, b, c = filled
        for target, k in options:
            na, nb, nc = a, b, c
            if target == "A":
                na += k
            elif target == "B":
                nb += k
            elif target == "calibration":
                nc += 1
            if na > CAPS["A"] or nb > CAPS["B"] \
                    or nc > CAPS["calibration"]:
                continue
            need = (CAPS["A"] - na, CAPS["B"] - nb,
                    CAPS["calibration"] - nc)
            if need in suffix[i + 1]:
                if target is not None:
                    chosen[uploader] = (target, k)
                filled = (na, nb, nc)
                break
        else:  # pragma: no cover - feasibility invariant
            return None
    assert filled == goal
    sets = {"A": [], "B": [], "calibration": []}
    distinct = {"A": 0, "B": 0, "calibration": 0}
    for uploader, (target, k) in chosen.items():
        sets[target].extend(by_uploader[uploader][:k])
        distinct[target] += 1
    coin = int(_rank(seed, stratum, "AB",
                     "texture-ab-swap-v6")[:2], 16)
    if coin % 2:
        sets["A"], sets["B"] = sets["B"], sets["A"]
        distinct["A"], distinct["B"] = distinct["B"], distinct["A"]
    for target in sets:
        sets[target].sort(key=lambda c: _rank(
            seed, stratum, identity_key(c), "texture-clip-v6"))
        assert len(sets[target]) == CAPS[target]
        assert distinct[target] >= MIN_DISTINCT_UPLOADERS[target]
    assert len({identity_key(c) for ids in sets.values()
                for c in ids}) == 41
    return sets


def ear_subset(seed, stratum, a_clip_ids):
    seed = validate_seed(seed)
    ids = list(a_clip_ids)
    if len(ids) != 20 or len({identity_key(c) for c in ids}) != 20:
        raise ValueError("ear subset requires exactly 20 unique A clips")
    return sorted(ids, key=lambda c: _rank(
        seed, stratum, identity_key(c), "texture-ear-v6"))[:3]


if __name__ == "__main__":
    print("STOP: frozen exact draw only; no seed/draw authorized "
          "at manifest stage.")
    sys.exit(2)
