import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,readFile,readdir,rm,writeFile} from 'node:fs/promises';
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

test('reselecting the same Picker photo preserves the first rendition and verifies it before deduplicating',async t=>{
 const folder=await mkdtemp(join(tmpdir(),'aivs-photo-id-'));t.after(()=>rm(folder,{recursive:true,force:true}));
 const input=(itemId,value)=>({itemId,extension:'.jpg',body:new Response(Buffer.from(value)).body,length:String(value.length)});
 assert.equal(await savePickedPhoto(folder,input('photo-one','first')),'photosImported');
 const [file]=await readdir(join(folder,'photos'));
 assert.equal(await savePickedPhoto(folder,input('photo-one','second')),'duplicates');
 assert.equal(await readFile(join(folder,'photos',file),'utf8'),'first');
 assert.equal(await savePickedPhoto(folder,input('other-id','first')),'duplicates');
 assert.equal(await savePickedPhoto(folder,input('other-id','new-encoding')),'duplicates');
 assert.deepEqual(await readdir(join(folder,'photos')),[file]);
 await writeFile(join(folder,'photos',file),'wrong');
 await assert.rejects(savePickedPhoto(folder,input('photo-one','redownload')),/PHOTO_EXISTING_BYTES_CHANGED/);
 await rm(join(folder,'photos',file));
 assert.equal(await savePickedPhoto(folder,input('photo-one','replacement')),'photosImported');
 assert.equal((await readdir(join(folder,'photos'))).length,1);
});
