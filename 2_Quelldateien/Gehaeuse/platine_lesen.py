"""Schreibt die Bauteilpositionen beider Platinen als JSON: python3 platine_lesen.py schalterplatine.kicad_pcb buchsenplatine.kicad_pcb platine.json
Die Buchsenplatine steht unter 'buchsen'. x und y wie in KiCad, Nullpunkt ist die linke obere Ecke der Platine."""
import sys,json,pcbnew as p
mm=p.ToMM; xy=lambda v:(round(mm(v.x)-100,3),round(mm(v.y)-60,3))
def lies(datei):
    b=p.LoadBoard(datei); o={'pos':{},'pads':{},'holes':[],'schlitze':[]}; bb=b.GetBoardEdgesBoundingBox(); o['groesse']=(round(mm(bb.GetWidth())),round(mm(bb.GetHeight())))
    for f in sorted(b.GetFootprints(),key=lambda f:f.GetReference()):
        r=f.GetReference(); n=f.GetFPID().GetLibItemName().wx_str() if hasattr(f.GetFPID().GetLibItemName(),'wx_str') else str(f.GetFPID().GetLibItemName())
        k=next((v for s,v in (('CP_Elec','CP'),('D_SMA','SMA'),('SOD','SOD'),('1206','1206'),('FH12','FFC'),('NCJ6','KOMBI'),('NC3M','XLR'),('NMJ6','KLINKE')) if s in n),'')
        if r[0]=='H': o['holes'].append(xy(f.GetPosition())); continue
        o['pos'][r]=(*xy(f.GetPosition()),f.GetOrientationDegrees(),k); o['pads'][r]=[(*xy(q.GetPosition()),round(mm(q.GetDrillSize().x),2)) for q in f.Pads()]
        if r=='RV1': m=[xy(q.GetPosition()) for q in f.Pads() if q.GetNumber()=='MP']; o['shaft']=((m[0][0]+m[1][0])/2,(m[0][1]+m[1][1])/2)
    eck=[xy(v) for d in b.GetDrawings() if d.GetLayer()==p.Edge_Cuts and d.GetShape()==p.SHAPE_T_SEGMENT for v in (d.GetStart(),d.GetEnd())]; o['ecke']=(min(x for x,y in eck if y<.01),min(y for x,y in eck if x<.01))   # Aussparung an beiden oberen Ecken: Breite, Hoehe
    for d in b.GetDrawings():   # Schlitze fuer die Folienkabel, als Rechteck auf Edge.Cuts
        if d.GetLayer()==p.Edge_Cuts and d.GetShape()==p.SHAPE_T_RECT: o['schlitze'].append(sorted((xy(d.GetStart()),xy(d.GetEnd()))))
    return o
o=lies(sys.argv[1]); o['buchsen']=lies(sys.argv[2]); json.dump(o,open(sys.argv[3],'w'))
