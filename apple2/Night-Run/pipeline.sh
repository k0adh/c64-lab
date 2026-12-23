#!/bin/bash
set -e -o pipefail
c++ -std=c++17 -O3 -march=native glass.cpp -o glass
c++ -std=c++17 -O3 -march=native timing.cpp -o timing
ffmpeg -v error -threads 2 -framerate 12000/1001 -start_number 0 -i 'frames/f%02d.png' -frames:v 64 -f rawvideo -pix_fmt rgb24 - | ./glass > display.rgb
bash encode
