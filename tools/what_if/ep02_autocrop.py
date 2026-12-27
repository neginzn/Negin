"""propose crop windows (cx,cy,zoom in 0..1 image coords) for long shots using Lab frequency-tuned saliency"""
import cv2, numpy as np, json, sys, os
IMG='/home/user/Negin/assets/what-if/shots/ep02/'
def peaks(sid, n=3, zoom=1.7):
    im=cv2.imread(IMG+sid+'.jpg'); im=cv2.resize(im,(640,360)); lab=cv2.cvtColor(cv2.GaussianBlur(im,(0,0),3),cv2.COLOR_BGR2LAB).astype(np.float32)
    sal=np.linalg.norm(lab-lab.reshape(-1,3).mean(0),axis=2)
    # favour centre a little and skin/white characters? keep plain
    sal=cv2.GaussianBlur(sal,(0,0),25)
    ww=int(640/zoom); hh=int(360/zoom); out=[]
    s=sal.copy()
    for _ in range(n):
        # best window by integral sum
        ii=cv2.integral(s)
        best=None
        for y in range(0,360-hh+1,10):
            for x in range(0,640-ww+1,10):
                v=ii[y+hh,x+ww]-ii[y,x+ww]-ii[y+hh,x]+ii[y,x]
                if best is None or v>best[0]: best=(v,x,y)
        _,x,y=best; out.append(((x+ww/2)/640,(y+hh/2)/360,zoom))
        s[max(0,y-hh//4):y+hh+hh//4, max(0,x-ww//4):x+ww+ww//4]=0
    return out
if __name__=='__main__':
    ids=sys.argv[1:]
    print(json.dumps({i:peaks(i) for i in ids}))
