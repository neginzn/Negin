import json,subprocess,numpy as np,glob
SR=44100
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,dtype=np.float32).copy()
D='/home/user/Negin/assets/what-if/voice/ep01/'
W=json.load(open('/home/user/Negin/research/what-if/voice/words_ep01.json'))
orig=load(D+'27_year10_PROF_a.mp3'); new=load(glob.glob('/root/.claude/uploads/d5288e51-5e9b-5613-adee-5159b473691a/dd3493a9-*.mp3')[0])
ws=W['y10_prof1']; i=next(i for i,w in enumerate(ws) if w[0]=='The' and w[1]>14)
j=next(i2 for i2,w in enumerate(ws) if w[0].startswith('low'))
prev_end=ws[i-1][2]; first=ws[i][1]; last=ws[j][2]; nxt=ws[j+1][1]
print('prev_end',prev_end,'The',first,'low end',last,'next',nxt)
def quiet_point(a,b):
    fr=int(0.005*SR); seg=orig[int(a*SR):int(b*SR)]
    e=[np.sqrt(np.mean(seg[k:k+fr]**2)) for k in range(0,len(seg)-fr,fr)]
    # middle of the quietest 40ms window
    w=8; best=min(range(0,len(e)-w),key=lambda k:sum(e[k:k+w])); return a+(best+w/2)*0.005
c1=quiet_point(prev_end,first); c2=quiet_point(last,nxt); print('cuts',c1,c2)
# trim new clip silence at both ends (keep 60ms)
fr=int(0.005*SR); e=np.array([np.sqrt(np.mean(new[k:k+fr]**2)) for k in range(0,len(new)-fr,fr)]); thr=0.04*e.max()
idx=np.where(e>thr)[0]; a=max(0,idx[0]*fr-int(0.06*SR)); b=min(len(new),(idx[-1]+1)*fr+int(0.08*SR)); new=new[a:b]
# match loudness to the speech around it
ref=orig[int((c1-1.5)*SR):int(c1*SR)]; ref_r=np.sqrt(np.mean(ref**2)); new*=ref_r/(np.sqrt(np.mean(new**2))+1e-9)
fd=int(0.008*SR)
A=orig[:int(c1*SR)].copy(); B=orig[int(c2*SR):].copy()
A[-fd:]*=np.linspace(1,0,fd); new[:fd]*=np.linspace(0,1,fd); new[-fd:]*=np.linspace(1,0,fd); B[:fd]*=np.linspace(0,1,fd)
out=np.concatenate([A,new,B]); out=out/max(1.0,np.abs(out).max()*1.02)
subprocess.run(['cp',D+'27_year10_PROF_a.mp3',D+'27_year10_PROF_a_OLD_low.mp3'])
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','192k',D+'27_year10_PROF_a.mp3'],input=out.astype(np.float32).tobytes(),check=True)
print('done',len(out)/SR)
