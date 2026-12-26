"""English spoken with Indian sounds. Hindi words and names go through the Hindi phonemiser."""
import re
HI={'arre':'अरे','are ram':'हाय राम','namaste':'नमस्ते','oye':'ओए','hai ram':'हाय राम','jaipur':'जयपुर','hawa mahal':'हवा महल','jal mahal':'जल महल','nahargarh':'नाहरगढ़','johari bazaar':'जौहरी बाज़ार','badi chaupar':'बड़ी चौपड़','jantar mantar':'जंतर मंतर','handipura':'हांडीपुरा','maniharon ka rasta':'मनिहारों का रास्ता','man sagar':'मान सागर','diwan-i-khas':'दीवान ए ख़ास','rajendra pol':'राजेंद्र पोल','kishan':'किशन','rukhsana':'रुख़साना','meher':'मेहर','yusuf':'यूसुफ़','imran':'इमरान','devi singh':'देवी सिंह','aarti':'आरती','nalini':'नलिनी','gopal das':'गोपाल दास','savitri':'सावित्री','harish':'हरीश','bhola':'भोला','arjun':'अर्जुन','diya':'दीया','holi hai':'होली है','holi':'होली','bura na mano':'बुरा ना मानो','diwali':'दिवाली','eid mubarak':'ईद मुबारक','eid ul-fitr':'ईद उल फ़ितर','eid':'ईद','sankranti':'संक्रांति','makar sankranti':'मकर संक्रांति','gangaur':'गणगौर','teej':'तीज','raksha bandhan':'रक्षा बंधन','dussehra':'दशहरा','ravana':'रावण','kachoris':'कचौरियाँ','kachori':'कचौरी','ghewar':'घेवर','sewaiyan':'सेवइयाँ','til laddoo':'तिल लड्डू','laddoo':'लड्डू','samosas':'समोसे','pakoras':'पकोड़े','chai':'चाय','ustad':'उस्ताद','maharaja':'महाराजा','ram singh':'राम सिंह','jhootha':'झूठा','rajasthan':'राजस्थान','assam':'असम','bhai':'भाई','ji':'जी','beta':'बेटा','rupees':None}
def make(phon,accent=True):
    keys=sorted([k for k in HI if HI[k]],key=len,reverse=True);rx=re.compile(r'(?i)(?<![a-z])('+'|'.join(map(re.escape,keys))+r')(?![a-z])')
    cache={}
    def hi(w):
        w=w.lower()
        if w not in cache: cache[w]=phon(HI[w],'hi').strip()
        return cache[w]
    def en(t):
        p=phon(t,'en-gb').strip()
        if not accent: return p
        p=p.replace('tʃ','ʧ').replace('dʒ','ʤ')
        for a,b in(('ð','d'),('θ','tʰ'),('t','ʈ') if accent=='strong' else ('ᵻ','ɪ'),('əʊ','oː'),('eɪ','eː'),('ɹ','ɾ'),('w','ʋ'),('ɒ','ɔ'),('ᵻ','ɪ'),('ɐ','ə')): p=p.replace(a,b)
        if accent=='strong': p=p.replace('tʰʈ','tʰ')
        return p.replace('ʧ','tʃ').replace('ʤ','dʒ')
    def go(t):
        t=t.replace('’',"'").replace('“','"').replace('”','"').replace('₹','rupees ')
        out=[]
        for i,s in enumerate(rx.split(t)):
            if not s: continue
            if i%2: out.append(hi(s))
            elif s.strip():
                lead=re.match(r'^[\s,.!?;:]*',s).group();body=s[len(lead):];tail=re.search(r'[\s,.!?;:]*$',body).group() if body else ''
                core=body[:len(body)-len(tail)] if tail else body
                out.append(lead+(en(core) if core else '')+tail)
            else: out.append(s)
        r=''.join(out)
        r=re.sub(r'(?<=[^\s,.!?;:"])(?=\s*$)','',r)
        return re.sub(r'\s+',' ',r).strip()
    return go
