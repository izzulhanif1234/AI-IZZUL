import json, sys, base64, urllib.request, wave, os, time
model, voice, style, text, out = sys.argv[1:6]
body={"contents":[{"parts":[{"text":text}]}],
 "generationConfig":{"responseModalities":["AUDIO"],
  "speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}}
if style.strip(): body["systemInstruction"]={"parts":[{"text":style}]}
url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
for attempt in range(4):
  try:
    req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    r=json.load(urllib.request.urlopen(req,timeout=120)); break
  except urllib.error.HTTPError as e:
    msg=e.read().decode()[:300]; print('HTTP',e.code,msg,file=sys.stderr)
    if e.code in (429,500,503): time.sleep(8*(attempt+1)); continue
    sys.exit(1)
part=r['candidates'][0]['content']['parts'][0]['inlineData']
pcm=base64.b64decode(part['data']); mime=part['mimeType']
rate=int(mime.split('rate=')[1].split(';')[0]) if 'rate=' in mime else 24000
if pcm[:4]==b'RIFF': open(out,'wb').write(pcm)
else:
  with wave.open(out,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)
print(out, mime)
