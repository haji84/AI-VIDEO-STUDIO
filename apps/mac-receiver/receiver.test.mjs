import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,rm,writeFile,chmod} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {catalogFor,loadConfig,openJournal,processJob,flushAcks} from './receiver.mjs';

const project={projectId:'project_A',revision:3,sourceRefs:[
  {assetId:'first',mediaKind:'video'},{assetId:'sound',mediaKind:'audio'},{assetId:'second',mediaKind:'video'}]};
const state=(p=project)=>({directionSourceSelection:1,finalCutAvailable:true,session:{project:p}});
const current=catalogFor(state());
const job={id:'a',lease:'lease-1',catalogStamp:current.catalog.stamp,direction:'素材2の冒頭から1秒。',sourceNumbers:[2]};
const deps={readState:async()=>current,ensureReady:async()=>{}};

test('only a fingerprint and numbered video catalog leave the Mac; revision, project and order bind it',()=>{
  assert.deepEqual(Object.keys(current.catalog).sort(),['numbers','stamp']);
  assert.deepEqual(current.catalog.numbers,[1,2]);assert.match(current.catalog.stamp,/^[a-f0-9]{64}$/);
  for(const p of [{revision:4},{projectId:'different'},{sourceRefs:[...project.sourceRefs].reverse()}])
    assert.notEqual(catalogFor(state({...project,...p})).catalog.stamp,current.catalog.stamp);
  assert.throws(()=>catalogFor({...state(),directionSourceSelection:undefined}),/UPGRADE/);
});

test('target the original second video, record completion before ACK and never rerun after restart',async()=>{
  const dir=await mkdtemp(join(tmpdir(),'aivs-remote-')),path=join(dir,'receipts');
  let db=openJournal(path), calls=0;
  const submit=async (s,d,ids)=>{calls++;assert.deepEqual(ids,['second']);return 'done';};
  try {
    assert.equal(await processJob(job,current,{db,...deps,submit}),'done');
    db.close();db=openJournal(path);
    assert.equal(await processJob({...job,lease:'lease-2'}, current,{db,...deps,submit}),'done');
    assert.equal(calls,1);
  } finally {db.close();await rm(dir,{recursive:true,force:true});}
});

test('stale revision or invalid selection causes no edit; uncertain edit cannot be replayed',async()=>{
  const db=openJournal(':memory:');let calls=0;
  try {
    const submit=async()=>{calls++;throw Error('connection lost');};
    for(const [id,change] of [['b',{catalogStamp:'different'}],['c',{sourceNumbers:[0]}],['d',{sourceNumbers:[1,1]}]])
      assert.equal(await processJob({...job,id,...change},current,{db,...deps,submit}),'failed');
    const changed=catalogFor(state({...project,revision:9}));
    assert.equal(await processJob({...job,id:'e'}, current,{db,...deps,readState:async()=>changed,submit}),'failed');
    assert.equal(calls,0);
    assert.equal(await processJob(job,current,{db,...deps,submit}),'uncertain');
    assert.equal(await processJob(job,current,{db,...deps,submit}),'uncertain');
    db.prepare("INSERT INTO jobs VALUES('crashed','uncertain')").run();
    assert.equal(await processJob({...job,id:'crashed'},current,{db,...deps,submit}),'uncertain');
    assert.equal(calls,1);
  } finally {db.close();}
});

test('configuration accepts only private files and exact HTTPS origins',async()=>{
  const dir=await mkdtemp(join(tmpdir(),'aivs-config-')),path=join(dir,'config.json');
  const write=origin=>writeFile(path,JSON.stringify({origin,siteToken:'s'.repeat(30),deviceToken:'d'.repeat(30)}),{mode:0o600});
  try {
    for(const origin of ['http://example.org','https://example.org/path','https://x@example.org']){
      await write(origin);await assert.rejects(loadConfig(path));
    }
    await write('https://example.org');assert.equal((await loadConfig(path)).origin,'https://example.org');
    await chmod(path,0o644);await assert.rejects(loadConfig(path),/PERMISSIONS/);
  } finally {await rm(dir,{recursive:true,force:true});}
});

test('lost acknowledgments retry the receipt without another local edit',async()=>{
  const db=openJournal(':memory:');
  try {
    db.prepare("INSERT INTO jobs VALUES('test','done')").run();
    db.prepare("INSERT INTO pending_ack VALUES('test','lease')").run();
    await assert.rejects(flushAcks(async()=>{throw Error('offline');},db),/offline/);
    let calls=0;
    await flushAcks(async(path,row)=>{
      assert.equal(path,'/mac/finish');assert.deepEqual({...row},{id:'test',lease:'lease',status:'done'});calls++;
    },db);
    await flushAcks(async()=>{calls++;},db);
    assert.equal(calls,1);
  } finally {db.close();}
});
