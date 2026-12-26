import numpy as np
def jaw(P,top,lips,ears):
    x,y,h=P[:,0],P[:,1],top-P[:,2];y0=P[h<.27][:,1].min();hd=h<.27
    m=np.where(hd&(h>.135)&(y<0)&(y>-.24),1,0)*np.clip((h-.135)/.02,0,1)*np.clip((.245-h)/.03,0,1);ck=np.clip((h-(.165-np.clip((np.abs(x)-.045)/.03,0,1)*.05))/.02,0,1)
    m=m*np.maximum(ck,(np.abs(x)<.032)*(h>.142)*.9);m[list(lips)]=0;m[list(ears)]=0;return m
