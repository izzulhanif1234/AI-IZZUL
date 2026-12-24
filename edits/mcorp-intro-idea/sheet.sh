cd /tmp/claude-0/s/873002945543/scratchpad/intro; D=/home/user/AI-IZZUL/edits/mcorp-intro-idea/jpeg; mkdir -p f
for s in m1 m2 m3 g1 g2 g3; do convert v/$s/0000.png -resize 1920x1080! f/$s.png; done
for p in "b1 0321" "b2 0316" "b3 0323"; do set -- $p; convert ph$2.g.jpg \( v/$1/0000.png -resize 1920x1080! \) -composite f/$1.png; done
cp e/k?.png f/; convert clips/drone_0240.jpg -sigmoidal-contrast 3x50% -modulate 100,115 f/end.png
sh1(){ # n name slug frames...
 n=$1; t=$2; k=$3; shift 3; montage "$@" -resize 948x533! -background white -geometry +4+4 -tile 2x2 f/s.png
 convert f/s.png -background white -gravity north -splice 0x84 -font mont.ttf -fill '#0b1f6b' -pointsize 38 -gravity northwest -annotate +14+22 "STYLE $n   $t" -quality 93 $D/$k.jpg; }
sh1 2 "REALITI CAMPUR" style-2-realiti-campur f/b1.png f/b2.png f/b3.png f/end.png
sh1 3 "MAKET PUTIH" style-3-maket-putih f/m1.png f/m2.png f/m3.png f/end.png
sh1 4 "KACA PRISMA" style-4-kaca-prisma f/g1.png f/g2.png f/g3.png f/end.png
sh1 5 "GRAFIK KINETIK" style-5-grafik-kinetik f/k1.png f/k2.png f/k3.png f/k4.png
