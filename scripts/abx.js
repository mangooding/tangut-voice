// Per-page self-test. No submission or persistent subject identifier.
const atTest=location.hash==='#abx', testDialog=$('testDialog');
let deck=[], results=[], heard=new Set(), replayCounts={};
const coin=()=>Math.random()<.5?0:1;
function beginTest(){
 halt();
 const type=$('testType').value;
 const trimmed=$('testMode').value==='window';
 deck=bank.abx.filter(p=>type==='all'||type===p.family).map(p=>{
  const order=coin()?[1,0]:[0,1];
  return {...p,...(trimmed?p.window:{}),trimmed,order,answer:coin()};
 });
 $('testHint').textContent=trimmed?'每段 160 ms，统一均方根电平。ŋ / g 取起音，紧张标记取有声段中间。':
  '本轮 '+deck.length+' 组中有 '+deck.filter(p=>p.stable).length+' 组存在稳定时长差。可选等长片段复测。';
 for(let i=deck.length-1;i>0;i--){
  const j=Math.floor(Math.random()*(i+1));
  [deck[i],deck[j]]=[deck[j],deck[i]];
 }
 results=[];
 $('testExport').hidden=true;
 nextTrial();
}
function nextTrial(){
 halt();heard.clear();replayCounts={A:0,B:0,X:0};
 $('testPlayers').hidden=false;$('testChoices').hidden=false;
 $('testStop').hidden=false;
 const n=results.length, item=deck[n];
 $('testNext').hidden=true;
 $('testStatus').textContent='';
 $('testAnswer').textContent='';
 $('testPanel').hidden=!item;
 if(!item){
  const correct=results.filter(r=>r.match).length, pass=results.filter(r=>r.match===null).length;
  $('testProgress').textContent='已完成 '+n+' 组';
  $('testAnswer').textContent='匹配 '+correct+' 组，未匹配 '+(n-correct-pass)+' 组，无法分辨 '+pass+' 组。';
  $('testExport').hidden=false;
  return;
 }
 $('testProgress').textContent='第 '+(n+1)+' / '+deck.length+' 组';
 const choices=['A','B','无法分辨'].map((s,i)=>{
  const b=action(i===2?s:'X 是 '+s,()=>answerTrial(item,i));
  b.disabled=true;
  return b;
 });
 $('testChoices').replaceChildren(...choices);
 const listeners=['A','B','X'].map((s,i)=>{
  const id=item.sounds[item.order[i===2?item.answer:i]];
  const b=action('▶ '+s,()=>{
   if(item!==deck[results.length])return;
   play([[id,s]],()=>{
    heard.add(s);replayCounts[s]++;
    b.textContent='✓ '+s;
    if(heard.size===3)choices.forEach(c=>c.disabled=false);
   },$('testStatus'));
  });
  b.setAttribute('aria-label','播放 '+s);
  return b;
 });
 $('testPlayers').replaceChildren(...listeners);
}
function answerTrial(item,i){
 if(heard.size!==3||item!==deck[results.length])return;
 halt();
 const answer='AB'[item.answer], choice='AB'[i]||null;
 const match=choice===null?null:choice===answer;
 const forms=item.order.map(k=>item.labels[k]);
 results.push({family:item.family,mode:item.trimmed?'window':'full',forms,sha256:item.order.map(k=>item.hashes[k]),answer,choice,match,replayCounts});
 $('testPlayers').hidden=true;
 $('testChoices').hidden=true;
 $('testStatus').textContent=(match===null?'已跳过':match?'匹配':'未匹配')+' · X 是 '+answer;
 $('testAnswer').textContent='A　'+forms[0]+'　 B　'+forms[1]+(!item.trimmed&&item.stable?'。这组也能按时长区分。':'');
 if(item.spectra){
  const state={forward:'正向',reverse:'反向',mixed:'未稳定',abstain:'不可测'};
  $('testAnswer').textContent+=' 等长片段的频谱检验，起音'+state[item.spectra[0]]+'，后移窗'+state[item.spectra[1]]+'。m/b 和 n/d 的起音也呈正向，无法据此认定发音部位。';
 }
 $('testStop').hidden=true;
 $('testNext').textContent=results.length===deck.length?'查看结果':'下一组';
 $('testNext').hidden=false;
 $('testNext').focus();
}
$('testBtn').onclick=()=>{
 if(!bank.abx?.length)return;
 $('testType').value='all';
 $('testMode').value='full';
 beginTest();testDialog.showModal();
 if(typeof history!=='undefined')history.replaceState(null,'','#abx');
};
$('testStop').onclick=()=>{halt();$('testStatus').textContent='已停止'};
$('testNext').onclick=nextTrial;
$('testNew').onclick=beginTest;
$('testType').onchange=beginTest;
$('testMode').onchange=beginTest;
$('closeTest').onclick=()=>testDialog.close();
testDialog.onclose=()=>{
 halt();results=[];deck=[];
 if(typeof history!=='undefined')history.replaceState(null,'','#'+current.code);
};
$('testExport').onclick=()=>{
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([JSON.stringify({protocol:'Tangut Voice ABX 1',results},null,2)],{type:'application/json'}));
 a.download='tangut-voice-abx.json';a.click();
 setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
