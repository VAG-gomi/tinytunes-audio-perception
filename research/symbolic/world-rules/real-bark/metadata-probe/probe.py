#!/usr/bin/env python3
"""Metadata-only probe: FSD50K metadata+ground_truth zips (no audio)."""
import zipfile, json, csv, io, collections, re, hashlib, pathlib
HERE = pathlib.Path(__file__).parent
RAW = HERE / "raw"
mz = zipfile.ZipFile(RAW/"FSD50K.metadata.zip"); gz = zipfile.ZipFile(RAW/"FSD50K.ground_truth.zip")
info = {}
for fn in ["dev_clips_info_FSD50K.json","eval_clips_info_FSD50K.json"]:
    for k,v in json.loads(mz.read("FSD50K.metadata/"+fn)).items(): info[str(k)]=v
labels = {}
for fn in ["dev.csv","eval.csv"]:
    for row in csv.DictReader(io.StringIO(gz.read("FSD50K.ground_truth/"+fn).decode())):
        labels[row['fname']] = row['labels'].split(',')
def elig(f):
    lic = info[f]['license']
    return 'publicdomain/zero' in lic or bool(re.search(r'/licenses/by/\d', lic))
def text(f):
    v = info[f]; return (v['title']+" "+v['description']+" "+str(v['tags'])).lower()
def summ(ids):
    e = [f for f in ids if elig(f)]
    return {"candidates": len(ids), "eligible_cc0_ccby": len(e),
            "eligible_uploaders": len(set(info[f]['uploader'] for f in e)),
            "eligible_licences": dict(collections.Counter(info[f]['license'] for f in e))}
bark = [f for f,l in labels.items() if 'Bark' in l]
clean = [f for f in bark if set(labels[f])=={'Animal','Bark','Dog','Domestic_animals_and_pets'}]
eb = [f for f in bark if elig(f)]; ec = [f for f in clean if elig(f)]
out = {
 "raw_zips": {n: {"bytes": (RAW/n).stat().st_size,
                  "sha256": hashlib.sha256((RAW/n).read_bytes()).hexdigest()}
              for n in ["FSD50K.metadata.zip","FSD50K.ground_truth.zip"]},
 "clips_info_total": len(info), "ground_truth_total": len(labels),
 "bark": summ(bark), "bark_clean_combo": summ(clean),
 "bark_all_licences": dict(collections.Counter(info[f]['license'] for f in bark)),
 "positive_strata_text_eligible_clean": {
   name: {"clips": len([f for f in ec if re.search(pat, text(f))]),
          "uploaders": len(set(info[f]['uploader'] for f in ec if re.search(pat, text(f))))}
   for name,pat in [("single",r'\bsingle\b|\bone bark\b|\b1 bark\b|\bsolo\b'),
                    ("repeated_bout",r'repeat|bout|barking|barks'),
                    ("distant_noisy",r'distant|far|background|street|traffic|outdoor|outside|garden|park|field|neighbour|neighbor'),
                    ("indoor",r'indoor|inside|room|house|home|apartment|kennel|shelter|kitchen|hallway|corridor|stair')]},
 "positive_flags_text_eligible_clean": {
   name: len([f for f in ec if re.search(pat, text(f))])
   for name,pat in [("imitation_synth_flag",r'imitat|synth|human|man bark|person|voice|sound effect|sfx|library'),
                    ("speech_music_flag",r'speech|talking|voice|music|song|sing')]},
 "rivals": {
   "layered_multi_dog_text_bark_labelled": summ([f for f in bark if re.search(r'\btwo dogs\b|\b2 dogs\b|multiple dogs|several dogs|dogs barking|pack of dogs|many dogs|three dogs|3 dogs', text(f))]),
   "echo_reverb_text_bark_labelled": summ([f for f in bark if re.search(r'echo|reverb|reverber', text(f))]),
   "clapping_label": summ([f for f,l in labels.items() if 'Clapping' in l and 'Bark' not in l]),
   "drum_labels": summ([f for f,l in labels.items() if any(x in l for x in ['Drum','Bass_drum','Snare_drum','Drum_kit']) and 'Bark' not in l]),
   "knock_label": summ([f for f,l in labels.items() if 'Knock' in l and 'Bark' not in l]),
   "imitation_text_all": summ([f for f in labels if re.search(r'imitat', text(f))]),
   "cat_bird_shout_labels": summ([f for f,l in labels.items() if any(x in l for x in ['Cat','Bird','Shout']) and 'Bark' not in l])},
}
(HERE/"counts.json").write_text(json.dumps(out, indent=1, sort_keys=True)+"\n")
print(json.dumps(out, indent=1, sort_keys=True))
