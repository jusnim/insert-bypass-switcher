"""Schreibt die Bauteilpositionen der KiCad-Platine als JSON: python3 platine_lesen.py platine.kicad_pcb platine.json"""
import sys,json,pcbnew as p
b=p.LoadBoard(sys.argv[1]); bb=b.GetBoardEdgesBoundingBox(); mm=p.ToMM; xy=lambda v:(round(mm(v.x)-100,3),round(mm(v.y)-60,3))
o={'pos':{},'pads':{},'holes':[]}
for f in sorted(b.GetFootprints(),key=lambda f:f.GetReference()):
    r=f.GetReference(); n=f.GetFPID().GetLibItemName().wx_str() if hasattr(f.GetFPID().GetLibItemName(),'wx_str') else str(f.GetFPID().GetLibItemName())
    k=next((v for s,v in (('CP_Elec','CP'),('D_SMA','SMA'),('SOD','SOD'),('1206','1206')) if s in n),'')
    if r[0]=='H': o['holes'].append(xy(f.GetPosition())); continue
    o['pos'][r]=(*xy(f.GetPosition()),f.GetOrientationDegrees(),k); o['pads'][r]=[xy(q.GetPosition()) for q in f.Pads()]
    if r=='RV1': m=[xy(q.GetPosition()) for q in f.Pads() if q.GetNumber()=='MP']; o['shaft']=((m[0][0]+m[1][0])/2,(m[0][1]+m[1][1])/2)
json.dump(o,open(sys.argv[2],'w'))
