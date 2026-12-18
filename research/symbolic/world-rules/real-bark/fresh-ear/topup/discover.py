import zipfile,json,csv,io,re,collections,pathlib
RB=pathlib.Path.home()/"workspace/tinytunes-symbolic/world-rules/real-bark"
mz=zipfile.ZipFile(RB/"metadata-probe/raw/FSD50K.metadata.zip"); gz=zipfile.ZipFile(RB/"metadata-probe/raw/FSD50K.ground_truth.zip")
info={}
for fn in ["dev_clips_info_FSD50K.json","eval_clips_info_FSD50K.json"]:
 for k,v in json.loads(mz.read("FSD50K.metadata/"+fn)).items(): info[str(k)]=v
labels={};split={}
for fn,sp in [("dev.csv","dev"),("eval.csv","eval")]:
 for r in csv.DictReader(io.StringIO(gz.read("FSD50K.ground_truth/"+fn).decode())):
  labels[r['fname']]=r['labels'].split(',');split[r['fname']]=sp
reg=json.loads((RB/"acquisition/registry.json").read_text())['registry']
reg_ids={r['freesound_id'] for r in reg}
after_up={r['uploader'] for r in reg if r['assignment']=='after_ear_reserved'}
burned_up={r['uploader'] for r in reg if r['assignment'] in ('before_ear','calibration_quarantine')}
print("info",len(info),"labels",len(labels),"reg",len(reg_ids),"after_up",len(after_up),"burned_up",len(burned_up))
def elig(f):
 lic=info[f].get('license','')
 return 'publicdomain/zero' in lic or bool(re.search(r'/licenses/by/\d',lic))
PRIV=re.compile(r'\b(child|children|kid|kids|baby|my name|address|phone number|passport)\b')
BAD={'Speech','Music','Human_voice','Shout','Singing','Conversation','Narration_and_monologue'}
def td(f): return (info[f].get('title','')+" "+info[f].get('description','')).lower()
def tags(f): return " ".join(info[f].get('tags') or []).lower()
cands=collections.defaultdict(list)
for f,l in labels.items():
 if f in reg_ids or not elig(f): continue
 if info[f].get('uploader') in after_up|burned_up: continue
 t=td(f); lab=set(l)
 if PRIV.search(t+" "+tags(f)): continue
 if {'Bark','Dog'}<=lab and re.search(r'\b(echo|reverb|reverberation)\b',t) and re.search(r'bark|dog',t) and not (lab&BAD) and not re.search(r'splash|distort',t):
  cands['echo'].append(f)
 elif {'Bark','Dog'}<=lab and re.search(r'\b(two|2|three|3|multiple|several|many|pack|group)\b[^.]{0,30}\bdogs?\b',t) and not (lab&BAD):
  cands['layered'].append(f)
 elif re.search(r'imitat',t) and re.search(r'dog|bark',t) and re.search(r'human|voice|man|woman|person|me |my voice|myself',t):
  cands['imitation'].append(f)
 elif 'Bark' in lab and 'Dog' in lab and not (lab&BAD) and re.search(r'dog|bark|woof|puppy',t) and not re.search(r'echo|reverb|distort|two dogs|multiple dogs|several dogs|pack of dogs|imitat',t) and not re.search(r'\b(speech|talking|music|song|singing)\b',t):
  cands['positive'].append(f)
 if 'Bark' not in lab and not (lab&{'Human_voice','Speech','Singing','Conversation'}):
  if ('Clapping' in lab and re.search(r'clap|applause|hands',t)) or (lab&{'Drum','Bass_drum','Snare_drum','Drum_kit'} and re.search(r'drum',t)):
   if 'Music' not in lab: cands['clap_drum'].append(f)
  if 'Knock' in lab and re.search(r'knock',t): cands['knock'].append(f)
  if lab&{'Cat','Meow'} and re.search(r'cat|meow|kitten',t) and not (lab&BAD): cands['other'].append(f)
for s in ['echo','imitation','layered','knock','clap_drum','other','positive']:
 v=cands[s]
 print(s,len(v),"uploaders",len({info[f]['uploader'] for f in v}))
 for f in v[:10]: print(" ",f,info[f]['uploader'],labels[f],info[f]['title'][:70],"|",info[f]['description'][:120].replace("\n"," "))
json.dump({s:v for s,v in cands.items()},open(RB/"fresh-ear/topup/candidates-fsd50k.json",'w'))
