# $1 project
cd /home/claude/ppar/pcb; python3 setup.py $1
chroot /opt/k10 sh -c "cd /tmp/ppar_$1 && export HOME=/tmp KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints KICAD10_SYMBOL_DIR=/usr/share/kicad/symbols; kicad-cli pcb drc ppar_$1.kicad_pcb --refill-zones --save-board --schematic-parity --severity-all --format json -o /p/$1/drc.json 2>&1 | tail -1"
python3 - $1 <<'P'
import json,collections,sys
d=json.load(open(f'/opt/k10/p/{sys.argv[1]}/drc.json')); n=collections.Counter(); S=collections.Counter()
for k in('violations','unconnected_items','schematic_parity'):
    for v in d.get(k,[]): n[(k[:5],v['severity'],v['type'])]+=1
for k,v in n.most_common(): print(v,k)
for k in('violations','unconnected_items','schematic_parity'):
    for v in d.get(k,[]):
        S[v['type']]+=1
        if S[v['type']]<=5: print(v['type'],'|',v['description'][:120],'|',' ; '.join(i['description'][:75]+' @%.2f,%.2f'%(i['pos']['x'],i['pos']['y']) for i in v['items']))
P
