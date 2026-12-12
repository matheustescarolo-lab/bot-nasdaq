#!/bin/bash
n=$1; p=$2; ini=$3; lim=$4
TABLA=1 FUTS= CFDX=audacity,t5,cti,blueberry,e8pro,fn25 ESCALA=1 ANIOS=5 SIMS=1500 LIM=$lim INI=$ini python3 portafolio9.py /tmp/estudio $p $n > k10_${n}_$p.txt 2>&1
