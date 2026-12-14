import {createHash} from 'node:crypto';
import {spawn} from 'node:child_process';
import {access, lstat, readFile} from 'node:fs/promises';
import {constants} from 'node:fs';
import {homedir} from 'node:os';
import {join, resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {DatabaseSync} from 'node:sqlite';
import {setTimeout as delay} from 'node:timers/promises';

const home = homedir();
const folder = join(home, 'Library/Application Support/AI VIDEO STUDIO/remote-edit');
const editor = 'http://127.0.0.1:8765';
const runtime = join(home, 'Applications/指示で動画編集.app/Contents/Resources/editor');
const env = {...process.env, PATH:'/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin',
  PYTHONDONTWRITEBYTECODE:'1', OLLAMA_HOST:'127.0.0.1:11434', OLLAMA_NO_CLOUD:'1'};

export async function loadConfig(file) {
  const stat = await lstat(file);
  if (!stat.isFile() || stat.uid !== process.getuid() || (stat.mode & 0o077)) throw Error('CONFIG_PERMISSIONS');
  const config = JSON.parse(await readFile(file, 'utf8'));
  const url = new URL(config.origin);
  if (url.protocol !== 'https:' || url.origin !== config.origin ||
      ![config.siteToken,config.deviceToken].every(v=>typeof v==='string' && v.length>=16 && v.length<=8192 && !/\s/.test(v)))
    throw Error('CONFIG_INVALID');
  return config;
}

export function catalogFor(state) {
  if (!state?.finalCutAvailable || state.directionSourceSelection !== 1) throw Error('EDITOR_UPGRADE_REQUIRED');
  const {projectId,revision,sourceRefs} = state.session.project;
  if (typeof projectId!=='string' || !projectId || !Number.isSafeInteger(revision) || !Array.isArray(sourceRefs))
    throw Error('EDITOR_STATE_INVALID');
  const ids = sourceRefs.filter(s=>s.mediaKind==='video').map(s=>s.assetId);
  if (ids.some(id=>typeof id!=='string' || !id) || new Set(ids).size!==ids.length) throw Error('EDITOR_STATE_INVALID');
  const stamp = createHash('sha256').update(JSON.stringify([projectId,revision,ids])).digest('hex');
  return {projectId,revision,ids,catalog:{stamp,numbers:ids.map((_,i)=>i+1)}};
}

async function requestLocal(path,options={}) {
  return fetch(editor+path,{signal:AbortSignal.timeout(5000),redirect:'error',...options});
}

async function startIfNeeded(probe, command, args, attempts) {
  if (await probe()) return;
  const proc = spawn(command,args,{env,stdio:'ignore',detached:true});
  let stopped=false;
  proc.once('error',()=>{stopped=true;});
  proc.once('exit',()=>{stopped=true;});
  proc.unref();
  for (let i=0;i<attempts;i++) {
    await delay(300);
    if (await probe()) return;
    if (stopped) break;
  }
  throw Error('LOCAL_SERVICE_UNAVAILABLE');
}

export async function snapshot() {
  async function editorAvailable() {
    try { return (await requestLocal('/')).ok; } catch { return false; }
  }
  await startIfNeeded(editorAvailable, join(runtime,'start-mac.command'), ['--no-open-browser'], 400);
  const token = (await (await requestLocal('/')).text()).match(/const token='([a-f0-9]{64})'/)?.[1];
  if (!token) throw Error('EDITOR_STATE_INVALID');
  const response = await requestLocal('/api/state',{headers:{'X-AIVS-Token':token}});
  if (!response.ok) throw Error('EDITOR_STATE_INVALID');
  return {...catalogFor(await response.json()),token};
}

async function ensureModel() {
  const local = async()=>{
    try { const r=await fetch('http://127.0.0.1:11434/api/version',{redirect:'error',signal:AbortSignal.timeout(3000)});
      return r.ok && typeof (await r.json()).version==='string'; } catch { return false; }
  };
  if (await local()) return;
  const executable = ['/opt/homebrew/bin/ollama','/usr/local/bin/ollama'];
  for (const path of executable) {
    try { await access(path, constants.X_OK); } catch { continue; }
    return startIfNeeded(local,path,['serve'],100);
  }
  throw Error('MODEL_UNAVAILABLE');
}

export function remoteClient(config) {
  return async (path,body) => {
    if (path!=='/mac/claim' && path!=='/mac/finish') throw Error('REMOTE_ROUTE');
    const r = await fetch(config.origin+path,{method:'POST',redirect:'error',signal:AbortSignal.timeout(15000),
      headers:{'Content-Type':'application/json','OAI-Sites-Authorization':'Bearer '+config.siteToken,
        'X-Edit-Device':config.deviceToken},body:JSON.stringify(body)});
    if (!r.ok) throw Error('REMOTE_HTTP_'+r.status);
    return path==='/mac/claim' ? r.json() : undefined;
  };
}

export function openJournal(file) {
  const db=new DatabaseSync(file);
  db.exec("PRAGMA busy_timeout=5000; PRAGMA synchronous=FULL; CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,status TEXT NOT NULL)");
  db.exec("CREATE TABLE IF NOT EXISTS pending_ack(id TEXT PRIMARY KEY,lease TEXT NOT NULL)");
  return db;
}

// The insertion commits before the only request with native side effects. A missing response
// is permanently uncertain, including across process crashes and lease redelivery.
export async function processJob(job, initial, {db,readState=snapshot,ensureReady=ensureModel,submit=submitEdit}) {
  if (!job || typeof job.id!=='string' || !/^[A-Za-z0-9_-]{1,128}$/.test(job.id) ||
      typeof job.lease!=='string' || !job.lease || job.lease.length>256) throw Error('BAD_CLAIM');
  const prior=db.prepare('SELECT status FROM jobs WHERE id=?').get(job.id);
  if (prior) return prior.status;
  let status='failed', current, ids;
  try {
    current=await readState();
    if (job.catalogStamp!==initial.catalog.stamp || current.catalog.stamp!==job.catalogStamp ||
        typeof job.direction!=='string' || !job.direction.trim() || job.direction.length>2000 ||
        !Array.isArray(job.sourceNumbers) || new Set(job.sourceNumbers).size!==job.sourceNumbers.length ||
        job.sourceNumbers.some(n=>!Number.isInteger(n) || n<1 || n>current.ids.length)) throw Error('JOB_INVALID');
    ids=job.sourceNumbers.length ? job.sourceNumbers.map(n=>current.ids[n-1]) : current.ids;
    if (!ids.length || ids.length>24) throw Error('SOURCE_COUNT');
    await ensureReady();
  } catch(error) {
    const reason=['EDITOR_UPGRADE_REQUIRED','EDITOR_STATE_INVALID','LOCAL_SERVICE_UNAVAILABLE','MODEL_UNAVAILABLE','JOB_INVALID','SOURCE_COUNT'].includes(error.message) ? error.message : 'LOCAL_PRECHECK';
    console.error('EDIT_FAILED', job.id, reason);
    db.prepare("INSERT OR IGNORE INTO jobs VALUES(?,'failed')").run(job.id);
    return db.prepare('SELECT status FROM jobs WHERE id=?').get(job.id).status;
  }
  const claimed=db.prepare("INSERT OR IGNORE INTO jobs VALUES(?,'uncertain')").run(job.id);
  if (!claimed.changes) return db.prepare('SELECT status FROM jobs WHERE id=?').get(job.id).status;
  try { status=await submit(current,job.direction,ids,job.cutRange); } catch { status='uncertain'; }
  db.prepare('UPDATE jobs SET status=? WHERE id=?').run(status,job.id);
  return status;
}

async function submitEdit(current,direction,sourceIds,cutRange) {
  const response=await requestLocal('/api/direction',{method:'POST',signal:AbortSignal.timeout(60*60*1000),
    headers:{'X-AIVS-Token':current.token,'X-AIVS-Revision':String(current.revision),'Content-Type':'application/json'},
    body:JSON.stringify({direction,sourceIds,projectId:current.projectId,cutRange})});
  if (!response.ok) {
    // Editor errors may contain private directions or paths. Log only fixed categories.
    const message=String((await response.json().catch(()=>({}))).error ?? '');
    const known=[
      [/REVISION_CONFLICT|プロジェクトが変わ/, 'PROJECT_CHANGED'],
      [/処理が終わるまで/, 'EDITOR_BUSY'],
      [/書き起こし|追加音源・速度変更/, 'UNSUPPORTED_DIRECTION'],
      [/コマを読み取れ|解析用のPython/, 'MEDIA_ANALYSIS'],
      [/Ollama|映像モデル/, 'LOCAL_MODEL'],
      [/素材.*長さに収まり|動画が短すぎ/, 'SOURCE_DURATION'],
      [/Final Cut Proを起動/, 'FCP_OPEN']
    ];
    const category=known.find(([pattern])=>pattern.test(message))?.[1] ?? 'EDITOR_REJECTED';
    console.error('EDIT_HTTP', response.status, category);
    return response.status>=500 || category==='FCP_OPEN' ? 'uncertain' : 'failed';
  }
  const result=await response.json();
  return Number.isInteger(result.cuts) && result.cuts>0 && result.durationSec>0 ? 'done' : 'uncertain';
}

export async function flushAcks(remote,db) {
  const del=db.prepare('DELETE FROM pending_ack WHERE id=? AND lease=?');
  for (const row of db.prepare('SELECT id,lease,status FROM pending_ack JOIN jobs USING(id)').all()) {
    try { await remote('/mac/finish',row); }
    catch(error) {
      if(error.message!=='REMOTE_HTTP_409') throw error;
      // The lease was renewed or the request expired. A fresh lease can reuse the journal.
    }
    del.run(row.id,row.lease);
  }
}

export async function pollOnce(remote,db) {
  await flushAcks(remote,db);
  const current=await snapshot();
  const {job}=await remote('/mac/claim',{catalog:current.catalog});
  if (!job) return;
  await processJob(job,current,{db});
  db.prepare('INSERT OR REPLACE INTO pending_ack(id,lease) VALUES(?,?)').run(job.id,job.lease);
  await flushAcks(remote,db);
}

if (process.argv[1] && pathToFileURL(resolve(process.argv[1])).href===import.meta.url) {
  process.umask(0o077);
  try {
    const config=await loadConfig(join(folder,'config.json'));
    if (!process.argv.includes('--check-config')) {
      const db=openJournal(join(folder,'receipts.sqlite3'));
      try { await pollOnce(remoteClient(config),db); } finally { db.close(); }
    }
  } catch(error) {
    // Never expose edit directions, library paths, secrets or response bodies to launchd logs.
    console.error(/^[A-Z_]+(?:_\d+)?$/.test(error.message) ? error.message : 'RECEIVER_UNAVAILABLE');
    process.exitCode=1;
  }
}
