import json,re,subprocess,numpy as np,soundfile as sf
BPM=104.0;BEAT=60/BPM;BAR=4*BEAT
DOWN=1.2896   # BGM 안의 마디 첫 박(추정) 시각
y,sr=sf.read('audio/voice.wav')
# 에너지 곡선 (10ms)
hop=int(sr*0.01);env=np.array([np.sqrt((y[i:i+hop]**2).mean()) for i in range(0,len(y)-hop,hop)])
def syl(t):
    n=len(re.findall(r'[가-힣]',t))
    if 'AI' in t:n+=4
    return n
def word_times(parts):
    """parts: [(src_a,src_b,[words])] -> source onset time of each word"""
    out=[]
    for a,b,ws in parts:
        tot=sum(syl(w) for w in ws);cum=0
        for k,w in enumerate(ws):
            t=a+(b-a)*cum/tot
            if k>0:  # 낱말 경계는 가까운 에너지 골짜기로 살짝 맞춤
                i0=int((t-0.07)/0.01);i1=int((t+0.07)/0.01)
                seg=env[i0:i1+1]
                if len(seg)>3:
                    j=int(np.argmin(seg));loc=env[max(0,i0-8):i1+9]
                    if seg[j]<0.55*np.median(loc):t=(i0+j)*0.01
            out.append(t);cum+=syl(w)
    return out
SEG={
 'open':[(0.0,0.745,['안녕','친구들,']),(1.030,2.445,['우리','같이','약속해','봐요'])],
 's1':[(4.934,6.502,['생성형','AI를','쓰기','전,']),(6.924,8.803,['‘왜’','쓰는지','말할','수','있어야','해요.'])],
 's2':[(11.258,13.030,['생성형','AI에게','물어보기','전,']),(13.368,14.661,['내','생각을','먼저','말해요.'])],
 's3':[(16.908,19.819,['생성형','AI가','틀릴','수','있다는','점','을','알아요.'])],
 's4':[(22.092,24.183,['나의','정보와','비밀','을','말하지','않아요.'])],
 's5':[(26.548,28.4716,['생성형','AI의','도움을','받았다면']),(28.7875,30.953,['숨기지','않고','정직하게','이야기해요.'])],
 'close':[(31.868,33.298,['주인공은','바로','나예요,']),(33.776,34.235,['우리','약속']),(34.428,35.090,['꼭','지켜요'])],
}
LAB={'s1':(3.466,4.108,'왜 쓸까!'),'s2':(9.702,10.398,'생각 먼저!'),'s3':(15.606,16.314,'틀릴 수도!'),'s4':(20.655,21.4415,'비밀 지키기!'),'s5':(25.043,25.799,'정직하게!')}
bars={'open':2,'s1':4,'s2':4,'s3':3,'s4':3,'s5':4,'close':5}
T={};c=0
for k in ['open','s1','s2','s3','s4','s5','close']:
    T[k]=c*BAR;c+=bars[k]
T['end']=c*BAR
cfg={'BEAT':BEAT,'BAR':BAR,'T':T,'scenes':{}}
placed=[]   # (src_a,src_b,dest_onset,tempo)
def sent_dur(k): return SEG[k][-1][1]-SEG[k][0][0]
# 여는 말: 0초
wt=word_times(SEG['open']);cfg['scenes']['open']={'words':[round(t-SEG['open'][0][0],3) for t in wt]}
placed.append((0.0,SEG['open'][-1][1],0.0,1.0))
for k in ['s1','s2','s3','s4','s5']:
    la,lb,ltxt=LAB[k]
    labAt=T[k]+BEAT;sentAt=T[k]+3*BEAT
    placed.append((la,lb,labAt,1.0));placed.append((SEG[k][0][0],SEG[k][-1][1],sentAt,1.0))
    wt=word_times(SEG[k]);s0=SEG[k][0][0]
    words=[round(sentAt+(t-s0),3) for t in wt]
    ntiles=len(ltxt.replace(' ',''));tiles=[round(labAt+i*(lb-la)/ntiles,3) for i in range(ntiles)]
    cfg['scenes'][k]={'labelAt':round(labAt,3),'tiles':tiles,'sentAt':round(sentAt,3),'sentEnd':round(sentAt+sent_dur(k),3),'words':words}
# S2 핵심 낱말: 문장 끝 + 1.5초 뒤 첫 박 머리
E=cfg['scenes']['s2']['sentEnd'];fi=int(np.ceil((E+1.5)/BEAT-1e-9));cfg['scenes']['s2']['fillAt']=round(fi*BEAT,3)
# 닫는 말: 6박으로 늘려(느리게) 마디 첫 박에 끝나게
nat=SEG['close'][-1][1]-SEG['close'][0][0];BU=T['close']+3*BAR;dur=6*BEAT;start=BU-dur;tempo=nat/dur
wt=word_times(SEG['close']);s0=SEG['close'][0][0]
cfg['scenes']['close']={'sentAt':round(start,3),'BU':round(BU,3),'tempo':round(tempo,4),'words':[round(start+(t-s0)/tempo,3) for t in wt]}
placed.append((SEG['close'][0][0],SEG['close'][-1][1],start,tempo))
json.dump(cfg,open('cfg.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(cfg,ensure_ascii=False))
# ---------- 소리 섞기 ----------
PAD=0.06;total=T['end']
parts=[];lab=[];i=0
for a,b,dest,tempo in placed:
    pa=0 if a==0 else PAD
    a0=a-pa;b0=b+PAD
    f=f"[1:a]atrim={a0:.4f}:{b0:.4f},asetpts=PTS-STARTPTS"
    if abs(tempo-1)>1e-3:f+=f",atempo={tempo:.5f}"
    d=max(0,dest-pa/tempo)
    f+=f",adelay={int(d*1000)}|{int(d*1000)}[v{i}]"
    parts.append(f);lab.append(f'[v{i}]');i+=1
voice=';'.join(parts)+';'+''.join(lab)+f"amix=inputs={len(lab)}:normalize=0:dropout_transition=0,apad=whole_dur={total:.3f},atrim=0:{total:.3f},aformat=channel_layouts=stereo:sample_rates=44100,volume=1.0[vo]"
fin=2.0;fout=3.6
graph=(f"[0:a]atrim={DOWN:.4f}:{DOWN+total:.4f},asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=stereo,"
       f"afade=t=in:st=0:d={fin},afade=t=out:st={total-fout:.3f}:d={fout},volume=0.32[bg];"
       +voice+";[vo]asplit[vo1][vo2];[bg][vo1]sidechaincompress=threshold=0.012:ratio=5:attack=40:release=500:makeup=1[duck];"
       "[duck][vo2]amix=inputs=2:weights=1 1.15:normalize=0,volume=GAINdB,alimiter=limit=0.9[out]")
import sys
GAIN=float(sys.argv[1]) if len(sys.argv)>1 else 0.0
graph=graph.replace('GAIN',str(GAIN))
cmd=['ffmpeg','-y','-loglevel','error','-i','audio/bgm.mp3','-i','audio/voice.wav','-filter_complex',graph,'-map','[out]','-ar','44100','-ac','2','-b:a','112k','audio/mix.mp3']
subprocess.run(cmd,check=True)
print('mixed')
