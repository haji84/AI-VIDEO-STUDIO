import test from 'node:test';
import assert from 'node:assert/strict';
import {compileComposition, directionConstraints, productionConstraints, checkDirection} from './direction.mjs';
import {finalCutDocument} from './final-cut.mjs';
import {createProject} from '../../packages/project/project.mjs';

const source = {assetId:'asset_'+'a'.repeat(32), sha256:'a'.repeat(64), mediaKind:'video',
  durationSec:19.99, hasAudio:true, offsetSec:0, driftPpm:0, syncStatus:'master'};
const sources = [source];
const project = createProject({projectId:'project_test', sourceRefs:sources});
const samples = [{id:1, source:1, at:0, duration:19.8}, {id:2, source:1, at:19, duration:19.8}];
const draft = {issue:'', title:'二部構成', totalSeconds:6, shots:[
  {frame:1, seconds:4, sourceStart:0, role:'導入', caption:'始まり', sound:true},
  {frame:2, seconds:2, sourceStart:-1, role:'締め', caption:'', sound:false}
]};
const compile = (d, constraints) => compileComposition(project, sources, samples, d, constraints);

test('direction compiles editable title, native trim and selectively muted source without changing the open edit', () => {
  const original = JSON.stringify(project);
  const {edited, shots} = compile(draft, directionConstraints('２カット、合計６秒。最初の字幕だけ「始まり」。後半だけ無音。'));
  const media = new Map([[source.assetId,{...source,width:1280,height:720,rate:'24/1',
    path:'/tmp/video.mp4',label:'素材'}]]);
  const result = finalCutDocument(edited,media,'/tmp/test.fcpbundle','saved',edited.name);
  assert.equal(result.frames,144);
  assert.equal(shots[0].caption,'始まり');
  assert.equal(edited.audioClips.length,1);
  assert.match(result.xml,/<title ref="basic" name="始まり"/);
  assert.match(result.xml,/srcEnable="video"/);
  assert.ok(shots[1].sourceStart+shots[1].durationSec<=19.8);
  assert.equal(JSON.stringify(project),original);
});
test('rejects invalid source times, unknown frames, unsupported requests and inconsistent model duration', () => {
  assert.throws(()=>checkDirection('  '));
  assert.throws(()=>compile({...draft, issue:'発話の書き起こしは未対応'}),/書き起こし/);
  assert.throws(()=>compile({...draft,totalSeconds:9}),/完成尺/);
  const invalid = patch=>({...draft, shots:[{...draft.shots[0],...patch}]});
  assert.throws(()=>compile(invalid({frame:9})),/素材番号/);
  assert.throws(()=>compile(invalid({sourceStart:19})),/長さ/);
  assert.throws(()=>compile(draft,directionConstraints('合計10秒、２カット')),/10秒/);
});
test('keeps numeric constraints outside quoted captions and separates total and shot durations', () => {
  const c=directionConstraints('1本目、各３秒ずつ、３カット。全体で9秒。最初に「残り2秒」');
  assert.deepEqual([c.each,c.total,c.count,c.singleSource],[3,9,3,1]);
  assert.equal(directionConstraints('18秒から使う').total,undefined);
  assert.equal(directionConstraints('3秒ずつで全体はお任せ').total,undefined);
});

test('open briefs get a short feasible budget and grounded shots use the actual selected sample', () => {
  const c=productionConstraints('夜道の短い予告編にして。',{samples});
  assert.deepEqual([c.total,c.count],[6,3]);
  const specified=directionConstraints('1本目を2カット、合計6秒。元音声を残して字幕はなし。');
  const generated=compile({...draft,shots:draft.shots.map(s=>({...s,sourceStart:0,sound:false}))},specified);
  assert.ok(generated.shots[1].sourceStart>15);
  assert.ok(generated.shots.every(s=>s.sound && !s.caption));
  assert.throws(()=>checkDirection('BGMを追加して'),/追加音源/);
  assert.equal(checkDirection('BGMなしでまとめて'),'BGMなしでまとめて');
});

test('source selection rejects stale IDs and keeps project numbering for a subset', async () => {
  const {selectedVideos} = await import('./direction.mjs');
  const other = {...source,assetId:'asset_'+'b'.repeat(32),sha256:'b'.repeat(64)};
  const refs=[source,other];
  assert.deepEqual(selectedVideos(refs,[other.assetId]),[other]);
  assert.throws(()=>selectedVideos(refs,[]));
  assert.throws(()=>selectedVideos(refs,[other.assetId,other.assetId]));
  assert.throws(()=>selectedVideos(refs,['unknown']));
  const restricted=createProject({projectId:'project_test',sourceRefs:refs});
  const result=compileComposition(restricted,refs,samples.map(s=>({...s,source:2})),draft,directionConstraints('素材2を使用'));
  assert.ok(result.edited.timeline.every(c=>c.sourceId===other.assetId));
  assert.ok(result.shots.every(s=>s.source===2));
});

test('a complete Japanese opening trim identifies its source, starts at zero and keeps original audio', async () => {
  const {openingTrim}=await import('./direction.mjs');
  for (const direction of [
    'Final Cut Proで素材1の冒頭を4秒にして、元の音を残して。',
    '1本目の動画の冒頭4秒を切り出して、元の音声はそのまま残してください。',
    '元音声を保持して、素材１の最初の４秒間だけを使って。',
    '素材1の冒頭0〜4秒を使用、元の音声と音量を維持、BGM・効果音の追加なし',
    '素材1の冒頭0〜4秒を使って。元の音声と音量を維持し、BGM・効果音の追加なしで、Final Cut Proに新しい編集を作って',
    '* 素材1の冒頭0秒から4秒までを使用する\n* 元の音声と音量をそのまま保持する\n* BGMと効果音は追加しない',
    '素材１の冒頭０～４秒を使用して。元の音声をそのまま残して。効果音は不要。'
  ]) {
    assert.deepEqual(openingTrim(direction),{source:1,seconds:4});
    const c=directionConstraints(direction);
    assert.equal(c.fromBeginning,true);
    const result=compile({...draft,totalSeconds:4,shots:[{...draft.shots[0],frame:2,sound:false}]},c);
    assert.equal(result.shots[0].sourceStart,0);
    assert.equal(result.shots[0].durationSec,4);
    assert.equal(result.shots[0].sound,true);
    assert.deepEqual(result.edited.audioClips.map(a=>[a.bus,a.gainDb,a.trimInSec,a.endSec]),[['source',0,0,4]]);
  }
  assert.deepEqual(openingTrim('この動画の冒頭を０．５秒にして。'),{source:undefined,seconds:0.5});
  for (const brief of ['素材1の冒頭を4秒にして、最後に字幕を入れて。','素材1の冒頭の明るい場面を4秒にして。',
                       '素材1の冒頭を4秒にして。後半は無音。','素材1の冒頭を4秒にしないで。',
                       '素材1の冒頭2〜4秒を使用、元の音声と音量を維持。',
                       '素材1の冒頭0〜4秒を使用、元の音声を残さないで。',
                       '素材1の冒頭0〜4秒を使用、BGMなしで効果音だけ加えて。',
                       '素材1の冒頭0〜4秒を使用、元の音声と音量を半分にして。'])
    assert.equal(openingTrim(brief),undefined);
});

test('explicit source spans constrain the native edit even when a model chooses an interior frame', () => {
  for (const [text,start,end] of [
    ['素材1の冒頭0〜4秒だけ使用し、映像をトリミングして元音の音量は維持。',0,4],
    ['素材1の0秒から4秒までを使って、タイトルに「夜」を表示。',0,4],
    ['00:00〜00:04を使用して、元音声を維持。',0,4],
    ['素材1の00:02〜00:06をそのまま使ってください。',2,6],
    ['素材1の冒頭4秒を切り出し、タイトルに「夜」を表示。',0,4],
    ['素材1の冒頭0〜4秒だけ使用して元の音量を維持。',0,4]
  ]) {
    const constraints=directionConstraints(text);
    assert.deepEqual([constraints.exactStart,constraints.total,constraints.count],[start,end-start,1]);
    const composition = {...draft,totalSeconds:end-start,shots:[{...draft.shots[0],frame:2,sourceStart:17,sound:false}]};
    const result=compile(composition,constraints);
    assert.equal(result.shots[0].sourceStart,start);
    assert.equal(result.shots[0].durationSec,end-start);
    assert.equal(result.shots[0].sound,true);
    if (text.includes('「夜」')) assert.equal(result.shots[0].caption,'夜');
    assert.throws(()=>compile({...draft,totalSeconds:6},constraints),/カット/);
  }
  for (const text of ['「冒頭0〜4秒」をタイトルにして。','字幕を0秒から4秒まで表示。','冒頭4秒は無音にして。',
                      '0〜4秒だけ字幕を表示。','冒頭0〜4秒を除外して残りを使う。'])
    assert.equal(directionConstraints(text).fromBeginning,false);
  assert.throws(()=>directionConstraints('素材1の0秒から4秒までを使用。合計6秒。'),/完成尺/);
});

test('directEdit resolves phone range requests without any model and preserves editorial constraints', async t => {
  const {directEdit}=await import('./direction.mjs');
  const {mkdtemp,rm}=await import('node:fs/promises');
  const {tmpdir}=await import('node:os');
  const {join}=await import('node:path');
  const {promisify}=await import('node:util');
  const {execFile}=await import('node:child_process');
  const temp=await mkdtemp(join(tmpdir(),'aivs-direction-'));
  t.after(()=>rm(temp,{recursive:true,force:true}));
  const path=join(temp,'range.mp4');
  await promisify(execFile)('ffmpeg',['-nostdin','-v','error','-f','lavfi','-i','color=s=32x32:d=7','-c:v','mpeg4',path]);
  const fetch=t.mock.method(globalThis,'fetch',async()=>{throw Error('Model unavailable');});
  const registry=new Map([[source.assetId,{path}]]);
  const run=(direction,cutRange)=>directEdit({project,registry,sourceIds:[source.assetId],direction,cutRange});
  for(const [text,range,start] of [
    ['素材1の0秒から4秒までを1カットで新規編集。元の音声と音量はそのまま',undefined,0],
    ['素材1の00:02〜00:06を1カットで使用。元音声を維持。',{startSec:2,endSec:6},2],
    ['* 素材1の冒頭0〜4秒を使用\n* 元の音声と音量を維持\n* BGM・効果音の追加なし',undefined,0],
    ['素材1を1カットで新規編集。元音声はそのまま。',{startSec:2,endSec:6},2]
  ]) {
    const result=await run(text,range);
    assert.deepEqual(result.shots.map(s=>[s.source,s.sourceStart,s.durationSec,s.sound]),[[1,start,4,true]]);
    assert.deepEqual(result.edited.audioClips.map(a=>[a.bus,a.trimInSec,a.gainDb]),[['source',start,0]]);
  }
  assert.equal(fetch.mock.callCount(),0);
  for (const range of [{startSec:-1,endSec:4},{startSec:2,endSec:2},{startSec:0,endSec:Infinity},null])
    await assert.rejects(run('素材1を使用。',range),/範囲/);
  await assert.rejects(run('素材1の0秒から4秒までを使用。',{startSec:2,endSec:6}),/一致/);
  await assert.rejects(run('素材1の0秒から4秒までを使用し、白い字幕を追加。'),/Ollama/);
  assert.equal(fetch.mock.callCount(),1);
});

test('purpose budgets, visual roles and cut rhythm differ on the same source', async () => {
  const {editorialProfile,purposeDraft}=await import('./direction-purpose.mjs');
  const catalog=Array.from({length:7},(_,i)=>({id:i+1,source:1,at:i*10,duration:70}));
  for (const [text, key, lengths] of [
    ['素材1をSNS用に編集して','social',[3,6,3]],
    ['素材1をバズ用に編集して','reach',[1.5,2,2,2.5]],
    ['素材1を教材用に編集して','lesson',[4,8,8,4]]
  ]) {
    const profile=editorialProfile(text);
    assert.equal(profile.key,key);
    const constraints=productionConstraints(text,{samples:catalog});
    const draft=purposeDraft(profile,constraints,catalog,24);
    assert.deepEqual(draft.shots.map(s=>s.seconds),lengths);
    assert.equal(new Set(draft.shots.map(s=>s.role)).size,draft.shots.length);
    assert.ok(draft.shots.every(s=>s.sound && !s.caption));
    assert.equal(constraints.total,lengths.reduce((a,b)=>a+b,0));
  }
  assert.equal(editorialProfile('タイトルに「教材用」だけ表示'),undefined);
  assert.equal(editorialProfile('バズ用ではなくSNS用にして').key,'social');
  const args=productionConstraints('教材用。2カット各3秒。無音。',{samples:catalog});
  assert.deepEqual(purposeDraft(editorialProfile('教材用'),args,catalog,24).shots.map(s=>s.seconds),[3,3]);
  assert.equal(args.audioMode,'mute');
  const short=catalog.slice(0,1).map(s=>({...s,duration:.933}));
  for(const text of ['SNS用','バズ用','教材用']) {
    const c=productionConstraints(text,{samples:short});
    const d=purposeDraft(editorialProfile(text),c,short,24);
    assert.equal(d.shots.length,1);
    assert.equal(d.shots[0].seconds,22/24);
  }
});

test('purpose edits reach the normal directEdit entry and reserve later visual steps for lessons', async t => {
  const {directEdit}=await import('./direction.mjs');
  const {execFile}=await import('node:child_process');
  const {promisify}=await import('node:util');
  const {mkdtemp,rm}=await import('node:fs/promises');
  const {tmpdir}=await import('node:os');
  const {join}=await import('node:path');
  const tmp=await mkdtemp(join(tmpdir(),'aivs-purpose-'));
  t.after(()=>rm(tmp,{recursive:true,force:true}));
  const file=join(tmp,'source.mp4');
  await promisify(execFile)('ffmpeg',['-v','error','-f','lavfi','-i','color=s=32x32:r=4:d=60','-c:v','mpeg4',file]);
  const ref={...source,durationSec:60};
  const p=createProject({projectId:'project_purpose',sourceRefs:[ref]});
  const registry=new Map([[ref.assetId,{path:file}]]);
  const calls=[];
  t.mock.method(globalThis,'fetch',async(_url,opts)=>{
    const req=JSON.parse(opts.body);
    const choices=req.format?.properties?.id?.enum;
    calls.push(choices);
    if (choices) {
      const selection=JSON.parse(req.messages.at(-1).content);
      assert.ok(selection.structure && selection.observations && selection.purpose);
      assert.equal(selection.suggestedFrame,undefined);
    }
    // Always choose the latest permissible sample, stressing the chronological lookahead.
    const content=choices ? JSON.stringify({id:choices.at(-1)}) : '#1 setting\n#2 action\n#3 result';
    return {ok:true,json:async()=>({message:{content}})};
  });
  const edit=await directEdit({project:p,registry,direction:'素材1を教材用に編集して'});
  assert.equal(edit.purpose,'lesson');
  assert.deepEqual(edit.shots.map(s=>s.durationSec),[4,8,8,4]);
  assert.equal(calls.length,5);
  for (const [i,shot] of edit.shots.entries()) {
    assert.ok(shot.sound && !shot.caption);
    if (i) assert.ok(shot.sourceStart>=edit.shots[i-1].sourceStart+edit.shots[i-1].durationSec);
  }
});

test('lesson defaults yield to explicit sequencing; short lesson cuts stay in order without overlapping', async () => {
  const {editorialProfile,simplePurposeDirection,usesLessonOrder,purposeDraft}=await import('./direction-purpose.mjs');
  const profile=editorialProfile('教材用');
  for (const brief of ['教材用、字幕「完成」を表示','教材用、最初に完成形、その後に手元','教材用、元の音を残さないで','教材用、無音にしないで'])
    assert.equal(simplePurposeDirection(brief,profile),false);
  assert.equal(directionConstraints('教材用、無音にしないで').audioMode,'source');
  assert.equal(directionConstraints('SNS用、元音声は不要').audioMode,'mute');
  for (const direction of ['効果音なしでSNS用に','教材用、BGM・効果音は不要'])
    assert.equal(directionConstraints(direction).audioMode,'source');
  assert.equal(directionConstraints('教材用、元の音を残さないで').audioMode,'mute');
  assert.equal(usesLessonOrder('教材用。最初に完成形、その後に準備',{}),false);
  for (const brief of ['教材用。字幕なし。手順を分かりやすく','教材用に、手順の順番を守って',
      '教材用。最初に字幕「実演」を入れて','教材用。撮影順を守り、最後にテロップ「終了」を入れて'])
    assert.equal(usesLessonOrder(brief,{}),true,brief);
  for (const brief of ['教材用。準備、完成の順に','教材用。最初に字幕「実演」。その後に結末から始める'])
    assert.equal(usesLessonOrder(brief,{}),false,brief);
  const s=[0,3.5,7].map((at,i)=>({id:i+1,source:1,at,duration:8}));
  const c=productionConstraints('教材用に2カット、合計8秒',{samples:s});
  const draft=purposeDraft(profile,c,s,24);
  draft.shots[0].frame=2;
  draft.shots[1].frame=3;
  const edit=compileComposition(project,sources,s,draft,c,true);
  assert.deepEqual(edit.shots.map(shot=>[shot.sourceStart,shot.durationSec]),[[0,4],[4,4]]);
});
