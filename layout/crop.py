import cv2,numpy as np
for p in ('channel','array','core'):
    for s in ('top','bot','persp'):
        im=cv2.imread(f'/opt/k10/p/{p}/r_{s}.png',-1); a=im[...,3:].astype(np.float32)/255; m=im[...,3]>200; im=(im[...,:3]*a+255*(1-a)).astype(np.uint8)
        ys,xs=np.nonzero(m); im=im[max(0,ys.min()-25):ys.max()+25,max(0,xs.min()-25):xs.max()+25]; cv2.imwrite(f'/home/claude/ppar/pics/{p}_{s}.png',im)
