#!/usr/bin/env python3
"""Force-align caption words to the voice (pocketsphinx; offline, no model download: pip install pocketsphinx).

Usage: python3 tools/align_words.py voice16k.wav work/words_clean.json work/words_aligned.json '{"1992":["nineteen ninety two"]}'
- voice16k.wav: the exact voice track used in the mix, as 16 kHz mono (ffmpeg -i voice.wav -ac 1 -ar 16000 v16.wav).
- The JSON maps digits/odd tokens to spoken variants; the best-scoring combination wins.
Then: python3 tools/captions.py work/words_aligned.json captions.ass
"""
import json, re, sys, wave, itertools
from pocketsphinx import Decoder
wav,src,dst=sys.argv[1:4]; VAR=json.loads(sys.argv[4])  # {"349":["three forty nine",...]}
EXTRA={'volponi':'V AA L P OW N IY','shush':'SH AH SH','ringtone':'R IH NG T OW N','hoodie':'HH UH D IY','scp':'EH S S IY P IY',"skinwalker's":'S K IH N W AO K ER Z','skinwalker':'S K IH N W AO K ER','ticci':'T IH CH IY',"tooth's":'T UW TH S',"chara's":'K AA R AH Z'}  # add out-of-dictionary words here (CMU phones)
raw=wave.open(wav).readframes(10**9); W=json.load(open(src))
def run(choice):
    toks=[];own=[]
    for i,w in enumerate(W):
        t=re.sub(r"[^a-z0-9' -]","",w['w'].lower())
        for k,v in choice.items(): t=re.sub(rf'\b{k}\b',v,t)
        t=t.replace('-',' ').split(); toks+=t; own+=[i]*len(t)
    d=Decoder(samprate=16000,bestpath=False,beam=1e-100,pbeam=1e-100,wbeam=1e-80); [d.add_word(k,v,True) for k,v in EXTRA.items()]
    d.set_align_text(' '.join(toks)); d.start_utt(); d.process_raw(raw,full_utt=True); d.end_utt()
    if d.hyp() is None: print('fail',choice); return None
    segs=[s for s in d.seg() if s.word not in ('<s>','</s>','<sil>','[NOISE]')]
    return sum(s.ascore for s in segs),segs,own,choice
keys=list(VAR); R=[r for c in itertools.product(*[VAR[k] for k in keys]) if (r:=run(dict(zip(keys,c))))]
for r in R: print(r[0],r[3])
sc,segs,own,ch=max(R,key=lambda r:r[0]); print('best',ch)
out=[]
for k,w in enumerate(W):
    ss=[s for s,o in zip(segs,own) if o==k]
    out.append({'w':w['w'],'s':round(ss[0].start_frame/100,3),'e':round((ss[-1].end_frame+1)/100,3)})
json.dump(out,open(dst,'w'),indent=0)
A=W;print('mean abs shift',sum(abs(a['s']-b['s']) for a,b in zip(A,out))/len(A),'max',max(abs(a['s']-b['s']) for a,b in zip(A,out)))
