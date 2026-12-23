import json,sys,base64,urllib.request,time
model=sys.argv[1]; parts=[{"text":"Transcribe this Malay audio EXACTLY as spoken, writing every number as words exactly as pronounced (e.g. 'satu ribu ...'), not digits. Output only the transcript."}]
for f in sys.argv[2:]: parts.append({"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}})
url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
for a in range(3):
  try:
    r=json.load(urllib.request.urlopen(urllib.request.Request(url,data=json.dumps({"contents":[{"parts":parts}]}).encode(),headers={'Content-Type':'application/json'}),timeout=120)); print(r['candidates'][0]['content']['parts'][0]['text']); break
  except urllib.error.HTTPError as e: print('HTTP',e.code,file=sys.stderr); time.sleep(10)
