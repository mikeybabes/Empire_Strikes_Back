"""Offline integrity check. Compares the listing with reference hashes and optional local sets."""
import csv
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent
def check(ok, text):
    if not ok:
        raise ValueError(text)
def digest(data):
    return hashlib.sha256(data).hexdigest()
def rows(name):
    with (ROOT / (name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.reader(f))[1:]
def addr(s):
    tag, pc = s.split(':$')
    return int(pc, 16) + (int(tag[-1]) << 16 if tag[-1].isdigit() else 0)
def inspect():
    meta = json.loads((ROOT / 'map.json').read_text())
    listing = (ROOT / 'ESB_Annotated.asm').read_bytes()
    check(digest(listing) == meta['listing'], 'Listing text has changed')
    code = listing.decode().splitlines()
    mem = {}
    labels = {}
    count = 0
    for line in code:
        if line.strip().startswith('org '):
            pc = int(line.split('$')[1], 16)
        elif line.endswith(':') and not line.startswith(';'):
            labels[line[:-1]] = pc
        elif '; [' in line and not line.startswith(';'):
            pair = line.split('; [')[1].split(']')[0].split()
            check(int(pair[0], 16) == pc, 'Discontinuous address at '+line)
            if len(pair) == 1:
                pc += int(line.split()[1])
                continue
            data = bytes.fromhex(pair[1])
            check(pc not in mem, 'Duplicate row')
            mem.update(enumerate(data, pc))
            pc += len(data)
            count += 1
    def read(e,n):
        return bytes(mem[e+j] for j in range(n))
    def word(e):
        return int.from_bytes(read(e,2),'big')
    for e, n, name, sha in meta['segments']:
        if sha:
            check(digest(read(e,n)) == sha, name)
    check(len(mem) == 102400, 'Total byte count')
    for e, name, _, _ in meta['symbols']:
        check(labels.get(name) == e, name)
    for line in code:
        if not line.startswith(' ') or '; [' not in line:
            continue
        left, right = line.split('; [')
        parts = left.split()
        if parts[0] in ('fcb','fdb'):
            w = 1 if parts[0] == 'fcb' else 2
            data = b''.join((int(t[1:],16) if t.startswith('$') else labels[t] & 65535).to_bytes(w,'big') for t in parts[1].split(','))
            check(data == bytes.fromhex(right.split(']')[0].split()[1]), line)
        elif len(parts)==2 and parts[1] in labels and parts[0] != 'rmb':
            position, raw = right.split(']')[0].split()
            pc0 = int(position,16)
            data = bytes.fromhex(raw)
            v = labels[parts[1]] & 65535
            if parts[0] in ('jmp','jsr'):
                check(int.from_bytes(data[-2:],'big')==v,line)
            elif parts[0].startswith(('b','lb')) and parts[0] not in ('bita','bitb'):
                size = 2 if parts[0].startswith('lb') else 1
                displacement = int.from_bytes(data[-size:],'big',signed=True)
                check((pc0+len(data)+displacement)&65535==v,line)
            else:
                check(int.from_bytes(data[-2:],'big')==v,line)
        elif len(parts)==2 and parts[1][0] in ('#','<') and parts[1][1:] in labels:
            n = 1 if parts[1].startswith('<') else 2
            data = bytes.fromhex(right.split(']')[0].split()[1])
            check(int.from_bytes(data[-n:],'big')==labels[parts[1][1:]]%(256**n),line)
    for j in range(4,68):
        e = first = word(0x932c+2*j)
        seen = set()
        ticks = 0
        while e not in seen:
            seen.add(e)
            time = mem[e+6]
            ticks += time
            e = e+7 if time else word(e+7)
        check(e==first and (j>=40 or ticks==80),'Joint cycle')
    states = rows('State_machine')
    check(len(states) == 77, 'State count')
    for i, (_,loc,t,name,_) in enumerate(states):
        check(addr(loc)==0x6239+2*i and word(addr(loc))==addr(t)==labels[name],name)
    for i in range(82):
        for e in (0xc4e0,0x16536):
            check(read(e+5*i,3) == bytes([0x86,i+1,0x7e]),'Sound stub')
    for row in rows('Model_directory'):
        i = int(row[0])
        check(word(0x1d6cd+2*i)+65536==addr(row[3]) and word(0x1d736+2*i)+65536==addr(row[1]) and mem[0x1d713+i]==int(row[2]),'Model directory')
    for i in range(0x3909a,0x39361,3):
        if mem[i] in (1,2):
            check(word(i+1) in range(0x909a,0x9361,3),'Patrol target')
    matches = rows('StarWars_spans')
    for a,b,c,d,n,kind,h in matches:
        check(addr(b)-addr(a)+1==addr(d)-addr(c)+1==int(n) and digest(read(addr(a),int(n)))==h,a)
    print('OK  102400 reference bytes, nine ROM windows, %d named annotations' % len(meta['symbols']))
    print('OK  Data directives, 77 states, two sound stub lists, 35 model IDs and patrol targets')
    if len(sys.argv)>1:
        with zipfile.ZipFile(sys.argv[1]) as z:
            for j,part in enumerate(('101.1f','102.1jk','203.1kl','104.1m')):
                start = (0x6000,0xa000,0xc000,0xe000)[j]
                check(z.read('136031-'+part)==read(start,8192)+read(start+65536,8192),part)
            for i,part in enumerate(('105.3u','106.2u')):
                start=0x8000+131072*i
                check(z.read('136031-'+part)==read(start,8192)+read(start+65536,8192),part)
            check(z.read('136031-111.1l')==read(0x3000,4096),'VROM')
            board=bytearray(65536)
            for part,a in [('113.1jk',0x4000),('112.1h',0x6000)]:
                rom=z.read('136031-'+part)
                board[a:a+8192]=rom[:8192]
                board[a+32768:a+40960]=rom[8192:]
            for i,row in enumerate(rows('Sound_commands'),1):
                check(board[0xff4c+2*i:0xff4e+2*i]==bytes.fromhex(row[3][1:]),row[0])
            print('OK  ESB ROM files and 82 sound-board table words')
    if len(sys.argv)>2:
        with zipfile.ZipFile(sys.argv[2]) as z:
            paged=z.read('136021.214.1f')
            sw={0x3000:z.read('136021-105.1l'),0x6000:paged[:8192],0x16000:paged[8192:],
                0x8000:b''.join(z.read('136021.'+n) for n in ('102.1hj','203.1jk','104.1kl','206.1m'))}
            for a,b,c,d,n,kind,h in matches:
                e=addr(c)
                k=max(v for v in sw if v<=e)
                check(digest(sw[k][e-k:e-k+int(n)])==h,c)
            print('OK  %d exact Star Wars spans' % len(matches))
if __name__=='__main__':
    inspect()
