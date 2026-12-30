#!/bin/sh
# Laedt die 3D-Modelle der Hersteller: sh modelle_laden.sh zielordner
# Sie liegen nicht im Repository, weil sie Neutrik gehoeren.
set -e; mkdir -p "$1"; cd "$1"; N=https://www.neutrik.com/media; K=https://gitlab.com/kicad/libraries/kicad-packages3D/-/raw/7.0.11
get(){ [ -s "$1" ] || curl -sfL -m 90 -A Mozilla/5.0 "$2" -o "$1"; }
get combo.step "$N/11908/download/ncj6fi-h.stp?v=1"; get xlr.step "$N/13337/download/nc3mah.stp?v=2"; get klinke.step "$N/14412/download/nmj6hfd2.stp?v=1"
get SMA.step $K/Diode_SMD.3dshapes/D_SMA.step; get SOD.step $K/Diode_SMD.3dshapes/D_SOD-123F.step; get R.step $K/Resistor_SMD.3dshapes/R_1206_3216Metric.step
get C.step $K/Capacitor_SMD.3dshapes/C_1206_3216Metric.step; get CP.step $K/Capacitor_SMD.3dshapes/CP_Elec_6.3x7.7.step
