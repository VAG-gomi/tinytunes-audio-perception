#!/usr/bin/env python3
"""Vocal Imitation Set (Zenodo 1340763, CC-BY-4.0) remote-zip access:
range-fetch central directory, list Bark imitations, extract selected
files only. No full 7.6GB download."""
import urllib.request, struct, json, pathlib, re, zlib
URL = "https://zenodo.org/api/records/1340763/files/VocalImitationSet_v1.1.3.zip/content"
SIZE = 7587649790
def fetch_range(a, b):
    req = urllib.request.Request(URL, headers={"Range": f"bytes={a}-{b}", "User-Agent": "TinyTunes research"})
    return urllib.request.urlopen(req, timeout=60).read()
tail = fetch_range(SIZE - 200000, SIZE - 1)
i = tail.rfind(b'PK\x06\x07')  # zip64 locator
_, _, z64off, _ = struct.unpack('<IIQI', tail[i:i+20])
rec = fetch_range(z64off, z64off + 55)
vals = struct.unpack('<IQHHIIQQQQ', rec[:56])
n, cdsize, cdoff = vals[7], vals[8], vals[9]
print('entries', n, 'cdsize', cdsize, 'cdoff', cdoff)
cd = fetch_range(cdoff, cdoff + cdsize - 1)
entries = []
pos = 0
while pos < len(cd):
    if cd[pos:pos+4] != b'PK\x01\x02': break
    fields = struct.unpack('<IHHHHHHIIIHHHHHII', cd[pos:pos+46])
    method, csize, usize = fields[4], fields[8], fields[9]
    nlen, elen, comlen = fields[10], fields[11], fields[12]
    lhoff = fields[16]
    name = cd[pos+46:pos+46+nlen].decode('utf-8', 'ignore')
    extra = cd[pos+46+nlen:pos+46+nlen+elen]
    ep = 0
    while ep + 4 <= len(extra):
        tag, sz = struct.unpack('<HH', extra[ep:ep+4])
        if tag == 0x0001:
            vals = struct.unpack('<' + 'Q'*(sz//8), extra[ep+4:ep+4+sz])
            vi = 0
            if usize == 0xFFFFFFFF: usize = vals[vi]; vi += 1
            if csize == 0xFFFFFFFF: csize = vals[vi]; vi += 1
            if lhoff == 0xFFFFFFFF: lhoff = vals[vi]; vi += 1
        ep += 4 + sz
    entries.append({'name': name, 'method': method, 'csize': csize, 'usize': usize, 'lhoff': lhoff})
    pos += 46 + nlen + elen + comlen
print('parsed', len(entries))
out = pathlib.Path(__file__).parent
json.dump(entries, open(out/'vis-entries.json','w'))
for e in entries:
    if 'bark' in e['name'].lower() or e['name'].endswith(('.txt','.csv')):
        print(e['name'], e['csize'], e['usize'], e['method'])
