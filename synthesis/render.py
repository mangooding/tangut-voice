from engine import sr,synth,np
from pathlib import Path
import csv,gzip,json,hashlib,subprocess,shutil
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
import parselmouth as pm
from parselmouth.praat import call
for fn,sha in [('entries.json.gz','d5136f5dafad472d1e372aa569fb1097875d294d38f2b8c6eafc45c7e8eeb3cd'),('rhyme.csv','25f47f08ea77948503472c03b0155ca1b7e5d7c54f3da011d93cfc5a64107f95')]:
 assert hashlib.sha256(Path(fn).read_bytes()).hexdigest()==sha
G=json.load(gzip.open('entries.json.gz'))
assert G['systems'][:4]==['li_fanwen','gong_huangcheng','gong_xun_202411','miyake']
A={a[0]:a for a in G['rows']}
R=list(csv.reader(open('rhyme.csv',encoding='utf-8-sig')))
T=json.load(open('tables.json'))
out=Path('kit');out.mkdir(exist_ok=True)
aud=out/'audio';aud.mkdir(exist_ok=True)
# Char, short label, first two columns' segment codes (slash separates variants), simplified Miyake demonstration
items=[
("𗿉","烟雾","Qj'u","Q'u","先听完整音节，再听下两字。韵表所录《文海》反切用 𗍥 取声、𗂿 取韵和调。"),
("𗍥","反切上字","Qj'y","Q'y","与“烟雾”共用 ɣ 声母。李、龚栏 ɨ 下的点和三宅栏 q 所提示的区别，样音未模拟。"),
("𗂿","反切下字","tj'u","t'u","与“烟雾”同属第 3 韵、调类 1。听 t 和 ɣ 起音的差别。"),
("𗴺","母","mj'a","m'a","听 m 后面是否有短促的 j 滑音。三宅栏简读不展开等别。"),
("𗔀","父","wj'a","v'a","比较 w 起音和简读的 v 起音。不同栏的转写差异不能直接当成历史音变。"),
("𗑉","眼","m'ej","m'e","与下一字同属第 34 韵，先留意起音 m，再听结尾的滑动。"),
("𗃰","海 · 甲","x'ej","h'e","与“眼”同韵同调。两个“海”按上游英文简释选入，分属不同字头。"),
("𗗚","海 · 乙","Nj'ow/gj'ow","N'on","李栏用鼻音 ŋ 起头，龚栏用塞音 g。三宅栏的 n 在演示中简化为鼻音收尾。"),
("𗍄","风","nj'ij","n'e","李、龚栏把 j 写在 i 前后。高前元音和滑音接近，听感可能连成一段。"),
("𗋈","口","Nw'u","Nw'u","留意起首的 ŋ 和随后的圆唇。三栏在这套合成规则下共用样音。"),
("𘆪","记音 · t","tj'a","t'a","与下一字同声母。两字的韵和调都变，试切到“统一音高”再听。"),
("𘆷","记音 · t","tj'ar-","t'ar-","第 87 韵。用元音后的近音 ɹ 提示卷舌色彩，卷舌元音本身未精确实现。"),
("𘍬","记音 · x","xj'a","h'a","对照前一对记音字，这里由清擦音 x 起头，李、龚栏仍有 j。"),
("𘍮","记音 · x","xj'ar-","h'ar-","与上一字比较韵尾色彩。这里用 ɹ 提示卷舌，不能据此断定有独立的 r 韵尾。"),
("𘗔","记音 · d","dj'a","d'a","与 𘆪 同韵同调，比较 d 与 t 的起音。"),
("𘗘","记音 · d","dj'ar-","d'ar-","与 𘆷、𘍮 同属第 87 韵。用 ɹ 近似卷舌色彩。"),
("𘆗","六趣轮回 · 首","S;'i@/dZ;'i@","dZ;'y","五订稿词序 13079。李栏 ś 与龚栏 dź 有分歧，可以用“三栏连听”比较起音。"),
("𘚢","六趣轮回 · 末","dZ;'iej","dZ;'e","词序 13079 的第二字。与“颈椎”末字同韵同调，比较 dź 和 k。"),
("𗓇","颈椎 · 首","k'i@","k'y","词序 3572。与 𘆗 同为第 29 韵、调类 2。这里的“颈椎”是整词的译义。"),
("𗒠","颈椎 · 末","k'iej","k'e","词序 3572 的第二字。与上字同为 k 起音，韵从第 29 韵变为第 35 韵。")]
def pitched(w,kind):
 snd=pm.Sound(w,sampling_frequency=sr)
 p=snd.to_pitch(.005,70,300)
 t=p.xs()[p.selected_array['frequency']>0]
 assert len(t)>24
 m=call(snd,'To Manipulation',.005,70,300)
 tier=call(m,'Extract pitch tier')
 call(tier,'Remove points between',-1,10)
 for a,h in enumerate({0:[135]*5,1:[148,148,147,145,142],2:[113,115,124,142,161]}[kind]):
  call(tier,'Add point',float(t[0]+a*(t[-1]-t[0])/4),h)
 call([tier,m],'Replace pitch tier')
 snd=call(m,'Get resynthesis (overlap-add)')
 y=snd.values[0].copy()
 pp=snd.to_pitch(.005,70,300).selected_array['frequency'];pp=pp[pp>0];q=len(pp)//5
 f1,f2=[int(round(np.median(z))) for z in [pp[:q],pp[-q:]]]
 assert len(pp)>22 and (f2-f1>20 if kind==2 else abs(f1-f2)<15),(f1,f2)
 y*=min(.85/abs(y).max(),.14/np.sqrt(np.mean(y*y)))
 y[:120]*=np.linspace(0,1,120);y[-300:]*=np.linspace(1,0,300)
 return np.round(y*32767).astype('int16'),[f1,f2]
cache={};D=[];audits=[];plays=[];allchars=''
for ix,(x,title,ph,miy,note) in enumerate(items,1):
 a=A[x];cols=[a[7][i] for i in (0,1,3)]
 rr=[r for r in R if r[1]==x];assert len(rr)==1
 r=rr[0];tone=int(r[23]);assert tone in (1,2) and r[22].isdigit() and all(s[-1]==str(tone) for s in cols[:2]) and cols[2][-1].isdigit()
 if 11<=ix<=16:
  for ixcol,sys in enumerate(['李','龚','三宅']):
   hits=[(row[j+8],row[18+(j-12)//2]) for row in T['crossings'] if row[0]==sys for j in range(12,16) if row[j]==x]
   assert hits and set(hits)=={(cols[ixcol],r[22]+'/'+r[23])}
 if ix>=17:
  pair=next(p for p in T['paired_words'] if p[3]=='13079')
  assert (pair[0]+pair[1])[ix-17]==x and [s.split()[ix-17] for s in pair[7:10]]==cols
 row=dict(x=x,code=r[2],name=title,note=note,cols=cols,tone=tone,rime=r[22],seq=r[0],lfw=r[6],wen=r[21],fan=''.join(r[27:29]),source=a[10],clips=[])
 allchars+=x+row['fan']
 for ci,code in enumerate([ph.split('/')[0],ph.split('/')[-1],miy]):
  key=(code,tone)
  if key not in cache:
   voice='pl' if 'y' in code else 'en' if 'r-' in code else 'es'
   w,ipa=synth(voice,code,108)
   w=sosfilt(butter(2,[68,7800],btype='bandpass',fs=sr,output='sos'),w)
   idx=np.flatnonzero(abs(w)>.002);w=np.pad(w[idx[0]:idx[-1]+1],(1000,1700))
   y,f=pitched(w,tone);flat,ff=pitched(w,0)
   assert .32<len(y)/sr<1 and len(y)==len(flat)
   keyid=str(len(cache)+1).zfill(2)
   cache[key]=(dict(id=keyid,ph=code,ipa=ipa.replace('ˈ',''),voice=voice,ms=round(len(y)*1000/sr),f=f,ff=ff),y,flat)
   print(keyid,x,cols[ci],code,ipa,f,ff)
  m,y,flat=cache[key]
  row['clips'].append(m)
  tag=f"{ix:02d}_{r[2]}_{['Li','Gong','Miyake'][ci]}"
  for suffix,b in [('',y),('_flat',flat)]:
   wavfile.write(aud/(tag+suffix+'.wav'),sr,b)
  audits.append([ix,x,r[2],title,r[6],r[0],r[21],row['fan'],r[22],tone,*cols,['李','龚','三宅简读'][ci],m['voice'],code,m['ipa'],*m['f'],*m['ff'],m['ms'],tag+'.wav',note])
  if ci==0:plays.extend([y,np.zeros(round(sr*(.64 if ix in [3,10,16] else .39)),dtype='int16')])
 D.append(row)
assert len(set(r['x'] for r in D))==20
wavfile.write('mix.wav',sr,np.hstack(plays))
subprocess.run(['ffmpeg','-loglevel','error','-y','-i','mix.wav','-codec:a','libmp3lame','-b:a','96k','-metadata','title=西夏听字 · 李栏二十字合成近似音','kit/西夏听字-李栏20字.mp3'],check=True)
with open(out/'对照表.csv','w',encoding='utf-8-sig') as f:
 z=csv.writer(f);z.writerow('顺序 字 码位 试听标签 李2008 韵表seq 文海位置或标记 反切 综合韵 调类 李原栏 龚原栏 三宅原栏 试听栏 eSpeak音库 控制码 引擎IPA去重音 演示起Hz 演示末Hz 统一起Hz 统一末Hz 时长ms 文件 说明'.split());z.writerows(audits)
Path('data.json').write_text(json.dumps(D,ensure_ascii=False))
Path('chars.txt').write_text(allchars)
