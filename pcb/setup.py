"""project settings: classes, severities, custom rules, stack-up. argv: project"""
import json,sys,re
p=sys.argv[1]; D=f'/opt/k10/tmp/ppar_{p}/'; rf=json.load(open(f'/opt/k10/p/{p}/rf.json')); X=rf.get('extra','')
f=D+f'ppar_{p}.kicad_pro'; d=json.load(open(f))
def cls(n,c,w,vd=.45,vh=.2,pr=0): return dict(name=n,clearance=c,track_width=w,via_diameter=vd,via_drill=vh,microvia_diameter=.3,microvia_drill=.1,diff_pair_gap=.2,diff_pair_via_gap=.25,diff_pair_width=.2,line_style=0,bus_width=12,wire_width=6,pcb_color='rgba(0, 0, 0, 0.000)',schematic_color='rgba(0, 0, 0, 0.000)',priority=pr)
Dn=cls('Default',rf.get('cl',.15),.15); Dn['priority']=2147483647; L=[Dn,cls('RF26G',.1,.41,pr=0)]+[cls(k,rf.get('cl',.15),w,pr=i+1) for i,(k,w,_) in enumerate(rf.get('classes',[]))]
d['net_settings']=dict(classes=L,netclass_patterns=[dict(netclass='RF26G',pattern=n) for n in rf['nets']]+[dict(netclass=k,pattern=n) for k,_,ns in rf.get('classes',[]) for n in ns],meta=dict(version=5),net_colors=None,netclass_assignments=None)
ds=d.setdefault('board',{}).setdefault('design_settings',{}); ds.setdefault('rules',{}).update(min_clearance=.09,min_track_width=.1,min_via_diameter=.4,min_through_hole_diameter=.2,min_via_annular_width=.1,min_copper_edge_clearance=0.,min_hole_clearance=.15,min_hole_to_hole=.2,solder_mask_clearance=.04,solder_mask_min_width=0,solder_mask_to_copper_clearance=0,min_text_height=.4,min_text_thickness=.07,min_silk_clearance=0,min_resolved_spokes=1)
ds['rule_severities']={**ds.get('rule_severities',{}),'lib_footprint_mismatch':'ignore','lib_footprint_issues':'ignore','silk_edge_clearance':'ignore'}
json.dump(d,open(f,'w'),indent=1)
open(D+f'ppar_{p}.kicad_dru','w').write('''(version 1)
# The 26 GHz elements are copper shapes with one net at each end. Neighbouring elements touch by design.
(rule "printed RF parts may touch their neighbours"
  (condition "A.Layer == B.Layer && (A.Reference == 'PS*' || A.Reference == 'TL*' || A.Reference == 'WD*' || A.Reference == 'DIV*' || A.Reference == 'ANT*' || A.memberOfFootprint('PS*') || A.memberOfFootprint('TL*') || A.memberOfFootprint('WD*') || A.memberOfFootprint('DIV*') || A.memberOfFootprint('ANT*')) && (B.NetClass == 'RF26G' || A.NetClass == 'RF26G') && B.NetName != '/GND' && B.NetName != 'GND'")
  (constraint clearance (min 0mm)))
(rule "copper to edge"
  (condition "A.Type == 'Track' || A.Type == 'Via' || A.Type == 'Zone'")
  (constraint edge_clearance (min 0.3mm)))
(rule "small RF parts sit closer than their courtyards"
  (severity ignore)
  (condition "A.Reference == 'D*' || A.Reference == 'WD*' || A.Reference == 'PS*' || A.Reference == 'R?' || A.Reference == 'R20*' || A.Reference == 'R119'")
  (constraint courtyard_clearance (min 0mm)))
'''+X)
