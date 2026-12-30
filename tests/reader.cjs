// Unit-test page logic without a browser, audio device, or network.
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const html=fs.readFileSync(__dirname+'/../index.html','utf8');
const elements={};
class Element {
  focus(){}
  showModal(){this.open=true}
  close(){this.open=false;this.onclose?.()}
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
assert.equal(run('sounds.length'),1742);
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
for(const [key,count] of Object.entries({playable:6026,silent:151,other:25,different:4788,recent:20,six:19,clauson:54,study:13,witness:13,unknown:93,tail:2,locus:8})){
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
const fifth=JSON.parse(fs.readFileSync(__dirname+'/../reports/fifth.json','utf8'));
for(const [code,record] of Object.entries(fifth.new))catalog.other[code]=record.reading;
const six=JSON.parse(fs.readFileSync(__dirname+'/../reports/six.json','utf8'));
for(const [code,record] of Object.entries(six.new))catalog.other[code]=record.reading;
assert.deepEqual(JSON.parse(run('JSON.stringify(bank.other)')),catalog.other);
for(const code of recovery.new){
 elements.query.value=code;elements.query.oninput();
 const rec=recovery.records[code],row=recovery.releases[rec.reading[2]];
 assert.equal(elements.cols.querySelectorAll().length,1);
 assert.ok(elements.notes.innerHTML.includes(rec.source));
 queue=[];run('play([3])');
 assert.ok(queue[0]==='data:audio/wav;base64,'+fs.readFileSync(__dirname+'/../'+row.file).toString('base64'),code);
}
for(const code of six.silent){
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
const dig=s=>require('node:crypto').createHash('sha256').update(Buffer.from(s.split(',')[1],'base64')).digest('hex');
for(const [code,rec] of Object.entries(six.new)){
 elements.reset.onclick();elements.query.value=code;elements.query.oninput();
 assert.equal(elements.cols.querySelectorAll().length,1);
 assert.equal(elements.sixCard.hidden,false);
 queue=[];run('play([3])');assert.equal(dig(queue[0]),rec.sha256);
 assert.ok(elements.notes.innerHTML.includes(rec.source));
}
elements.sixBtn.onclick();assert.equal(run('current.code'),'U+173CD');
assert.equal(elements.sixSwitch.children.length,3);
for(const code of Object.keys(six.study)){
 elements.query.value=code;elements.query.oninput();
 assert.equal(elements.sixCard.hidden,!six.new[code]);
 if(code==='U+17B3D')assert.ok(elements.notes.innerHTML.includes('ri̯ẹ'));
}
elements.clauseBtn.onclick();
elements.query.value='#5276';elements.query.oninput();
assert.equal(run('current.code'),'U+17252');
assert.equal(elements.cols.querySelectorAll().length,0);
assert.match(elements.lookup6.innerHTML,/5276/);
elements.onsetBtn.onclick();assert.equal(elements.onset6.hidden,false);
const onsetSamples=JSON.parse(fs.readFileSync(__dirname+'/../reports/six-audio.json','utf8')).onsets.samples;
const onsetWindows=JSON.parse(fs.readFileSync(__dirname+'/../reports/windows6.json','utf8')).rows;
for(const [key,group] of Object.entries(onsetSamples)){
 elements.onsetSet.value=key;elements.onsetSet.onchange();
 for(const mode of ['sounds','window']){
  elements.onsetMode.value=mode;elements.onsetMode.onchange();
  for(const [i,name] of ['ng','nd','mb'].entries()){
   queue=[];elements.onsetPlay.children[i].onclick();run('player.onended()');run('player.onended()');
   assert.deepEqual(queue.map(dig),group[name].map((row,j)=>mode==='sounds'?row.sha256:onsetWindows[key+':'+name+':'+j].sha256));
  }
 }
}
const counter=JSON.parse(fs.readFileSync(__dirname+'/../reports/transfer6.json','utf8')).sets['it:e'].items;
for(const [i,key] of ['Ng','Nd','Nb','ng'].entries()){
 queue=[];elements.crossPlay.children[i].onclick();run('player.onended()');run('player.onended()');
 assert.deepEqual(queue.map(dig),[...key].map(c=>counter[c].sha256));
}
elements.reset.onclick();
assert.equal(elements.onset6.hidden,true);
const fourth=JSON.parse(fs.readFileSync(__dirname+'/../reports/fourth.json','utf8'));
const breath=JSON.parse(fs.readFileSync(__dirname+'/../reports/breathy.json','utf8'));
elements.tailBtn.onclick();
for(const code of ['U+18403','U+17D36']){
 assert.equal(run('current.code'),code);
 const r=fifth.new[code],files=breath.groups.l.items[r.reading[1][1]].files;
 assert.equal(elements.tailCard.hidden,false);
 assert.equal(elements.cols.querySelectorAll().length,1);
 assert.ok(elements.notes.innerHTML.includes(r.source));
 assert.ok(elements.cols.innerHTML.includes('另加气尾'));
 queue=[];run("play([3]);player.onended()");
 assert.equal(dig(queue[0]),r.sha256);
 queue=[];elements.tailPlayers.children[3].onclick();
 for(let i=0;i<3;i++)run('player.onended()');
 assert.deepEqual(queue.map(dig),['base','mixed','air'].map(k=>files[k].sha256));
 elements.tailOther.onclick();
}
elements.locusBtn.onclick();
assert.equal(run('current.code'),'U+170D0');
assert.equal(elements.tailCard.hidden,true);
assert.match(elements.locusRows.innerHTML,/38A65/);
assert.match(elements.locusRows.innerHTML,/M07.242/);
queue=[];elements.contextActions.children[0].onclick();run('player.onended()');
assert.equal(dig(queue[0]),fifth.context['U+170D0']);
for(const code of fifth.loci){
 elements.query.value=code;elements.query.oninput();
 assert.equal(elements.locusCard.hidden,false);
 assert.equal(elements.cols.querySelectorAll().length,0);
}
elements.query.value='19A24';elements.query.oninput();assert.equal(run('current.code'),'U+17315');
elements.witnessBtn.onclick();
assert.equal(elements.locusCard.hidden,true);
assert.equal(run('current.code'),'U+187EF');
queue=[];elements.contextActions.children[2].onclick();
run('player.onended();player.onended()');
assert.deepEqual(queue.map(dig),fourth.context['U+187EF'].tracks.map(t=>t[1][0]));
for(const [code,context] of Object.entries(fourth.context)){
 elements.query.value=code;elements.query.oninput();
 assert.equal(elements.contextCard.hidden,false);
 assert.equal(elements.cols.querySelectorAll().length,0);
 for(const [i,[label,ids]] of context.tracks.entries()){
  queue=[];elements.contextActions.children[i].onclick();
  for(const id of ids)run('player.onended()');
  assert.deepEqual(queue.map(dig),ids,label);
 }
}
elements.reset.onclick();
assert.equal(elements.contextCard.hidden,true);
for(const code of run('Object.keys(bank.ungraded)')){
 elements.query.value=code;elements.query.oninput();
 assert.match(elements.cols.innerHTML,/等别未定 · 原上标/);
 assert.doesNotMatch(elements.cols.innerHTML,/等别 [1-4]/);
 assert.ok(elements.cols.innerHTML.includes(run('toneNames[bank.tone4[current.code]]')));
 assert.ok(!elements.cols.innerHTML.includes('undefined'));
}
elements.query.value='⁴??';elements.query.oninput();assert.equal(run('current.code'),'U+171E5');
assert.match(elements.cols.innerHTML,/入声/);
elements.reset.onclick();
elements.testBtn.onclick();
assert.equal(run('deck.length'),22);
assert.equal(run('new Set(deck.map(p=>p.hashes.join())).size'),22);
elements.testPlayers.children[0].onclick();
const interrupted=run('player.onended');
elements.testStop.onclick();interrupted();assert.equal(run('heard.size'),0);
for(let n=0;n<22;n++){
 const buttons=elements.testChoices.children;
 queue=[];
 for(const b of elements.testPlayers.children){
  b.onclick();assert.ok(buttons.every(c=>c.disabled));run('player.onended()');
 }
 assert.ok(buttons.every(c=>!c.disabled));
 const correct=queue.indexOf(queue[2]);assert.ok(correct===0||correct===1);
 const choice=n===0?2:n===1?1-correct:correct;
 buttons[choice].onclick();
 assert.equal(run('results.at(-1).match'),n===0?null:n!==1);
 assert.deepEqual(queue.slice(0,2).map(dig),JSON.parse(run('JSON.stringify(results.at(-1).sha256)')));
 buttons[choice].onclick();assert.equal(run('results.length'),n+1);
 elements.testNext.onclick();
}
assert.equal(elements.testExport.hidden,false);
assert.match(elements.testAnswer.textContent,/匹配 20 组，未匹配 1 组，无法分辨 1 组/);
for(const [type,n] of [['ng',16],['tense',6]]){
 elements.testType.value=type;elements.testType.onchange();
 assert.equal(run('deck.length'),n);assert.equal(run('results.length'),0);
 assert.ok(elements.testHint.textContent.includes(type==='ng'?'有 13 组':'有 6 组'));
}
elements.testType.value='all';elements.testMode.value='window';elements.testMode.onchange();
for(let n=0;n<22;n++){
 queue=[];
 for(const b of elements.testPlayers.children){b.onclick();run('player.onended()')}
 assert.notEqual(queue[0],queue[1]);assert.ok(queue.indexOf(queue[2])<2);
 for(const url of queue)assert.equal(Buffer.from(url.split(',')[1],'base64').readUInt32LE(40),3528*2);
 elements.testChoices.children[2].onclick();
 assert.equal(run('results.at(-1).mode'),'window');
 if(run("results.at(-1).family==='ng'"))assert.match(elements.testAnswer.textContent,/起音正向/);
 assert.deepEqual(queue.slice(0,2).map(dig),JSON.parse(run('JSON.stringify(results.at(-1).sha256)')));
 elements.testNext.onclick();
}
elements.closeTest.onclick();assert.equal(run('deck.length'),0);
console.log('OK: 6,026 playable heads, 151 withheld, 1,742 WAVs, 13 source panels, 93 unknown grades, 44 ABX trials');
