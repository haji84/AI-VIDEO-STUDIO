import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,readFile,readdir,rm} from 'node:fs/promises';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import {savePickedPhoto} from './photos-store.mjs';
test('photo storage retains exact received bytes, deduplicates after reopen and cleans interrupted new transfers',async t=>{
 const folder=await mkdtemp(join(tmpdir(),'aivs-photo-store-'));t.after(()=>rm(folder,{recursive:true,force:true}));
 const input=()=>({extension:'.jpg',body:new Response(new Uint8Array([255,216,255,217])).body,length:'4'});
 assert.equal(await savePickedPhoto(folder,input()),'photosImported');
 const [file]=await readdir(join(folder,'photos'));
 assert.deepEqual(await readFile(join(folder,'photos',file)),Buffer.from([255,216,255,217]));
 assert.equal(await savePickedPhoto(folder,input()),'duplicates');
 await assert.rejects(savePickedPhoto(folder,{...input(),length:'8'}));
 assert.equal((await readdir(join(folder,'photos'))).length,1);
});
