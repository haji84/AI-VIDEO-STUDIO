import test from 'node:test';
import assert from 'node:assert/strict';
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
import {mkdtemp,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {createProject} from '../../packages/project/project.mjs';
import {directEdit,directionConstraints} from './direction.mjs';
import {editorialProfile,simplePurposeDirection} from './direction-purpose.mjs';
import {highlightIntent,highlightProfile,credibleHighlight,rankedHighlightChoices} from './direction-highlights.mjs';

test('recognizes requests in ordinary Japanese and respects explicit opt-outs and quoted titles',()=>{
  for (const brief of ['素材1の見どころを探して','見ている人が面白いと思える場所を見つけて編集して','視聴者が面白いと思う場面を集めて']) {
    assert.equal(highlightIntent(brief),'requested');
    assert.ok(simplePurposeDirection(brief,highlightProfile));
  }
  for (const text of ['見どころを2つ選んで','２箇所の見どころを探して','ハイライトを二つ見つけて','素材1の面白いシーンを2箇所選んで'])
    assert.equal(directionConstraints(text).count,2,text);
  assert.equal(directionConstraints('字幕「見どころを2つ」を表示').count,undefined);
  assert.ok(simplePurposeDirection('動画内から見どころを見つけて',highlightProfile));
  assert.equal(highlightIntent('SNS用にして',editorialProfile('SNS用にして')),'automatic');
  assert.equal(highlightIntent('SNS用、見どころの抽出は不要',editorialProfile('SNS用')),undefined);
  assert.equal(highlightIntent('字幕「見どころ」を表示して'),undefined);
  assert.equal(highlightIntent('手順を教材用に編集して',editorialProfile('教材用')),undefined);
});

test('measured peaks and quiet meaningful scenes compete without rewarding dark frames or duplicating a used range',()=>{
  const items=[{id:1,at:10,rank:0,interest:0,highlight:{score:1}},
    {id:2,at:12,rank:1.8,interest:1,highlight:{score:.9}},
    {id:3,at:19,rank:3,interest:3}].map(s=>({...s,source:1,duration:30}));
  assert.deepEqual(items.map(credibleHighlight),[false,true,true]);
  assert.deepEqual(rankedHighlightChoices(items,[{source:1,start:8,end:12}],{seconds:5},24).map(s=>s.id),[3]);
  assert.equal(credibleHighlight({interest:1,highlight:{score:.01}}),false);
});

test('a visible event between the seven old sample times reaches the normal timeline with original sound',async t=>{
  const dir=await mkdtemp(join(tmpdir(),'aivs-highlight-edit-'));
  t.after(()=>rm(dir,{recursive:true,force:true}));
  const path=join(dir,'test.mp4');
  await promisify(execFile)('ffmpeg',['-v','error','-f','lavfi','-i','color=black:s=96x64:r=10:d=60',
    '-f','lavfi','-i','anullsrc=r=8000:cl=mono','-vf',"drawbox=x=20:y=15:w=50:h=30:color=white:t=fill:enable='between(t,24,26)'",
    '-t','60','-c:v','mpeg4','-c:a','aac',path]);
  const source={assetId:'asset_'+'a'.repeat(32),sha256:'b'.repeat(64),mediaKind:'video',durationSec:60,
    hasAudio:true,offsetSec:0,driftPpm:0,syncStatus:'master'};
  const input={project:createProject({projectId:'project_highlight',sourceRefs:[source]}),registry:new Map([[source.assetId,{path}]])};
  let flat=false,assessed=0;
  t.mock.method(globalThis,'fetch',async(url,opts)=>{
    assert.ok(String(url).startsWith('http://127.0.0.1:11434/'));
    const q=JSON.parse(opts.body),ids=q.format.properties.id?.enum;
    if (!ids) {assert.equal(q.messages.at(-1).images.length,1);assessed++;}
    const value=ids ? {id:ids.find(n=>n>0)} : {interest:flat?0:1,observation:flat?'暗い画面':'画面中央に明暗の変化'};
    return {ok:true,json:async()=>({message:{content:JSON.stringify(value)}})};
  });
  const direction='素材1の見どころを1カット、合計4秒に編集して';
  const edit=await directEdit({...input,direction});
  assert.equal(edit.purpose,'highlights');
  assert.equal(edit.shots.length,1);
  const shot=edit.shots[0];
  assert.ok(assessed>=2 && shot.sourceStart<26.5 && shot.sourceStart+4>24);
  assert.equal(shot.sound,true);
  assert.match(shot.role,/前後の映像に変化/);
  flat=true;
  await assert.rejects(directEdit({...input,direction}),/見どころとして選べる場面/);
  await assert.rejects(directEdit({...input,direction:'見どころだけで編集して。字幕「ハイライト」を最初に入れて'}),/見どころとして選べる場面/);
});
