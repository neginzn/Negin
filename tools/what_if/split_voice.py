"""Split ElevenLabs part-files into per-line clips by aligning Whisper words to the voice list.
usage: split_voice.py VOICELIST.md OUT_LINES_DIR  (reads MAP list below)"""
import re,sys,subprocess,difflib,json
from faster_whisper import WhisperModel
vl,out=sys.argv[1],sys.argv[2]
U="/root/.claude/uploads/d5288e51-5e9b-5613-adee-5159b473691a/"
MAP=json.load(open(sys.argv[3]))   # {file: [first,last]}
lines={}
for l in open(vl,encoding='utf8'):
    m=re.match(r'(\d{3}) \| (BO|PROF) \| (.+)',l)
    if m and int(m.group(1)) not in lines: lines[int(m.group(1))]=(m.group(2),m.group(3))
norm=lambda w:re.sub(r"[^a-z0-9']","",w.lower())
NUM={'fifty':'50','two hundred':'200'}
model=WhisperModel("small.en",compute_type="int8")
for f,(a,b) in MAP.items():
    segs,_=model.transcribe(U+f,word_timestamps=True,language="en")
    ws=[(norm(w.word),w.start,w.end) for s in segs for w in s.words if norm(w.word)]
    ref=[];idx=[]
    for n in range(a,b+1):
        for w in lines[n][1].split():
            if norm(w): ref.append(norm(w));idx.append(n)
    sm=difflib.SequenceMatcher(None,ref,[w[0] for w in ws],autojunk=False)
    endt={};startt={}
    for i,j,k in sm.get_matching_blocks():
        for t in range(k):
            n=idx[i+t];endt[n]=ws[j+t][2];startt.setdefault(n,ws[j+t][1])
    dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",U+f]))
    cuts=[]
    for n in range(a,b+1):
        cuts.append((n,startt.get(n),endt.get(n)))
    # boundaries = midpoint between line end and next line start
    for k,(n,s,e) in enumerate(cuts):
        s0=0 if k==0 else (cuts[k-1][2]+s)/2 if (cuts[k-1][2] and s) else None
        e0=dur if k==len(cuts)-1 else (e+cuts[k+1][1])/2 if (e and cuts[k+1][1]) else None
        if s0 is None or e0 is None: print("!! cannot cut",f,n);continue
        o=f"{out}/{n:03d}_{lines[n][0]}.mp3"
        subprocess.run(["ffmpeg","-y","-v","error","-i",U+f,"-ss",f"{max(s0-0.03,0):.3f}","-to",f"{min(e0+0.03,dur):.3f}","-c:a","libmp3lame","-q:a","2",o],check=True)
        print(o.split('/')[-1],round(e0-s0,2))
