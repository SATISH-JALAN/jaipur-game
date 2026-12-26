"""Records the voices. Needs kokoro-onnx, soundfile, ffmpeg and the two model files (see README).
python record.py MODEL_DIR lines.json OUT_DIR part parts"""
import sys,os,json,subprocess,io,numpy as np,soundfile as sf,onnxruntime as ort
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kokoro_onnx import Kokoro;from accent import make
mdl,lines,out,part,parts=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
# blend of speakers, pace, pitch
V={'m1':('am_michael:.5 hm_omega:.5',1,1),'m2':('am_puck:.6 hm_psi:.4',1.02,1.02),'m3':('bm_george:.5 hm_omega:.5',.95,.95),'m4':('am_fenrir:.6 hm_psi:.4',1.03,.98),
 'w1':('af_kore:.75 hf_alpha:.25',.96,1),'w2':('af_heart:.75 hf_beta:.25',.97,.98),'w3':('bf_emma:.75 hf_alpha:.25',.93,.94),'w4':('af_sarah:.75 hf_beta:.25',1,1.04),'k1':('af_sky:.6 am_puck:.4',1,1.27),'k2':('af_bella:.6 af_sky:.4',.98,1.2),
 'kishan':('am_onyx:.5 hm_omega:.5',.88,.95),'rukhsana':('af_nicole:.2 af_kore:.55 hf_alpha:.25',.88,.93),'meher':('af_sky:.7 af_bella:.3',1,1.2),'yusuf':('bm_lewis:.55 hm_psi:.45',.86,.95),'imran':('am_liam:.6 hm_psi:.4',1,1.02),'devi':('bm_daniel:.55 hm_omega:.45',.86,.89),
 'aarti':('bf_isabella:.8 hf_beta:.2',.96,1),'nalini':('bf_emma:.55 af_heart:.3 hf_alpha:.15',.88,.91),'gopal':('bm_fable:.6 hm_omega:.4',.92,.93),'savitri':('af_alloy:.7 hf_beta:.3',.9,.92),'harish':('am_echo:.6 hm_psi:.4',1.06,1.03),'bunty':('am_onyx:.35 am_fenrir:.25 hm_omega:.4',.98,.9),'monty':('am_puck:.45 hm_psi:.55',1.08,1.08),'bhola':('am_adam:.5 hm_omega:.5',.88,.93)}
def key(t):
    h=2166136261
    for c in t: h=((h^ord(c))*16777619)&0xffffffff
    d='0123456789abcdefghijklmnopqrstuvwxyz';s=''
    while h: s=d[h%36]+s;h//=36
    return s or '0'
if __name__=='__main__':
    o=ort.SessionOptions();o.intra_op_num_threads=4
    k=Kokoro.from_session(ort.InferenceSession(mdl+'/kokoro-v1.0.onnx',o,providers=['CPUExecutionProvider']),mdl+'/voices-v1.0.bin');say=make(lambda t,l:k.tokenizer.phonemize(t,l));st={}
    for v,(mix,sp,pi) in V.items(): st[v]=sum(k.get_voice_style(a.split(':')[0])*float(a.split(':')[1]) for a in mix.split())
    todo=json.load(open(lines,encoding='utf8'))[part::parts]
    for n,(v,t) in enumerate(todo):
        f=f'{out}/{v}/{key(t)}.mp3'
        if os.path.exists(f): continue
        os.makedirs(os.path.dirname(f),exist_ok=True);_,sp,pi=V[v]
        x,sr=k.create(say(t),voice=st[v],is_phonemes=True,speed=sp*(1.1 if t.endswith('!') else 1)/pi)
        if pi!=1: x=np.interp(np.arange(0,len(x)-1,pi),np.arange(len(x)),x)
        e=np.abs(x)>.012;i=np.flatnonzero(e)
        if len(i): x=x[max(0,i[0]-600):i[-1]+1800]
        loud=np.sqrt(np.mean(x[np.abs(x)>.02]**2)) if len(i) else 1;x=np.tanh(x*(.16/loud)*.9)/.9
        b=io.BytesIO();sf.write(b,x,sr,format='WAV',subtype='PCM_16')
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i','-','-codec:a','libmp3lame','-b:a','48k','-ac','1',f+'.tmp.mp3'],input=b.getvalue(),check=True);os.replace(f+'.tmp.mp3',f)
        if n%50==0: print(part,n,len(todo),flush=True)
    print('done',part)
