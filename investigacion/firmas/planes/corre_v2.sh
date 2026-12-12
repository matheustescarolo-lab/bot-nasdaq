#!/bin/bash
n=$1; p=$2; ini=$3; lim=$4; cfdx=$5
[ "$ini" = "-" ] && ini=""; [ "$cfdx" = "-" ] && cfdx=""
TABLA=1 FUTS= CFDX=$cfdx ESCALA=1 ANIOS=5 SIMS=1500 LIM=$lim INI=$ini python3 portafolio9.py /tmp/estudio $p $n > v2_${n}_$p.txt 2>&1
