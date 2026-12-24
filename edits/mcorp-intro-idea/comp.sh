cd /tmp/claude-0/s/873002945543/scratchpad/intro; D=/home/user/AI-IZZUL/edits/mcorp-intro-idea/jpeg
g(){ # src n name file
 convert $1 \( +clone -colorspace gray -level 72%,100% -blur 0x26 -evaluate multiply .28 \) -compose screen -composite \( -size 1920x1080 radial-gradient:white-gray55 \) -compose multiply -composite -font mont.ttf -fill white -pointsize 30 -gravity southwest -annotate +64+52 "IDEA $2   $3" -quality 93 $D/$4.jpg; }
[ -f fin5/3/0000.png ] && g fin5/3/0000.png 1 "TEROWONG GERBANG" 1-terowong-gerbang
[ -f fin5/6/0000.png ] && g fin5/6/0000.png 2 "DINDING KINETIK" 2-dinding-kinetik
[ -f fin5/2/0000.png ] && g fin5/2/0000.png 3 "SERPIHAN LOGAM" 3-serpihan-logam
[ -f fin5/4/0000.png ] && g fin5/4/0000.png 4 "TUJUH GARISAN" 4-tujuh-garisan
[ -f fin5/5/0000.png ] && g fin5/5/0000.png 5 "CANTUMAN BANGUNAN" 5-cantuman-bangunan
convert clips/drone_0240.jpg -font mont.ttf -fill white -stroke none -pointsize 30 -gravity southwest -undercolor '#0008' -annotate +64+52 " PENAMAT SEMUA IDEA   DRON SEBENAR " end.jpg
montage $D/[1-5]-*.jpg end.jpg -resize 960x540 -background '#07090f' -geometry +6+6 -tile 2x $D/0-semua-idea.jpg
