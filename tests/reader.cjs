// Unit-test page logic without a browser, audio device, or network.
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const html=fs.readFileSync(__dirname+'/../index.html','utf8');
const elements={};
class Element {
  constructor(){this.style={};this.value='';this.children=[]}
  setAttribute(k,v){this[k]=v}
  replaceChildren(...nodes){this.children=nodes}
  querySelector(){return this.children.find(b=>b.className==='active')}
  querySelectorAll(){return [...this.innerHTML.matchAll(/data-clip="(\d)"/g)].map(m=>({dataset:{clip:m[1]}}))}
}
for(const [,id] of html.matchAll(/ id="(\w+)"/g)) elements[id]=new Element();
for(const [,id,body] of html.matchAll(/<script type="application\/json" id="(\w+)">(.+?)<\/script>/g))elements[id].textContent=body;
elements.filter.value='all';
let queue=[];
class Audio {
  play(){queue.push(this.src);return Promise.resolve()}
  pause(){this.paused=true}
}
const doc={getElementById:id=>elements[id],createElement:()=>new Element()};
const env=vm.createContext({document:doc,location:{hash:''},Audio});
const run=s=>vm.runInContext(s,env,{timeout:2000});
run(html.split('<script>')[1].split('</script>')[0]);
for(const [f,n] of Object.entries({diff:2,palm:11,fan:8,ms:3,all:20})){
 elements.filter.value=f;elements.filter.onchange();assert.equal(elements.menu.children.length,n);
 elements.reset.onclick();
}
elements.query.value='U+17365';elements.query.oninput();assert.ok(elements.ms.innerHTML.includes('rgo'));
elements.query.value='no-match';elements.query.oninput();assert.equal(elements.body.hidden,true);
elements.reset.onclick();
const candidates=JSON.parse(fs.readFileSync(__dirname+'/../data/candidate.json','utf8'));
assert.equal(run('sounds.length'),1565);
elements.filter.value='all';elements.filter.onchange();
for(const mode of ['flat','normal','candidate']){
 elements[mode].onclick({target:{id:mode}});
 for(let n=1;n<=20;n++){
  assert.equal(run('current.n'),n);
  queue=[];elements.sequence.onclick();
  for(let i=0;i<3;i++)run('player.onended()');
  assert.equal(queue.length,3);
  assert.equal(elements.status.textContent,'播放完毕');
  for(const [i,sys] of ['Li','Gong','Miyake'].entries()){
   const file=String(n).padStart(2,'0')+'_'+run('current.code')+'_'+sys+(mode==='flat'?'_flat':'')+'.wav';
   const path=mode==='candidate'?candidates[file.slice(0,-4)].file:'audio/'+file;
   const expected=fs.readFileSync(__dirname+'/../'+path).toString('base64');
   assert.ok(queue[i]==='data:audio/wav;base64,'+expected,file);
  }
  elements.next.onclick();
 }
}
elements.sequence.onclick();elements.stop.onclick();assert.equal(run('player.onended'),null);
elements.filter.value='lib';elements.filter.onchange();
assert.equal(run('pool.length'),6177);
elements.more.onclick();assert.equal(run('current.code'),'U+17014');
elements.back.onclick();assert.equal(run('current.code'),'U+17000');
assert.ok(elements.cols.innerHTML.includes('do1'));
elements.query.value='𘴠';elements.query.oninput();assert.equal(run('current.code'),'U+18D20');
assert.equal(elements.controls.style.display,'none');
elements.query.value='U+17023';elements.query.oninput();assert.ok(elements.notes.innerHTML.includes('同一字形有多行'));
elements.query.value='U+17252';elements.query.oninput();assert.ok(elements.notes.innerHTML.includes('ši?'));
assert.equal(elements.cols.querySelectorAll().length,0);
elements.reset.onclick();elements.filter.value='extra';elements.filter.onchange();
assert.equal(run('pool.length'),32);
elements.reset.onclick();elements.query.value='𘚢';elements.query.oninput();
assert.ok(elements.rime.innerHTML.includes('反切注'));
assert.equal(run('poem.lines.flatMap(l=>l.tokens).length'),34);
assert.equal(run('poem.url'),'data:audio/mpeg;base64,'+fs.readFileSync(__dirname+'/../recordings/将进酒-西夏语男声试诵.mp3').toString('base64'));
for(const [key,count] of Object.entries({playable:6021,silent:156,other:20,different:4788,recent:15,study:13})){
 elements.reset.onclick();elements.filter.value=key;elements.filter.onchange();
 assert.equal(run('pool.length'),count,key);
}
elements.reset.onclick();
const catalog=JSON.parse(fs.readFileSync(__dirname+'/../data/listening.json','utf8'));
const samplesById=run('sounds'),indexedClips=run('bank.clips');
for(const [key,clip] of Object.entries(catalog.clips)){
 const raw=fs.readFileSync(__dirname+'/../audio/library/'+clip[0]+'.wav');
 assert.ok(samplesById[indexedClips[key][0]]==='data:audio/wav;base64,'+raw.toString('base64'),key);
}
assert.deepEqual(JSON.parse(run('JSON.stringify(bank.routes)')),catalog.routes);
const recovery=JSON.parse(fs.readFileSync(__dirname+'/../reports/recovery.json','utf8'));
for(const code of recovery.new)catalog.other[code]=recovery.records[code].reading;
assert.deepEqual(JSON.parse(run('JSON.stringify(bank.other)')),catalog.other);
for(const code of recovery.new){
 elements.query.value=code;elements.query.oninput();
 const rec=recovery.records[code],row=recovery.releases[rec.reading[2]];
 assert.equal(elements.cols.querySelectorAll().length,1);
 assert.ok(elements.notes.innerHTML.includes(rec.source));
 queue=[];run('play([3])');
 assert.ok(queue[0]==='data:audio/wav;base64,'+fs.readFileSync(__dirname+'/../'+row.file).toString('base64'),code);
}
for(const code of recovery.silent){
 elements.query.value=code;elements.query.oninput();
 assert.equal(elements.cols.querySelectorAll().length,0,code);
 assert.equal(elements.lab.hidden,true);
}
elements.labBtn.onclick();
for(const button of elements.labChoices.children){
 button.onclick();
 queue=[];elements.labPlayers.children[4].onclick();
 for(let i=0;i<4&&elements.status.textContent!=='播放完毕';i++)run('player.onended()');
 assert.equal(elements.status.textContent,'播放完毕');
 assert.equal(queue.length,button.textContent==='ŋ / g'?4:2);
 assert.ok(queue[0]!==queue[1]);
}
elements.reset.onclick();
for(const [code,buttons] of Object.entries({'U+17002':2,'U+17070':1,'U+17000':2,'U+18D20':0})){
 elements.query.value=code;elements.query.oninput();
 assert.equal(elements.cols.querySelectorAll().length,buttons);
 assert.equal(elements.listenBoth.hidden,code!=='U+17002');
 assert.equal(elements.libraryControls.hidden,buttons===0);
 if(code==='U+17002'){
  queue=[];elements.listenBoth.onclick();run('player.onended()');run('player.onended()');
  assert.equal(queue.length,2);assert.ok(queue[0]!==queue[1]);
 }
}
console.log('OK: 6,021 playable heads, 156 withheld, 1,565 distinct WAVs, seven experiment groups, filters, queue and stop');
