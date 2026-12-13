import test from 'node:test';
import assert from 'node:assert/strict';
import {createProject} from '../../packages/project/project.mjs';
import {finalCutDocument} from './final-cut.mjs';

const source = (assetId, durationSec) => ({assetId, durationSec, mediaKind:'video',
  hasAudio:true, sha256:'0'.repeat(64), offsetSec:0, driftPpm:0, syncStatus:'master'});
function example(){
  const sources=[source('asset_'+ 'a'.repeat(32),20),source('asset_'+ 'b'.repeat(32),1.1)];
  const p=createProject({projectId:'project_test',sourceRefs:sources});
  const media=new Map(sources.map(s=>[s.assetId,{...s,width:1920,height:1080,rate:'30/1',
    videoSeconds:s.durationSec,path:'/tmp/撮影 & test/'+s.assetId+'.mp4',label:'Clip <A>'}]));
  return {p, media, document:mode=>finalCutDocument(p,media,'/tmp/Test.fcpbundle',mode,'A & B')};
}

test('rough cut takes at most five seconds per video, aligns frames and links local originals',()=>{
  const {p,document}=example(),before=JSON.stringify(p),d=document('rough');
  assert.equal(d.cuts,2);assert.equal(d.frames,183);assert.equal(d.fps,30);
  assert.match(d.xml,/offset="0s" start="225\/30s" duration="150\/30s"/);
  assert.match(d.xml,/offset="150\/30s" start="0s" duration="33\/30s"/);
  assert.match(d.xml,/key="copy assets" value="0"/);assert.match(d.xml,/name="A &amp; B"/);
  assert.match(d.xml,/name="Clip &lt;A&gt;"/);assert.equal(before,JSON.stringify(p));
});
test('saved editable clip carries trim and caption offsets, rejects unrepresentable edits',()=>{
  const {p,document}=example();
  p.timeline=[{clipId:'clip_one',sourceId:'asset_'+ 'a'.repeat(32),sourceInSec:2,durationSec:4,startSec:1,
    speed:1,layout:'single',effects:[{effectId:'effect_test',version:1,type:'caption',startSec:.5,
      endSec:2,parameters:{text:'字幕 <1>'},keyframes:[]}]}];
  const d=document('saved');assert.equal(d.frames,120);assert.match(d.xml,/<gap name="Gap" offset="0s" duration="24\/24s"/);
  assert.match(d.xml,/srcEnable="video"/);assert.match(d.xml,/<title .*offset="60\/24s".*duration="36\/24s"/);
  assert.match(d.xml,/字幕 &lt;1&gt;/);
  assert.doesNotMatch(d.xml,/<marker /);
  const roles=new Map([['clip_one','手順 <1> & 確認']]);
  const withRole=finalCutDocument(p,example().media,'/tmp/Test.fcpbundle','saved','教材',roles);
  assert.match(withRole.xml,/<\/title><marker start="48\/24s" duration="1\/24s" value="手順 &lt;1&gt; &amp; 確認"\/><\/asset-clip>/);
  p.timeline[0].speed=2;assert.throws(()=>document('saved'),/通常速度/);
});
