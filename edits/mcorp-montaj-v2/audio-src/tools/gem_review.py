import json,sys,base64,urllib.request,time,subprocess
model,f,prompt=sys.argv[1:4]
mp3=subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','24000','-b:a','64k','-f','mp3','-'])
body={"contents":[{"parts":[{"text":prompt},{"inlineData":{"mimeType":"audio/mp3","data":base64.b64encode(mp3).decode()}}]}]}
url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
for a in range(4):
  try: r=json.load(urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'}),timeout=300)); print(r['candidates'][0]['content']['parts'][0]['text']); break
  except Exception as e: print('ERR',e,file=sys.stderr); time.sleep(20)
