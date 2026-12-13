// Creative Codes and YouTube Shorts creator interviews emphasize an opening, development,
// and a payoff. Columbia CTL recommends one learning goal and manageable segments.
// The durations below are editorial defaults, not platform limits or predicted engagement.
const profiles = [
  {key:'lesson', label:'教材', match:/教材|研修(?:用|動画)|チュートリアル|学習(?:用|動画)/iu,
    seconds:[4,8,8,4], roles:['観察するポイント','手順の導入','手順の続き','結果の確認'],
    guide:'素材で確認できる学習目標を一つに絞り、手順を撮影順に分け、最後に結果を確認する。'},
  {key:'reach', label:'バズ用ショート', match:/バズ(?:用|向け|狙い|を狙|りそう|らせ|る|系)?|拡散(?:用|向け|狙い|を狙)/iu,
    seconds:[1.5,2,2,2.5], roles:['目を引く瞬間','状況の提示','変化の展開','見返りとなる結末'],
    guide:'一目で伝わる変化や意外な瞬間を最初に置き、短く展開し、映像で確かめられる結末を見せる。'},
  {key:'social', label:'SNS', match:/\bSNS\b|SNS(?=[用向動投にでをの])|TikTok|Instagram|インスタ|リール|YouTube\s*(?:Shorts?|ショート)/iu,
    seconds:[3,6,3], roles:['見どころ','状況が伝わる本編','印象に残る締め'],
    guide:'見どころを先に示し、本編で状況を伝え、余韻のある画で締める。'}
];

export function editorialProfile(direction) {
  const text = direction.normalize('NFKC').replace(/「[^」]*」|『[^』]*』|"[^"]*"/gu,'');
  for (const profile of profiles) {
    const match = text.match(profile.match);
    if (match && !/^(?:用|向け)?(?:で(?:は|なく)|じゃな|以外|は不要|にしない)/u.test(text.slice(match.index+match[0].length)))
      return profile;
  }
}

// Only directions wholly covered by the preset and enforced constraints bypass the prose
// planner. Custom scene requests, dialogue, ordering, and captions keep its full context.
export function simplePurposeDirection(direction, profile) {
  const text = direction.normalize('NFKC')
    .replace(/(?:動画|素材)(?:の)?(?:全体|全編)(?:から)?|(?:見どころ|見所|ハイライト|見せ場)|(?:見ている人|視聴者)(?:が|に)?|(?:面白い|面白そうな|おもしろい)(?:と思える|と思う)?(?:ところ|所|場所|部分|場面|シーン|瞬間)?/gu,'')
    .replace(profile.match,'').replace(/\s+/gu,'');
  const token = /(?:[。、,.;!・]|FinalCutPro|この|選択した|素材(?:番号)?\d+番?|\d+本目|\d+(?:\.\d+)?(?:カット|秒|分)|合計|全体|元の?|原音|音声|音量|そのまま|維持|保持|残し|無音|消音|ミュート|字幕|なし|無し|不要|だけ|のみ|向け|狙い|用|短尺|短く|ショート|動画内|全体から|から|(?:[0-9]+|[一二三四五六七八九十])(?:つ|箇所|ヶ所|か所|個)|見つけて|探して|選んで|選び|つないで|繋いで|集めて|抜き出して|切り出して|ところ|場面|動画|映像|新しい|新規|プロジェクト|編集|投稿|作成|作っ|仕上げ|まとめ|お願い|ください|する|して|し|て|で|を|と|に|の|は|も|が|向けた)/iyu;
  while (token.lastIndex < text.length) if (!token.test(text)) return false;
  return true;
}

export function usesLessonOrder(direction, constraints) {
  const text=direction.normalize('NFKC').replace(/「[^」]*」|『[^』]*』|"[^"]*"/gu,'');
  // An instruction about caption placement or preserving the recorded order does
  // not reorder the images. Leave any following scene instructions in the text.
  const sceneText=text
    .replace(/(?:手順|撮影|収録|記録|時系列|元動画|元の素材)(?:どおり|通り|の順(?:番|序)?|順(?:番|序)?)/gu,'')
    .replace(/(?:先に|最初に|最後に|冒頭に|末尾に|次に|(?:第?\d+|一|二|三)カット目(?:の(?:冒頭|末尾))?に)\s*(?:字幕|テロップ|タイトル|見出し)/gu,'字幕');
  // Named scene sequences, reversals, explicit in-points and repeated footage stay with
  // the user's requested ordering, including when the draft also has a learning goal.
  return constraints.exactStart===undefined && !constraints.fromBeginning &&
    !/逆順|逆時系列|時系列.*(?:崩|無視)|先に|最初に|最後に|その後|続いて|次に|から始|見せてから|見せた後|から順に|の順|リプレイ|繰り返|反復|カット目/u.test(sceneText);
}

function roleIndices(profile,count) {
  return Array.from({length:count},(_,i)=>count===1 ? 0 : Math.round(i*(profile.roles.length-1)/(count-1)));
}

export function addPurposeRoles(profile, shots) {
  const roles=roleIndices(profile,shots.length);
  for (const [index,shot] of shots.entries()) {
    const role=shots.length===1 ? profile.label+'の要点' : profile.roles[roles[index]];
    shot.role=(role+'：'+shot.role).slice(0,200);
  }
}

export function purposeDraft(profile, constraints, samples, fps) {
  const {count,total} = constraints;
  if (!count || count>32 || !total) return;
  const roles = profile.roles;
  const indices = roleIndices(profile,count);
  const weights = indices.map(i=>constraints.each ? 1 : profile.seconds[i]);
  const sum = weights.reduce((a,b)=>a+b,0);
  const totalFrames = Math.round(total*fps);
  if (totalFrames<count) throw new Error('指定した完成尺にカット数が収まりません。');
  let cursor=0, weight=0;
  const shots=indices.map((roleIndex,index)=>{
    weight+=weights[index];
    const end=Math.max(cursor+1,Math.min(totalFrames-(count-index-1),Math.round(totalFrames*weight/sum)));
    const frames=end-cursor, seconds=frames/fps;
    cursor=end;
    const available=samples.filter(s=>(!constraints.singleSource || s.source===constraints.singleSource) &&
      Math.floor(s.duration*fps+1e-7)>=frames);
    const suggested=available[Math.round((available.length-1)*index/Math.max(1,count-1))];
    if (!suggested) return;
    return {frame:suggested.id,seconds,sourceStart:-1,role:count===1 ? profile.label+'の要点' : roles[roleIndex],caption:'',sound:true};
  });
  if (shots.some(s=>!s)) return;
  return {issue:'',title:profile.label+'編集',totalSeconds:total,shots};
}
