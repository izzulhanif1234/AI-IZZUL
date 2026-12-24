cd /tmp/claude-0/s/873002945543/scratchpad/intro; D=/home/user/AI-IZZUL/edits/mcorp-intro-idea/jpeg/gabungan-kaca-grafik; mkdir -p $D f; rm -f f/q*.png
n=0; while IFS='|' read s slug cap; do n=$((n+1))
 convert w/$s/0000.png -resize 1920x1080! \( -clone 0 -channel R -distort SRT '960,540 1.0016 0' +channel \) -delete 0 \( -size 960x540 xc:gray50 -seed $n -attenuate .22 +noise Gaussian -colorspace gray -resize 1920x1080 \) -compose softlight -composite $D/$n-$slug.jpg 2>/dev/null
 mogrify -quality 93 $D/$n-$slug.jpg
 convert $D/$n-$slug.jpg -resize 948x533! -background white -gravity south -splice 0x58 -font mont.ttf -fill '#0b1f6b' -pointsize 25 -gravity southwest -annotate +8+16 "$n  $cap" f/q$n.png
done <<'L'
0|lakaran|Lakaran tangan jadi kaca
1|taip|Kaca meluncur, tulisan membias
2|sinar|Tujuh garisan lalu di kamera
3|orang|Orang sebenar dalam logo
4|kipas|Tujuh projek, satu kepingan setiap rentak
5|cincin|Projek berputar keliling logo
6|logo|Logo lengkap
7|pintu|Logo jadi pintu, kamera masuk
8|bangunan|Terbuka ke dron bangunan MCORP
L
montage f/q?.png -background white -geometry +6+6 -tile 3x3 $D/0-semua-babak.jpg
