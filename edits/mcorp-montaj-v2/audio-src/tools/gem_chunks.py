import json,sys,base64,urllib.request,time,glob,io,subprocess
model=sys.argv[1]; files=sorted(glob.glob(sys.argv[2]+'/c*.wav'))
parts=[{"text":"These are numbered Malay voice-over chunks recorded for a corporate video. For EACH chunk, transcribe EXACTLY what is said word for word (numbers as spoken words), including stumbles, false starts, repeated words and filler. Then note any mistakes: mispronunciation, stumble, cut-off, restart, breath, noise. Output JSON list: [{\"n\":0,\"text\":\"...\",\"issues\":\"...\"}, ...]. Output only JSON."}]
for i,f in enumerate(files):
  mp3=subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-b:a','48k','-f','mp3','-'])
  parts.append({"text":f"Chunk {i}:"}); parts.append({"inlineData":{"mimeType":"audio/mp3","data":base64.b64encode(mp3).decode()}})
body={"contents":[{"parts":parts}],"generationConfig":{"responseMimeType":"application/json"}}
url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
for a in range(4):
  try:
    r=json.load(urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'}),timeout=300)); break
  except Exception as e: print('ERR',e,file=sys.stderr); time.sleep(15)
print(r['candidates'][0]['content']['parts'][0]['text'])
