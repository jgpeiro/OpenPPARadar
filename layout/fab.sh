# $1 project, $2 copper layers, $3 sides for the render
P=ppar_$1; F=/tmp/fab_$1; rm -rf /opt/k10$F; mkdir -p /opt/k10$F/gerber
chroot /opt/k10 sh -c "cd /tmp/$P && export HOME=/tmp KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints KICAD10_3DMODEL_DIR=/usr/share/kicad/3dmodels KICAD10_SYMBOL_DIR=/usr/share/kicad/symbols
kicad-cli pcb export gerbers $P.kicad_pcb -o $F/gerber/ --layers F.Cu,$2,B.Cu,F.Mask,B.Mask,F.Paste,F.SilkS,B.SilkS,Edge.Cuts 2>&1 | tail -1
kicad-cli pcb export drill $P.kicad_pcb -o $F/gerber/ --excellon-separate-th --generate-map --map-format pdf 2>&1 | tail -1
kicad-cli pcb export pos $P.kicad_pcb -o $F/${P}_positions.csv --format csv --units mm --side front --exclude-dnp 2>&1 | tail -1
kicad-cli pcb export step $P.kicad_pcb -o $F/${P}_board.step --subst-models --force --no-dnp 2>&1 | tail -1
kicad-cli sch export bom $P.kicad_sch -o $F/${P}_bom.csv --fields 'Reference,Value,Footprint,\${QUANTITY},Datasheet,Description' --group-by Value,Footprint --exclude-dnp 2>&1 | tail -1
kicad-cli pcb export pdf $P.kicad_pcb -o $F/${P}_layers.pdf --mode-multipage --layers F.Cu,$2,B.Cu,F.Mask,F.SilkS,F.Fab --common-layers Edge.Cuts 2>&1 | tail -1
kicad-cli sch export pdf $P.kicad_sch -o $F/${P}_schematics.pdf 2>&1 | tail -1
kicad-cli pcb drc $P.kicad_pcb --schematic-parity --severity-all -o $F/drc_report.txt 2>&1 | grep Found
kicad-cli sch erc $P.kicad_sch --severity-all -o $F/erc_report.txt 2>&1 | grep Found"
