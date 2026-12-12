#!/bin/bash
# nombre pen cfdx futs le lf
n=$1; p=$2; c=$3; f=$4; le=${5:-3}; lf=${6:-1}
FUTS=$f CFDX=$c LE=$le LF=$lf ESCALA=1 ANIOS=3 SIMS=1500 LIM=10000 INI=ftmo,ftmo,ftmo python3 portafolio9.py /tmp/estudio $p $n > fz_${n}_$p.txt 2>&1
