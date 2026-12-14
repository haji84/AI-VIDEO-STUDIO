import {execFile} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {lstat, mkdir, writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {promisify} from 'node:util';
import {buildRenderPlan} from '../../packages/project/project.mjs';
import {verifyBindings} from '../../packages/project/local-store.mjs';

const run = promisify(execFile);
const profiles = {review:[960,540,24], hd:[1280,720,30], fullhd:[1920,1080,30]};
const basicTitle = '.../Titles.localized/Bumper:Opener.localized/Basic Title.localized/Basic Title.moti';
const xml = value => String(value).replace(/[^\u0009\u000A\u000D\u0020-\uD7FF\uE000-\uFFFD\u{10000}-\u{10FFFF}]/gu,'')
  .replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;').replaceAll('>','&gt;');

function savedCuts(plan) {
  const usedAudio = new Set();
  const cuts = plan.video.map(clip => {
    if (clip.layout !== 'single' || clip.speed !== 1 || clip.effects.some(e => e.type !== 'caption' || e.keyframes.length))
      throw new Error('保存済み編集の転送は通常速度の単画面カットと固定字幕に対応しています。');
    const sound = plan.audio.find(a => !usedAudio.has(a.id) && a.assetId === clip.sourceId && a.bus === 'source' &&
      Math.abs(a.trimInSec-clip.sourceInSec)<1e-6 && Math.abs(a.startSec-clip.startSec)<1e-6 &&
      Math.abs(a.endSec-clip.endSec)<1e-6 && a.speed===1 && !a.loop && !a.fadeInSec && !a.fadeOutSec && !a.ducking?.enabled);
    if (sound) usedAudio.add(sound.id);
    return {...clip, audio:Boolean(sound) && !plan.audioBuses.source.muted,
      gain:(sound?.gainDb ?? 0) + plan.audioBuses.source.gainDb};
  });
  if (usedAudio.size !== plan.audio.length) throw new Error('独立した音声トラックまたはフェードを含む編集は、Final Cut Proへの転送に未対応です。');
  return cuts;
}

export function finalCutDocument(project, media, library, mode, name, rolesByClip) {
  const plan = buildRenderPlan(project);
  if (!['rough','saved'].includes(mode)) throw new Error('Final Cut Proに渡す編集方法を選んでください。');
  const [width,height,fps] = mode === 'rough' ? profiles.fullhd : profiles[plan.exportProfile];
  const frame = seconds => Math.round(seconds*fps);
  const time = frames => frames===0 ? '0s' : frames+'/'+fps+'s';
  const formats = [], assets = [], spine = [], ids = new Map();
  let end = 0, titles = 0;
  const cuts = mode === 'saved' ? savedCuts(plan) : plan.sourceRefs.filter(s=>s.mediaKind==='video').map(s=>{
    const available=Math.min(s.durationSec,media.get(s.assetId).videoSeconds);
    const frames=Math.min(5*fps,Math.floor(available*fps+1e-7));
    if (frames<1) throw new Error('1フレーム未満の素材はラフカットに使えません。');
    const middle=Math.floor((available*fps-frames)/2);
    return {sourceId:s.assetId, sourceInSec:Math.max(0,middle)/fps,durationSec:frames/fps,
      audio:s.hasAudio,gain:0,effects:[]};
  });
  if (!cuts.length) throw new Error('先に動画を追加してください。');
  for (const cut of cuts) {
    const item = media.get(cut.sourceId);
    if (!item) throw new Error('タイムラインの素材が見つかりません。');
    let id = ids.get(cut.sourceId);
    if (!id) {
      id='a'+(ids.size+1); ids.set(cut.sourceId,id);
      const f='fmt'+id;
      const rate=/^(\d+)\/(\d+)$/.exec(item.rate);
      if (!rate||!(Number(rate[1])>0&&Number(rate[2])>0&&item.width>0&&item.height>0)) throw new Error('素材のフレームレートまたは画像サイズを確認できません。');
      if (item.timecode && !/^00:00:00[:;]00$/.test(item.timecode)) throw new Error('開始タイムコードがゼロ以外の素材は転送に未対応です。');
      formats.push('<format id="'+f+'" frameDuration="'+rate[2]+'/'+rate[1]+'s" width="'+item.width+'" height="'+item.height+'"/>');
      assets.push('<asset id="'+id+'" name="'+xml(item.label)+'" start="0s" duration="'+Math.round(item.durationSec*1000000)+'/1000000s" hasVideo="1" hasAudio="'+Number(item.hasAudio)+'" format="'+f+'"><media-rep kind="original-media" src="'+xml(pathToFileURL(item.path).href)+'"/></asset>');
    }
    const offset=mode==='rough'?end:frame(cut.startSec);
    const duration=mode==='rough'?frame(cut.durationSec):frame(cut.startSec+cut.durationSec)-offset;
    if (offset<end || duration<1) throw new Error('重なるカットや1フレーム未満のカットは転送できません。');
    if (offset>end) spine.push('<gap name="Gap" offset="'+time(end)+'" duration="'+time(offset-end)+'"/>');
    const start=frame(cut.sourceInSec);
    const parts=[];
    if (cut.audio && cut.gain) parts.push('<adjust-volume amount="'+cut.gain+'dB"/>');
    for (const effect of cut.effects) {
      const begin=frame(effect.startSec), stop=Math.min(duration,frame(effect.endSec));
      if (stop<=begin) throw new Error('1フレーム未満の字幕は転送できません。');
      const text=xml(effect.parameters.text), style='style'+(++titles);
      parts.push('<title ref="basic" name="'+text+'" lane="'+titles+'" offset="'+time(start+begin)+'" start="0s" duration="'+time(stop-begin)+'"><text><text-style ref="'+style+'">'+text+'</text-style></text><text-style-def id="'+style+'"><text-style font="Hiragino Sans" fontSize="'+Math.round(height/16)+'" fontColor="1 1 1 1" alignment="center"/></text-style-def><adjust-transform position="0 -36"/></title>');
    }
    const role = rolesByClip?.get(cut.clipId);
    if (role) parts.push('<marker start="'+time(start)+'" duration="'+time(1)+'" value="'+xml(role)+'"/>');
    spine.push('<asset-clip name="'+xml(item.label)+'" ref="'+id+'" offset="'+time(offset)+'" start="'+time(start)+'" duration="'+time(duration)+'" srcEnable="'+(cut.audio?'all':'video')+'">'+parts.join('')+'</asset-clip>');
    end=offset+duration;
  }
  const resources=['<format id="seq" frameDuration="1/'+fps+'s" width="'+width+'" height="'+height+'" colorSpace="1-1-1 (Rec. 709)"/>',...formats,...assets];
  if(titles) resources.push('<effect id="basic" name="Basic Title" uid="'+basicTitle+'"/>');
  return {cuts:cuts.length,frames:end,fps,xml:['<?xml version="1.0" encoding="UTF-8"?>','<!DOCTYPE fcpxml>','<fcpxml version="1.10">',
    '<import-options><option key="library location" value="'+xml(pathToFileURL(library).href)+'"/><option key="copy assets" value="0"/></import-options>',
    '<resources>',...resources,'</resources><event name="AI VIDEO STUDIO"><project name="'+xml(name)+'">',
    '<sequence format="seq" duration="'+time(end)+'" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k"><spine>',
    ...spine,'</spine></sequence></project></event></fcpxml>'].join('\n')};
}

export async function openInFinalCut({project,registry,folder,mode,probe,rolesByClip}) {
  if(process.platform!=='darwin')throw new Error('Final Cut Pro連携はMacで利用できます。');
  if(!['rough','saved'].includes(mode))throw new Error('編集方法を確認してください。');
  const ids=new Set(mode==='rough'?project.sourceRefs.filter(s=>s.mediaKind==='video').map(s=>s.assetId):project.timeline.map(c=>c.sourceId));
  const used=project.sourceRefs.filter(s=>ids.has(s.assetId));
  const paths=await verifyBindings(project,project.sourceRefs.map(s=>({assetId:s.assetId,path:registry.get(s.assetId)?.path})));
  const media=new Map();
  for(const s of used){
    const info=await probe(paths[s.assetId],true);
    media.set(s.assetId,{...s,...info,path:paths[s.assetId],label:registry.get(s.assetId).label});
  }
  const directory=join(folder,'Final Cut Pro');
  await mkdir(directory,{recursive:true,mode:0o700});
  if(!(await lstat(directory)).isDirectory())throw new Error('Final Cut Proの保存先を確認してください。');
  const library=join(directory,'AI VIDEO STUDIO.fcpbundle');
  const tag=randomUUID().slice(0,8);
  const name=(project.name||'AI VIDEO STUDIO')+' ・ '+(mode==='rough'?'ラフカット':'保存済み編集')+' ・ '+tag;
  const doc=finalCutDocument(project,media,library,mode,name,rolesByClip);
  const file=join(directory,tag+'.fcpxml');
  await writeFile(file,doc.xml,{flag:'wx',mode:0o600});
  try { await run('/usr/bin/open',['-b','com.apple.FinalCut',file],{timeout:20000}); }
  catch { throw new Error('Final Cut Proを起動できませんでした。作業フォルダ内のFinal Cut ProにFCPXMLを保存しました。'); }
  return {name,cuts:doc.cuts,durationSec:doc.frames/doc.fps};
}
