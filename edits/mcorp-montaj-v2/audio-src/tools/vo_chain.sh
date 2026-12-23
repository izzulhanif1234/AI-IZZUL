#!/bin/bash
# Rantaian pemprosesan VO: EQ, de-esser, compressor, limiter. Guna: bash vo_chain.sh <S>
cd "$1/vo" && ffmpeg -v error -y -i uvo_track_raw.wav -af "highpass=f=85,lowpass=f=13000,equalizer=f=220:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=1.0,equalizer=f=6800:t=q:w=1.0:g=-2.5,deesser=i=0.7:m=0.6:f=0.5,acompressor=threshold=0.08:ratio=2.5:attack=8:release=150:makeup=2,alimiter=limit=0.9:level=false" -ar 48000 uvo_track_proc.wav
