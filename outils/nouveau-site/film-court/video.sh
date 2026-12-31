#!/bin/bash
# le film court en vidéo : bash video.sh <dossier de travail> [qualité, 21 par défaut]  → web/film-court-large.mp4 et web/film-court-haut.mp4
C=$1; Q=${2:-21}; mkdir -p "$C/web"
enc(){ ffmpeg -v error -y -framerate $2 -i "$C/$1/%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -profile:v high -level 4.0 -preset slower -crf $Q -x264-params "aq-mode=3:keyint=$(($2*2)):min-keyint=1" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -movflags +faststart -an "$C/web/film-court-$3.mp4"; }
enc seqL 30 large & enc seqH 24 haut & wait
