import json, subprocess, sys, os
S=sys.argv[1]; tempo=float(sys.argv[2]); only=sys.argv[3:] 
lines=json.load(open(f'{S}/vo/script.json'))
for L in lines:
  raw=f'{S}/vo/lines/{L["id"]}.mp3'; wav=f'{S}/vo/lines/{L["id"]}.wav'
  if not os.path.exists(raw) or (only and L['id'] in only):
    from gtts import gTTS
    gTTS(L['text'], lang='ms').save(raw)
  # trim silence both ends, speed up, 48k stereo
  af=f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={tempo},highpass=f=80"
  subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-af',af,'-ar','48000','-ac','2',wav],check=True)
  d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',wav]))
  win=L['end']-L['at']; flag='  <-- OVER %.2fs'%(d-win) if d>win else ''
  print(f'{L["id"]:10s} {d:5.2f}s / window {win:5.2f}s{flag}')
