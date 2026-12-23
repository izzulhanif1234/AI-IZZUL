S=$1; VOICE=$2; shift 2
python3 -c "import json;[print(x['id']+'\t'+x['text']) for x in json.load(open('$S/vo/script.json'))]" | while IFS=$'\t' read id text; do
  if [ -n "$*" ] && ! echo " $* " | grep -q " $id "; then continue; fi
  [ -s $S/vo/gem_raw/${VOICE}_$id.wav ] && [ -z "$*" ] && continue
  SSL_CERT_FILE=/root/.ccr/ca-bundle.crt python3 $S/tools/gem_tts.py gemini-3.8-flash-tts $VOICE "" "$text" $S/vo/gem_raw/${VOICE}_$id.wav 2>&1 | grep -E "^HTTP [0-9]+" | head -1
  sleep 3
done
