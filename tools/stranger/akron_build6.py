"""Akron full build 6 (all paragraphs) - based on rough cut 5 (SAMPLE: opening + paragraphs 001-003) - crime-doc motion graphics (akron_gfx.js) mixed with clean footage.
Per-sentence design: every sentence of the script gets footage/graphic that says the same thing. Original-sound clips only are captioned.
usage: WORK=/tmp/w CLEAN=/dir/with/partN_clean.mp4 B4=/dir/with/s1.mp4,s2.mp4 python akron_build5.py OUT.mp4 [sections...]"""
import subprocess, sys, os, json, hashlib, textwrap, numpy as np, wave
from concurrent.futures import ThreadPoolExecutor
OUT = sys.argv[1]; W = os.environ.get('WORK', '/tmp/akf/b5'); os.makedirs(W, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
A = '/home/user/Negin/assets/stranger-files/akron/'; V = A + 'voice/lines/'
CL = os.environ.get('CLEAN', '/tmp/akf') + '/part%d_clean.mp4'
B4 = os.environ.get('B4', '/tmp/akf/b4')
F_SANS = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
CROP = 'crop=1805:1015:57:0,scale=1920:1080:flags=lanczos'   # drops bottom 6% (YouTuber caption-bar edge)
GRADE = 'eq=saturation=0.80:contrast=1.08:brightness=-0.03,vignette=PI/5,noise=alls=3:allf=t'
ENC = ['-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-ac', '2']
SR = 44100; GAP = 0.45
NODE_ENV = dict(os.environ, NODE_PATH=subprocess.check_output(['npm', 'root', '-g']).decode().strip())
def run(cmd): subprocess.run(cmd, check=True)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

# ---------- sfx ----------
def wavout(path, a):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
def sfx(kind, rng):
    if kind == 'click':
        n = int(.03 * SR); env = np.exp(-np.linspace(0, 9, n)); return ((rng.standard_normal(n) * .55 + np.sin(2 * np.pi * 180 * np.arange(n) / SR) * .6) * env * .35).astype(np.float32)
    if kind == 'thump':
        n = int(.6 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * (70 - 35 * t) * t) * np.exp(-t * 6) * .9 + rng.standard_normal(n) * np.exp(-t * 40) * .25).astype(np.float32)
    if kind == 'whoosh':
        n = int(.55 * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); k = np.hanning(n)
        y = np.convolve(x, np.ones(40) / 40, 'same') * k; return (y * 1.4).astype(np.float32)
    if kind == 'tick':
        n = int(.02 * SR); env = np.exp(-np.linspace(0, 8, n)); return (np.sin(2 * np.pi * 1400 * np.arange(n) / SR) * env * .3).astype(np.float32)
    if kind == 'riser':
        n = int(2.0 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * (80 + 160 * t ** 2) * t) * (t / 2) ** 2 * .35).astype(np.float32)
def sfx_track(events, total, seed=1):
    rng = np.random.default_rng(seed); a = np.zeros(int(total * SR) + SR, np.float32)
    for t, k in events:
        s = sfx(k, rng); i = int(t * SR)
        if i < len(a) - len(s): a[i:i + len(s)] += s
    p = f'{W}/sfx_{hashlib.md5(str(events).encode()).hexdigest()[:8]}.wav'; wavout(p, a[:int(total * SR)]); return p
def typed_clicks(t0, n, cps):  # one click per typed char
    return [(t0 + i / cps, 'click') for i in range(n)]

# ---------- graphics (cached PNG sequences) ----------
def gfx(kind, spec, d):
    key = hashlib.md5(json.dumps([kind, spec, d], sort_keys=True).encode()).hexdigest()[:10]; out = f'{W}/g_{kind}_{key}'
    if not os.path.isdir(out) or len(os.listdir(out)) < int(round(d * 30)):
        sp = out + '.json'; json.dump(spec, open(sp, 'w'))
        subprocess.run(['node', HERE + '/akron_gfx.js', kind, sp, str(d), out], check=True, env=NODE_ENV, stdout=subprocess.DEVNULL)
    return out

RAW = os.environ.get('CLEAN', '/tmp/akf') + '/part%d_raw.mov'
RAWCROP = {2: 'crop=466:262:111:80', 9: 'crop=466:262:111:80'}   # her small-layout parts; others 1036x720 (card region minus 3% edges / 6% bottom caption bar)
def clip(part, start, d, zoom, out, slow=1.0):
    vf = RAWCROP.get(part, 'crop=662:372:187:124') + ',scale=1920:1080:flags=lanczos,hqdn3d=1.2:1.2:4:4,unsharp=7:7:0.9'
    if slow != 1.0: vf += f',setpts={slow}*PTS,minterpolate=fps=30:mi_mode=blend'
    if zoom: vf += ",fps=30,scale=w='trunc(1920*min(1.08,1+0.0004*n)/2)*2':h='trunc(1080*min(1.08,1+0.0004*n)/2)*2':eval=frame,crop=1920:1080"
    vf += ',fps=30,' + GRADE + ',format=yuv420p'
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', f'{d / slow:.3f}', '-i', RAW % part, '-an', '-vf', vf, '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', out])
def still(path, d, out, mode=0):
    # Ken Burns on a still: mode 0 push-in, 1 pan right, 2 pan left
    if mode == 0: cr = f"crop=1920:1080:x='(iw-1920)/2':y='(ih-1080)/2'"; sc = f"scale=w='trunc(1920*(1.0+0.10*t/{d})/2)*2':h='trunc(1080*(1.0+0.10*t/{d})/2)*2':eval=frame"
    else: sc = 'scale=2150:1210'; cr = f"crop=1920:1080:x='(iw-1920)*{'t/'+str(d) if mode==1 else '(1-t/'+str(d)+')'}':y='(ih-1080)/2'"
    run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '30', '-t', f'{d:.3f}', '-i', path, '-vf', f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,{sc},{cr},fps=30,{GRADE},format=yuv420p", '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', out])
def card_clip(kind, spec, d, out):
    g = gfx(kind, spec, d)
    run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', g + '/%04d.png', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', out])

def section(vid, base, overlays, events, voice=True, extra_vf='null'):
    """base: [('f',part,start,dur,zoom) | ('g',kind,spec,dur)]; overlays: [(kind,spec,start,dur)] (spec times relative to overlay start);
    events: sfx [(t,kind)] in section time."""
    if os.path.exists(f'{W}/s_{vid}.mp4') and not os.environ.get('FORCE'): return f'{W}/s_{vid}.mp4'
    vd = dur(V + vid + '.mp3') + GAP if voice else None
    tot = sum(b[3] for b in base)
    if voice and abs(tot - vd) > .06:  # stretch the last footage item so the base matches the voice
        for i in range(len(base) - 1, -1, -1):
            if base[i][0] == 'f':
                b = list(base[i]); b[3] += vd - tot; base[i] = tuple(b); break
    segs = []
    for n, b in enumerate(base):
        o = f'{W}/{vid}_b{n}.mp4'
        if b[0] == 'f': clip(b[1], b[2], b[3], b[4], o, b[5] if len(b) > 5 else 1.0)
        elif b[0] == 'i': still(b[1], b[3], o, b[4] if len(b) > 4 else 0)
        else: card_clip(b[1], b[2], b[3], o)
        segs.append(o)
    lst = f'{W}/{vid}_l.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for x in segs))
    bv = f'{W}/{vid}_base.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', bv])
    cur = bv
    for k, (kind, spec, st, d) in enumerate(overlays):
        g = gfx(kind, spec, d); o = f'{W}/{vid}_o{k}.mp4'
        run(['ffmpeg', '-v', 'error', '-y', '-i', cur, '-itsoffset', f'{st}', '-framerate', '30', '-i', g + '/%04d.png',
             '-filter_complex', '[0:v][1:v]overlay=0:0:eof_action=pass:format=auto,format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-r', '30', o])
        cur = o
    total = vd
    sp = sfx_track(events, total)
    out = f'{W}/s_{vid}.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-i', cur, '-i', V + vid + '.mp3', '-i', sp, '-filter_complex', '[1:a]apad[v];[2:a]volume=0.7[b];[v][b]amix=inputs=2:duration=first:normalize=0[a]',
         '-map', '0:v', '-map', '[a]', '-vf', extra_vf, '-t', f'{total:.3f}'] + ENC + [out])
    return out

# ---------- opening: hook (reused), typed card (reused), Sarah clip with red callout ----------
def cap(text, t0, t1, y='h-270'):
    t = '\n'.join(textwrap.wrap(text, 30)).replace("'", '\u2019').replace(':', '\\:')
    return (f"drawtext=fontfile={F_SANS}:text='{t}':fontcolor=white:fontsize=66:line_spacing=8:x=(w-text_w)/2:y={y}:box=1:boxcolor=black:boxborderw=26:enable='between(t,{t0},{t1})'")
def sarah_clip():
    fc = ('[0:v]split=3[a][b][c];[a]trim=0:1.70,setpts=PTS-STARTPTS[v0];[b]trim=1.60:1.634,setpts=PTS-STARTPTS,loop=loop=6:size=1:start=0[v1];'
          '[c]trim=1.933:7.46,setpts=PTS-STARTPTS[v2];[v0][v1][v2]concat=n=3:v=1:a=0,fps=30,format=yuv420p,' + CROP + ',' + ','.join([
              cap('So I had to come in here. These back doors are locked.', 0.55, 3.0),
              cap('These doors are unlocked. These doors open right here.', 3.1, 5.55),
              cap('It is not normal.', 5.65, 7.1)]) + '[v]')
    base = f'{W}/sarah_base.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-ss', '21.9', '-t', '7.46', '-i', CL % 1, '-filter_complex', fc, '-map', '[v]', '-map', '0:a', '-af', 'afade=t=in:d=0.03,afade=t=out:st=7.38:d=0.08'] + ENC + [base])
    out = f'{W}/s3.mp4'; run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-c', 'copy', out])
    return out


SELECT = sys.argv[2:] or ['all']
ALL = 'all' in SELECT
def want(v): return ALL or v in SELECT
parts = [B4 + '/s1.mp4', B4 + '/s2.mp4']; parts.append(sarah_clip())

PHOTO = A + 'img/benny.jpg'; MAPIMG = A + 'img/akron_map_dark.png'
if want('001'):
    parts.append(section('001',
        [('f', 2, 43.3, 2.7, 0, 1.75), ('f', 1, 112.0, 0.7, 0),
         ('g', 'dossier', {'photo': PHOTO, 'photoLabel': 'BENNY KING', 'rows': [['VICTIM', 'BENNY KING'], ['AGE', '69'], ['RELATION', 'FRIEND OF THE WITNESS', 60], ['FOUND', 'APRIL 8, 2020']], 'stamp': ['VICTIM', 'HOMICIDE', 2.8], 'foot': 'AKRON, OHIO  /  APRIL 2020'}, 5.5),
         ('f', 1, 156.0, 6.0, 0, 3.2), ('f', 1, 211.0, 2.0, 0), ('f', 1, 99.3, 3.53, 0)],
        [('callout', {'t0': .15, 't1': 2.65, 'label': 'SARAH EVANS', 'sub': '911 CALLER', 'side': 'left', 'keys': [[0, 1170, 480, 360, 600], [2.6, 1190, 470, 360, 610]]}, 0.0, 2.7),
         ('bodymap', {'seed': 5, 'overlay': 1}, 8.9, 6.0)], []))
if want('002'):
    parts.append(section('002',
        [('g', 'blame', {'t1': 'NO ONE WOULD TAKE THE BLAME', 't2': '', 'stamp': ['X', '']}, 6.2), ('f', 1, 119.5, 2.9, 0), ('f', 1, 105.0, 1.85, 0)],
        [('stampov', {'t0': .3, 'text': 'UNSOLVED', 'sub': 'APRIL 2020  -  NO ARREST'}, 6.2, 4.75)], []))
if want('003'):
    parts.append(section('003',
        [('g', 'map', {'mapimg': MAPIMG}, 8.6), ('f', 7, 134.0, 3.4, 0), ('f', 7, 138.0, 4.7, 0), ('f', 1, 0.0, 6.87, 0)],
        [('title', {'text': 'SERIAL KILLER?', 'sub': 'THE SAME PATTERN. THE SAME CITY.'}, 8.6, 3.4),
         ('title', {'text': 'NEXT VICTIM?', 'sub': 'NO MERCY'}, 12.0, 4.7),
         ('radar', {'text': 'UNKNOWN SUSPECT  /  LOCATION UNKNOWN'}, 16.7, 6.87)], []))


# ================= paragraphs 004-069 =================
JASON = A + 'img/jason.jpg'; GARY = A + 'img/gary.jpg'; COURT = A + 'img/jason_court.png'
WIN = {(1,99.3):4.0,(1,103.3):4.0,(1,107.3):4.0,(1,223.5):5.0,(1,211.0):4.0,(1,208.0):3.0,(1,191.0):3.0,(1,216.0):2.5,(1,119.5):2.0,(1,122.0):2.0,(1,156.0):2.0,(7,120.0):3.0,(7,134.0):3.0,(2,150.0):3.0,(2,56.0):4.0}
def auto(vid, head, srcs):
    vd = dur(V + vid + '.mp3') + GAP; rem = vd - sum(h[3] for h in head); d = rem / len(srcs); base = list(head)
    for s in srcs:
        if s[0] == 'i': base.append(('i', s[1], None, d, s[2] if len(s) > 2 else 0))
        else:
            w = WIN.get((s[0], s[1]), 4.2); slow = max(1.0, d / (w - 0.25)); base.append(('f', s[0], s[1], d, 0, round(slow, 3)))
    return base
def T(text, st, d, sub='', size=None):
    sp = {'text': text}
    if sub: sp['sub'] = sub
    if size: sp['size'] = size
    return ('title', sp, st, d)
def DOS(photo, rows, stamp, d, tab=None, label=None, foot='AKRON, OHIO  /  2020'):
    sp = {'rows': rows, 'foot': foot}
    if photo: sp['photo'] = photo
    if label: sp['photoLabel'] = label
    if stamp: sp['stamp'] = stamp
    if tab: sp['tab'] = tab
    return ('g', 'dossier', sp, d)
def MD(text, sub, d): return ('g', 'mapdate', {'mapimg': MAPIMG, 'text': text, 'sub': sub}, d)
def P(vid, head, srcs, ovl):
    if want(vid): parts.append(section(vid, auto(vid, head, srcs), ovl, []))

ST = [(1,99.3),(1,103.3),(1,107.3)]; HD = (1,223.5); GL = (1,211.0); WI = (1,208.0); BW = (1,191.0); C2 = (1,216.0); KI = (1,119.5); STAIR = (1,122.0); BED = (1,156.0)
DK = [(7,96.0),(7,100.0),(7,104.0),(7,108.0),(7,112.0),(7,116.0)]; OF = (7,120.0); N7 = (7,134.0); DR = [(7,138.0),(7,142.0)]
JU3 = [(3,120.0),(3,128.0),(3,144.0),(3,168.0),(3,176.0),(3,184.0),(3,200.0),(3,208.0),(3,224.0),(3,232.0)]
JU5 = [(5,8.0),(5,16.0),(5,48.0),(5,56.0),(5,64.0),(5,72.0),(5,80.0)]
SA6 = [(6,8.0),(6,16.0),(6,24.0),(6,40.0),(6,56.0),(6,64.0),(6,72.0),(6,80.0),(6,88.0),(6,112.0),(6,120.0),(6,128.0),(6,136.0)]
PAT = [(2,256.0),(2,264.0),(2,272.0),(2,280.0),(2,336.0)]
JI = [(9,272.0),(9,328.0),(9,368.0),(9,392.0),(9,400.0),(9,136.0),(9,152.0),(9,168.0),(9,176.0),(9,184.0),(9,192.0),(9,200.0),(9,216.0),(9,240.0)]
P8E = [(8,0.0),(8,5.0),(8,10.0)]; P8I = [(8,32.0),(8,36.0),(8,40.0)]; P8S = [(8,48.0),(8,52.0),(8,56.0)]; P8T = [(8,88.0),(8,92.0),(8,104.0)]; P8C = [(8,112.0),(8,116.0),(8,120.0),(8,128.0),(8,144.0)]; P8O = [(8,152.0),(8,160.0),(8,168.0),(8,184.0),(8,192.0),(8,200.0)]
CCTV = [(7,16.0),(7,24.0),(7,32.0)]; GAS = [(7,360.0),(7,364.0),(7,368.0)]; CAR = [(7,376.0),(7,380.0),(7,407.0)]; NB7 = [(7,152.0),(7,168.0),(7,184.0),(7,200.0),(7,208.0)]; NT7 = [(7,224.0),(7,232.0),(7,288.0),(7,296.0)]; EX7 = [(7,488.0),(7,496.0),(7,504.0)]
HUM = [(2,150.0),(2,208.0),(3,190.0),(6,174.0)]

P('004', [MD('AKRON, OHIO', 'APRIL 8, 2020', 5.0)], [HD, DK[1]], [T('911 CALL', 5.5, 3.3, 'A WOMAN IN SHOCK', 100)])
P('005', [], ST + [HD], [T('GROUND FLOOR', 7.0, 3.6, 'EVERY CABINET DOOR OPEN', 100)])
P('006', [], [STAIR, OF, DK[2]], [T('THE BEDROOM', 4.5, 3.6, 'BENNY KING, 69', 100)])
P('007', [DOS(BPH := PHOTO, [['VICTIM','BENNY KING'],['AGE','69'],['WOUNDS','33 STAB WOUNDS',70],['WEAPON','LARGE KNIFE']], ['AUTOPSY','CONFIRMED',2.8], 7.0, 'AUTOPSY', 'BENNY KING')], [BED, DK[4]], [])
P('008', [], [BED, DK[0], DK[4], BW], [T('EVIDENCE', 3.0, 3.6, 'BEDROOM WALL / FLOOR / BED', 110), T('ATTACKED IN HIS SLEEP?', 11.0, 4.5, 'NECK AND UPPER HEAD', 84)])
P('009', [], [DK[1], GL, OF, WI, DK[4], BW], [T('DEFENSIVE WOUNDS', 1.0, 3.8, 'HIS HANDS WERE WOUNDED', 90), T('THE CRIME SCENE', 8.0, 3.6, 'EXAMINED INCH BY INCH', 100), T('A FEW WEEKS LATER', 17.8, 4.5, 'SAME CITY. SAME METHOD.', 90)])
P('010', [], [KI, BW, GL], [T('EVERY CABINET OPEN', 1.0, 4.0, 'BUT NOTHING MISSING', 90)])
P('011', [], [HD, ST[0], DK[2], C2], [T('THE KEY WITNESS', 8.0, 4.5, 'WHAT SHE SAID CHANGED EVERYTHING', 100)])
P('012', [], [ST[1], ST[2], HD], [T('MORNING VISIT', 1.0, 4.0, 'DOORS LOCKED / ALL NORMAL', 100)])
P('013', [], [ST[0], HD, DK[0], DK[2], KI], [T('AROUND NOON', 2.0, 3.6, 'FRONT + BACK DOORS OPEN', 100), T('911', 13.5, 3.6, 'CALLED RIGHT AWAY', 120)])
P('014', [DOS(None, [['SUSPECT 1','JUSTIN'],['SUSPECT 2','JOHNNY'],['RELATION','BENNY\'S BROTHERS',64],['HISTORY','ARGUMENTS / HUNTING RIFLE',56]], ['SUSPECTS','',2.8], 6.5, 'SUSPECTS')], [(2,56.0), JU3[0], JU3[1]], [T('THE HUNTING RIFLE', 8.0, 3.6, 'HE THREW THEM OUT', 100)])
P('015', [], [JU3[3], JU3[4], JU3[5], JU3[6]], [T('JUSTIN', 0.3, 3.5, 'BENNY\'S BROTHER', 130), T('GROWING SUSPICION', 9.0, 4.0, 'RUMOR: SOLD A BELONGING FOR DEBT', 84)])
P('016', [], [ST[1], (2,208.0)], [T('SUSPICIOUS CAR', 1.5, 4.0, 'DRIVER: WHITE MAN', 100)])
P('017', [], [(2,208.0), (3,190.0), (2,150.0), NT7[3]], [T('GOLD HUMMER', 0.5, 4.0, '12 NOON / NEVER SEEN HERE BEFORE', 120), T('THE DRIVER', 9.0, 4.5, 'ABOUT 30 / BROWN HAIR / FACE NOT SEEN', 120)])
P('018', [], [(2,160.0), (3,190.0), (6,174.0), (2,150.0)], [T('NICKNAME: JAYBIRD', 13.0, 4.5, 'THE MAN WHO DROVE A HUMMER', 100)])
P('019', [DOS(None, [['SUSPECT','JUSTIN'],['SUSPECT','JOHNNY'],['SUSPECT','JAYBIRD'],['SUSPECT 4','SARAH EVANS']], ['SUSPECTS','',2.8], 8.0, 'SUSPECT LIST')], [PAT[0], PAT[1], PAT[2]], [T('PATRICIA', 8.5, 3.6, 'BENNY\'S DAUGHTER', 130), T('SHE SUSPECTED ONLY ONE', 17.0, 4.5, 'THE WOMAN WHO CALLED 911', 80)])
P('020', [], [PAT[2], PAT[3], HD, SA6[1]], [T('BILLS UNPAID', 2.0, 4.0, 'MORE MONEY TAKEN THAN PAID', 100), T('BETRAYAL OF TRUST', 12.0, 4.0, 'STEALING FROM A 69-YEAR-OLD?', 90)])
P('021', [], [(2,360.0), GL, KI], [T('CASH IN A CONTAINER', 1.0, 4.5, 'ONE KITCHEN CABINET', 100)])
P('022', [], [KI, BW, SA6[3], SA6[9]], [T('MOTIVE?', 2.5, 3.6, 'THE MISSING MONEY', 130), T('NOT SO FAST', 13.0, 4.0, 'OTHER EVIDENCE POINTS AWAY', 110)])
P('023', [('g','blame',{'t1':'FOUR SUSPECTS','t2':'','stamp':['?','']},6.0)], [SA6[0], SA6[2]], [T('DAYS. OR WEEKS.', 7.0, 4.5, 'THE KILLER COULD STRIKE AGAIN', 100)])
P('024', [], JU3[:4] + JU5[:2], [T('JAYBIRD?', 4.0, 3.8, 'TWO MEN. ONE NICKNAME.', 120), T('JUSTIN TAKEN IN', 14.0, 4.0, 'QUESTIONED AT THE STATION', 100)])
P('025', [], JU3[5:10], [T('JOHNNY', 0.3, 3.5, 'BENNY\'S OTHER BROTHER', 130), T('THE FIGHT', 10.0, 4.0, 'DAYS BEFORE THE MURDER', 120)])
P('026', [], [JU3[0], JU3[3], JU5[2], JU5[3], JU5[4]], [T('45 MINUTES ALONE', 1.0, 4.0, 'THE INTERROGATION ROOM', 100)])
P('027', [], [JU3[2], JU3[4], JU3[6], JU3[9]], [T('HIS OLDER BROTHER', 2.5, 4.0, 'LIKE A FATHER TO HIM', 100)])
P('028', [], JU3[3:4] + JU5[:2] + JU5[2:5], [T('BODY LANGUAGE', 1.0, 4.5, 'CALM / EYE CONTACT / COOPERATIVE', 100), T('NEVER OWNED A GOLD HUMMER', 15.0, 4.5, 'NEVER SAT IN ONE', 72)])
P('029', [], [JU5[4], JU5[5], JU3[5], JU3[7], JU3[8], JU3[9]], [T('WHO KILLED YOUR BROTHER?', 10.0, 4.0, '', 78), T('HIS ANSWER', 16.0, 3.5, 'THE ONLY PERSON: SARAH', 120)])
P('030', [], SA6[0:4], [T('EVERYONE SAYS', 2.0, 4.0, 'JOHNNY / PATRICIA / JUSTIN', 110)])
P('031', [DOS(None, [['DATE','APRIL 14, 2020'],['DAY','6 DAYS AFTER THE MURDER',56],['LOCATION','POLICE STATION'],['SUBJECT','SARAH EVANS']], ['INTERVIEW','',2.8], 6.5, 'INTERVIEW')], [SA6[1], SA6[4], SA6[5]], [])
P('032', [], SA6[3:9], [T('I DID NOT KILL BENNY', 12.0, 4.5, 'I DID NOT TAKE THE MONEY', 84), T('WHO ELSE KNEW?', 20.0, 4.0, 'HIS DAUGHTER? HIS BROTHERS?', 100)])
P('033', [], SA6[9:13], [T('HER SON', 9.0, 4.5, 'JUST RELEASED FROM PRISON', 130)])
P('034', [], [SA6[12], SA6[11], SA6[10], SA6[9], SA6[4]], [T('RED FLAGS', 1.0, 4.5, 'FAST BREATHING / VISIBLE STRESS', 120)])
P('035', [DOS(JASON, [['PERSON OF INTEREST','JASON SHOCKLEY',72],['RELATION','SARAH\'S SON'],['HISTORY','THEFT / JUST RELEASED',64],['LOCATION','UNKNOWN']], ['UNKNOWN','LOCATION',2.8], 8.0, 'PERSON OF INTEREST', 'JASON SHOCKLEY')], [HD, DK[0], ST[0]], [])
P('036', [], CCTV + [(7,0.0)], [T('THE INMATE', 1.0, 4.0, 'KNEW JASON / PHONE CALLS', 110)])
P('037', [], CCTV + [(7,0.0)], [T('THEY WERE ARGUING', 6.0, 4.5, 'ABOUT THE KILLING OF BENNY KING', 100), T('HE DID NOT HEAR EVERYTHING', 15.0, 4.5, '', 72)])
P('038', [DOS(JASON, [['SUBJECT','JASON SHOCKLEY'],['ACTION','PHOTO RELEASED TO MEDIA',60],['REQUEST','CALL POLICE IF SEEN'],['RISK','COULD STRIKE AGAIN',72]], ['WANTED','',2.8], 6.5, 'PRESS RELEASE', 'JASON SHOCKLEY')], [(7,56.0), NT7[0], NT7[1]], [T('ANOTHER LIFE AT RISK', 12.0, 4.5, '', 90)])
P('039', [MD('MAY 21, 2020', '43 DAYS AFTER BENNY', 5.5)], DR + [N7], [T('911 CALL', 6.0, 3.5, 'SOMETHING SUSPICIOUS', 110), T('NO ANSWER', 13.0, 4.0, 'POLICE BREAK DOWN THE DOOR', 100)])
P('040', [DOS(GARY, [['VICTIM','GARY BALLIS'],['AGE','68'],['WOUNDS','20+ STAB WOUNDS',70],['FOUND','MAY 21, 2020']], ['VICTIM','HOMICIDE',2.8], 7.0, 'VICTIM 2', 'GARY BALLIS')], [DR[0], (7,216.0)], [])
P('041', [], NB7, [T('THE NEIGHBOR', 0.5, 4.0, 'LAST SEEN: A FEW DAYS AGO', 120), T('GARY\'S CAR', 14.0, 4.0, 'GONE FROM THE YARD', 120)])
P('042', [], NT7 + NB7[:3], [T('NO ONE KNEW HIM', 8.0, 4.0, 'A YOUNG MAN SEEN FROM A DISTANCE', 100), T('DESCRIPTION', 18.0, 4.5, 'WHITE MAN / AGE 28 TO 30', 120)])
P('043', [], CAR + [(7,408.0)], [T('GARY NEVER LENT HIS CAR', 1.5, 5.0, '', 78), T('FIND THE CAR. FIND THE KILLER.', 11.0, 4.5, '', 70)])
P('044', [], GAS + [(7,372.0)], [T('GAS STATION, AKRON', 1.0, 4.0, 'SURVEILLANCE FOOTAGE: LOW QUALITY', 100)])
P('045', [], CCTV + [(7,56.0)], [T('ANONYMOUS CALLER', 1.0, 4.5, 'IDENTITY PROTECTED', 110), T('TWO CASES. ONE KILLER?', 12.0, 4.5, '', 84)])
P('046', [DOS(JASON, [['SUBJECT','JASON SHOCKLEY'],['RELATION','SARAH\'S SON'],['SEEN','IN A CAR MATCHING GARY\'S',58],['SOURCE','WITNESS CALLED POLICE',64]], ['TIP','',2.8], 7.5, 'WITNESS TIP', 'JASON SHOCKLEY')], CAR, [])
P('047', [('g','map',{'mapimg': MAPIMG}, 8.6)], EX7 + [(8,0.0)], [T('NEXT VICTIM?', 17.0, 4.5, 'STILL FREE', 120)])
P('048', [], [(7,56.0), GAS[0], GAS[1], GAS[2]], [T('BANK CARDS STOLEN', 1.0, 4.5, 'USED TO PAY FOR GAS', 100), T('STILL NOT PROOF', 9.5, 4.0, '', 100)])
P('049', [], [(7,426.0), CCTV[0], CCTV[1], CCTV[2]], [T('WITNESS ID', 2.0, 4.5, 'SOME SURE / SOME NOT', 120)])
P('050', [], P8E + EX7[:2], [T('THE TIP', 4.0, 4.5, 'FROM HIS OWN MOTHER', 130), T('ABANDONED HOUSE', 12.0, 4.0, '', 110)])
P('051', [], EX7, [T('ABANDONED HOUSE', 1.5, 4.5, 'JASON IS LIVING HERE', 110)])
P('052', [], [(5,144.0)] + P8I + P8S[:2], [T('EVERY SOUND ECHOES', 1.0, 4.5, 'ARMED AND DANGEROUS?', 100), T('ONE LOCKED DOOR', 15.0, 4.0, 'UPSTAIRS', 120)])
P('053', [], P8T + P8C[:2], [T('JASON SHOCKLEY ARRESTED', 1.5, 4.5, '', 84), T('FOUND IN THAT ROOM', 12.0, 5.0, 'BANK CARDS + LARGE KNIVES', 100)])
P('054', [], JI[0:4] + [(9,136.0)], [T('JASON SHOCKLEY', 0.3, 4.0, 'INTERROGATION', 130), T('NO DIRECT EVIDENCE', 6.5, 4.5, 'THEY NEED A CONFESSION', 100)])
P('055', [], JI[5:9], [T('GARY', 9.0, 4.5, 'HIS MOTHER WORKED AT GARY\'S HOUSE', 120)])
P('056', [], JI[9:13], [T('HE LENT ME HIS CAR', 1.5, 4.5, '', 90), T('NEIGHBORS: HE NEVER DID', 9.5, 4.5, '', 72)])
P('057', [], JI[2:8], [T('TRAP #1', 1.0, 5.0, 'TIME OF DEATH = TIME HE HAD THE CAR', 120)])
P('058', [], JI[4:11], [T('NO REACTION', 5.0, 4.5, 'GARY WAS KILLED IN HIS OWN HOME', 120), T('SLIP #2', 19.0, 4.5, 'HOW DID YOU USE THE CARDS?', 120)])
P('059', [], JI[5:13], [T('LOSING CONFIDENCE', 1.0, 5.0, 'SHAKING / SWEATING / FAST BREATHING', 100), T('DNA UNDER GARY\'S FINGERNAILS', 16.0, 5.0, 'CONFESS OR FACE THE HARSHEST SENTENCE', 74)])
P('060', [], [(8,248.0),(8,272.0),(8,296.0),(9,232.0),(9,240.0),(9,248.0)], [T('TURN OFF THE RECORDER', 3.0, 5.0, '', 84), T('THE CAMERA KEPT RECORDING', 12.0, 5.0, 'HIS VOICE AND IMAGE', 80)])
P('061', [], [(9,256.0),(9,264.0),(9,272.0),(9,328.0),(9,336.0),(9,352.0),(9,360.0),(9,368.0),(9,376.0)], [T('CONFESSION', 5.0, 5.0, 'GARY BALLIS', 130), T('SELF-DEFENSE?', 21.0, 5.5, '20+ STAB WOUNDS', 120)])
P('062', [], [(9,392.0),(9,400.0),(9,440.0),(9,312.0)], [T('I DID NOT KILL BENNY', 4.0, 5.0, '', 90)])
P('063', [], P8O[:3], [T('HELD UNTIL TRIAL', 1.0, 5.0, 'AKRON POLICE CHIEF: BOTH CASES', 100)])
P('064', [DOS(JASON, [['DEFENDANT','JASON SHOCKLEY'],['DATE','MARCH 2, 2022'],['CHARGES','2 COUNTS OF MURDER',64],['COURT','AKRON, OHIO']], ['COURT','2022',2.8], 7.0, 'COURT', 'JASON SHOCKLEY')], [('i', COURT, 0), ('i', COURT, 1)], [T('PHOTO: CLEVELAND19.COM', 8.5, 3.5, '', 48)])
P('065', [], [DK[0], DK[1], DK[2], STAIR, DK[4], DK[5], BED], [T('THE PLAN', 1.0, 5.0, 'A COPY OF SARAH\'S KEY', 120), T('MORNING OF APRIL 8, 2020', 10.0, 5.0, 'A STOLEN GOLD HUMMER', 80), T('THE STAIRS', 18.0, 4.5, 'BENNY PUSHED BACK', 120), T('33 STAB WOUNDS', 24.0, 5.0, 'NECK / HEAD / STOMACH', 110)])
P('066', [], [JI[0], JI[1], CAR[0], CAR[1], JI[2], JI[3]], [T('KNIFE TO HIS THROAT', 2.0, 5.0, '', 90), T('PIN CODES TAKEN BY FORCE', 10.0, 5.0, '', 70), T('20+ STAB WOUNDS', 17.5, 4.5, 'THE SAME KNIFE', 110)])
P('067', [DOS(JASON, [['HEARING','SENTENCING'],['DATE','APRIL 18, 2022'],['SENTENCE','LIFE IN PRISON'],['PAROLE','POSSIBLE AFTER 25 YEARS',56]], ['LIFE','SENTENCE',2.8], 8.0, 'SENTENCING', 'JASON SHOCKLEY')], [('i', COURT, 2), ('i', COURT, 1), ('i', COURT, 0)], [('stampov', {'t0': .3, 'text': 'LIFE IN PRISON', 'sub': 'PAROLE POSSIBLE AFTER 25 YEARS'}, 12.0, 5.0), T('I TRULY REGRET IT', 20.0, 4.5, '', 90)])
P('068', [], PAT, [T('THE DAUGHTERS', 1.0, 4.5, 'BENNY AND GARY', 120), T('PATRICIA', 9.0, 4.0, 'BENNY\'S DAUGHTER', 130)])
P('069', [], PAT + [(2,344.0)], [T('NO PUNISHMENT CAN GIVE IT BACK', 17.0, 8.0, 'WHAT YOU TOOK FROM US', 70)])

if os.environ.get('NOFINAL'): sys.exit(0)
lst = W + '/final.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for x in parts))
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11'] + ENC + ['-profile:v', 'high', '-level', '4.1', '-movflags', '+faststart', OUT])
print('ok', dur(OUT))
