"""Records the narration of the film with Google's Gemini voices, in a few long takes, and cuts it into lines that fit the picture.
python tools/voice/google.py WORK voices | take NAME VOICE ids... | cut NAME ids... | fit | hear
The key is read from WORK/google-key.txt and is only ever sent to Google; it is never printed."""
import sys,json,base64,subprocess,pathlib,time,urllib.request,urllib.error,numpy as np
W=pathlib.Path(sys.argv[1]);HERE=pathlib.Path(__file__).parent;API='https://generativelanguage.googleapis.com/v1beta/';SR=24000
STYLE={'N':'an old Indian chai seller from Jaipur telling a true story to friends at his stall: warm, dry humour, unhurried but lively, clear, close to the microphone, with a small smile','A':'a careful Indian woman who has just proved something important: calm, certain, quietly triumphant'}
def call(path,body=None):
    k=(W/'google-key.txt').read_text(encoding='utf-8-sig').strip();q=urllib.request.Request(API+path,data=json.dumps(body).encode() if body else None,headers={'x-goog-api-key':k,'Content-Type':'application/json'})
    try:return json.loads(urllib.request.urlopen(q,timeout=170).read())
    except urllib.error.HTTPError as e:print('Google said',e.code,e.read().decode('utf8','replace').replace(k,'[key]')[:700]);sys.exit(1)
lines=lambda:json.loads(subprocess.run(['node',str(HERE.parent/'film/cut.js')],capture_output=True).stdout.decode('utf8'))['VOICE']
def wav(f,rate=SR):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-ac','1','-ar',str(rate),'-'],capture_output=True).stdout,'<f4').astype(np.float64)
def save(f,x,rate=SR):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(rate),'-ac','1','-i','-','-c:a','pcm_s16le',str(f)],input=x.astype('<f4').tobytes(),check=True)
def find(o,key):
    if isinstance(o,dict):
        for k,v in o.items():
            if k==key and isinstance(v,str) and len(v)>2000:yield v
            yield from find(v,key)
    elif isinstance(o,list):
        for v in o:yield from find(v,key)
def take(name,voice,ids,style):
    L={v['id']:v for v in lines()};items=[{'type':'text','text':L[i]['text'],'annotations':[{'type':'speech_metadata','style':STYLE[style]}]} for i in ids]
    r=call('interactions',{'model':'gemini-3.8-flash-tts','input':[{'type':'user_input','content':items}],'response_format':{'type':'audio'},'generation_config':{'speech_config':[{'voice':voice}]}})
    b=b''.join(base64.b64decode(d) for d in find(r,'data'));(W/'takes').mkdir(exist_ok=True);f=W/f'takes/{name}.wav';f.write_bytes(b);x=wav(f);print(name,voice,len(ids),'lines',round(len(x)/SR,1),'s')
def cut(name,ids):
    """Finds the pauses between lines: long ones, in the places where the length of the words says they should be."""
    L={v['id']:v for v in lines()};x=wav(W/f'takes/{name}.wav');h=SR//100;e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1));th=max(.004,np.percentile(e,90)*.05);on=np.flatnonzero(e>th);a0,b0=on[0],on[-1]+1;gaps=[];s=None
    for i in range(a0,b0):
        if e[i]<=th:s=i if s is None else s
        elif s is not None:
            if i-s>=12:gaps.append((s,i))
            s=None
    n=[len(L[i]['text'])+6 for i in ids];speech=(b0-a0)-sum(b-a for a,b in gaps);want=np.cumsum(n)/sum(n);sp=lambda g:(g[0]-a0-sum(b-a for a,b in gaps if b<=g[0]))/speech;K=len(ids)-1;G=len(gaps);cost=np.full((K+1,G+1),1e9);back={};cost[0,:]=0
    for k in range(1,K+1):
        for j in range(k,G+1):
            c=cost[k-1,j-1]+((sp(gaps[j-1])-want[k-1])*len(ids)*1.6)**2-min(1.2,(gaps[j-1][1]-gaps[j-1][0])/60);keep=cost[k,j-1] if j>k else 1e9
            cost[k,j]=min(c,keep);back[k,j]=c<=keep
    pick=[];k,j=K,G
    while k>0:
        if back[k,j]:pick.append(gaps[j-1]);k-=1;j-=1
        else:j-=1
    pick=pick[::-1];st=[a0]+[g[1] for g in pick];en=[g[0] for g in pick]+[b0];(W/'raw-vo').mkdir(exist_ok=True)
    for i,a,b,g in zip(ids,st,en,pick+[(0,0)]):y=x[max(0,a*h-int(.02*SR)):b*h+int(.05*SR)];save(W/f'raw-vo/{i}.wav',y);print(i,f'{len(y)/SR:5.2f}s',f'{len(L[i]["text"])/(len(y)/SR):4.1f} letters/s','pause after',(g[1]-g[0])/100,'|',L[i]['text'][:60])
def snug(x,most=.20):
    """Pauses inside a line are kept short."""
    h=SR//100;e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1));q=e<max(.004,np.percentile(e,90)*.05);keep=np.ones(len(x),bool);s=None
    for i in range(len(q)+1):
        if i<len(q) and q[i]:s=i if s is None else s
        elif s is not None:
            if s>0 and i<len(q) and (i-s)/100>most:m=int((s+i)/2*h);n=int(((i-s)/100-most)*SR/2);keep[m-n:m+n]=False
            s=None
    return x[keep]
def fit():
    """Every line must be over before the next picture; what is a little long is said a little faster, without changing the pitch."""
    (W/'vo').mkdir(exist_ok=True);N=[]
    for v in lines():
        f=W/f"raw-vo/{v['id']}.wav"
        if not f.exists():print('missing',v['id'],v['text']);N.append(round(v['by']-v['at'],2));continue
        x=wav(f);room=v['by']-v['at'];x=x if len(x)/SR<=room else snug(x);x=x if len(x)/SR<=room*1.02 else snug(x,.13);f=W/'vo/tmp.wav';save(f,x);d=len(x)/SR;k=max(1,d/room);subprocess.run(['ffmpeg','-v','error','-y','-i',str(f)]+(['-af',f'atempo={k:.4f}'] if k>1.005 else [])+['-ar','48000','-ac','1',str(W/f"vo/{v['id']}.wav")],check=True);n=len(wav(W/f"vo/{v['id']}.wav"))/SR;N.append(round(n,2))
        if k>1.005:print(v['id'],'faster by',round((k-1)*100),'%',v['text'][:50],'  TOO FAST' if k>1.18 else '')
    (HERE.parent/'film/vo.js').write_text('// seconds each spoken line lasts; written by tools/voice/google.py\nexport const LEN='+json.dumps(N)+';\n',encoding='utf8');print('fitted',len(N),'lines')
def hear():
    """Lets Google write down what it hears in the finished lines, to check every word and its place."""
    L=lines();T=max(v['at'] for v in L)+6;x=np.zeros(int(T*16000))
    for v in L:y=wav(W/f"vo/{v['id']}.wav",16000);a=int(v['at']*16000);x[a:a+len(y)]+=y[:len(x)-a]
    save(W/'vo-all.wav',x,16000);b=base64.b64encode((W/'vo-all.wav').read_bytes()).decode()
    r=call('models/gemini-3.8-flash:generateContent',{'contents':[{'parts':[{'inline_data':{'mime_type':'audio/wav','data':b}},{'text':'Write down every sentence you hear with the second it starts, one per line, as: seconds<TAB>words. Write exactly what is said.'}]}]});print(''.join(p.get('text','') for c in r['candidates'] for p in c['content']['parts']))
c=sys.argv[2]
if c=='voices':
    r=call('voices?pageSize=1000');V=r.get('voices',[]);I=[v for v in V if 'en-IN' in json.dumps(v) or 'ndia' in json.dumps(v)];print(len(V),'voices,',len(I),'Indian');[print(json.dumps(v)[:330]) for v in I[:40]]
elif c=='take':take(sys.argv[3],sys.argv[4],sys.argv[6:],sys.argv[5])
elif c=='cut':cut(sys.argv[3],sys.argv[4:])
elif c=='fit':fit()
elif c=='hear':hear()
