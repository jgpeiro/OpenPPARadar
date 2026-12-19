# $1 project: geometry -> footprints -> schematic copy -> placement -> routing -> board -> checks
cd /home/claude/ppar/pcb; set -e
cp kx_*.py kfix.py /opt/k10/p/; cp -r ppar.pretty ppar.3dshapes /opt/k10/tmp/ppar_$1/ ; python3 b_$1.py; chroot /opt/k10 python3 /p/kx_stage1.py $1 2>&1 | tail -1; python3 b_$1.py route; chroot /opt/k10 python3 /p/kx_stage2.py $1 2>&1 | tail -4; sh drc.sh $1
