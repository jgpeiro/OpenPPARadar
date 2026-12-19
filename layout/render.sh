# $1 project, $2 zoom
chroot /opt/k10 sh -c "cd /tmp/ppar_$1 && export HOME=/tmp KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints KICAD10_3DMODEL_DIR=/usr/share/kicad/3dmodels;
kicad-cli pcb render ppar_$1.kicad_pcb -o /p/$1/r_top.png --side top -w 1800 -h $3 --zoom $2 --quality high 2>&1 | tail -1
kicad-cli pcb render ppar_$1.kicad_pcb -o /p/$1/r_bot.png --side bottom -w 1800 -h $3 --zoom $2 --quality high 2>&1 | tail -1
kicad-cli pcb render ppar_$1.kicad_pcb -o /p/$1/r_persp.png --side top --perspective --rotate '-40,0,20' -w 1800 -h 1200 --zoom $4 --quality high 2>&1 | tail -1"
