import json,sys,base64,urllib.request,time
model=sys.argv[1]
import os
parts=[{"text":"Transcribe EVERYTHING spoken in each clip from start to end, word for word, including any instructions or English words. Do not skip or clean anything. One line per clip: <n>: <full transcript> | <natural Malaysian Malay? short note>"}]
for i,f in enumerate(sys.argv[2:]):
  parts.append({"text":f"Clip {i+1}:"}); parts.append({"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}})
body={"contents":[{"parts":parts}]}
url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
for a in range(4):
  try:
    r=json.load(urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'}),timeout=180)); break
  except urllib.error.HTTPError as e:
    print('HTTP',e.code,e.read().decode()[:200],file=sys.stderr); time.sleep(10*(a+1))
print(r['candidates'][0]['content']['parts'][0]['text'])
