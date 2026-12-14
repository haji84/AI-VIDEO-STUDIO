import test from 'node:test';
import assert from 'node:assert/strict';
import {createGooglePhotosImport} from './google-photos.mjs';

async function picker(items, download, options={}) {
  let auth;
  const app=await createGooglePhotosImport({client:{clientId:'fixture.apps.googleusercontent.com'},
    openExternal:async url=>{auth=new URL(url);},retryDelayMs:1,
    request:async (url, opts={})=>{
      const u=new URL(url);
      if(u.hostname==='oauth2.googleapis.com')return Response.json({access_token:'fixture-token',expires_in:3600});
      if(u.pathname==='/v1/sessions')return Response.json({id:'fixture',pickerUri:'https://photos.google.com/picker/fixture'});
      if(u.pathname==='/v1/sessions/fixture')return opts.method==='DELETE'?new Response(null,{status:204}):Response.json({mediaItemsSet:true});
      if(u.pathname==='/v1/mediaItems')return Response.json({mediaItems:items});
      return download(u,opts);
    },...options});
  await app.start({origin:'http://127.0.0.1:8765',projectKey:'p',maxCount:10});
  await app.authorize(new URLSearchParams({state:auth.searchParams.get('state'),code:'fixture'}),'p');
  return app;
}
const video=id=>({id,type:'VIDEO',mediaFile:{filename:'test.mp4',baseUrl:'https://lh3.googleusercontent.com/p/'+id,
  mediaFileMetadata:{videoMetadata:{processingStatus:'READY'}}}});

test('transient download retries are bounded and expose byte and item progress without credentials',async()=>{
  let tries=0, app;
  app=await picker([video('one')],async()=>++tries===1?new Response(null,{status:503}):new Response(new Uint8Array([1,2,3]),{headers:{'content-type':'video/mp4','content-length':'3'}}));
  assert.equal(app.state('p').pickerUrl,'https://photos.google.com/picker/fixture');
  assert.equal(app.state('another').pickerUrl,undefined);
  const report=await app.importSelection('p',async input=>{
    for await(const chunk of input.body) { input.onProgress?.(chunk.byteLength); }
    assert.equal(app.state('p').progress.receivedBytes,3);
    return 'imported';
  });
  assert.equal(tries,2);assert.equal(report.imported,1);
  assert.equal(app.state('p').progress.completed,1);
  assert.equal(JSON.stringify(app.state('p')).includes('fixture-token'),false);
});

test('photos use the official metadata-preserving download parameter',async()=>{
  const app=await picker([{id:'photo',type:'PHOTO',mediaFile:{filename:'image.jpg',baseUrl:'https://lh3.googleusercontent.com/p/photo',mimeType:'image/jpeg'}}],async url=>{
    assert.equal(url.pathname,'/p/photo=d');
    return new Response(new Uint8Array([1,2]),{headers:{'content-type':'image/jpeg'}});
  });
  const report=await app.importSelection('p',async input=>{assert.equal(input.kind,'photo');assert.equal(input.extension,'.jpg');return 'photosImported';});
  assert.equal(report.photosImported,1);
});

test('permanent access rejection is not retried',async()=>{
  let tries=0;
  const app=await picker([video('one')],async()=>{tries++;return new Response(null,{status:403});});
  const report=await app.importSelection('p',async()=>assert.fail('must not save'));
  assert.equal(tries,1);assert.equal(report.failed,1);
});

test('a repeated service failure stops at three attempts and continues to the next selected item',async()=>{
 let tries=0;
 const app=await picker([video('bad'),video('good')],async url=>{
  if(url.pathname.includes('bad')){tries++;return new Response(null,{status:503});}
  return new Response(new Uint8Array([1]),{headers:{'content-type':'video/mp4'}});
 });
 const report=await app.importSelection('p',async()=> 'imported');
 assert.equal(tries,3);assert.equal(report.failed,1);assert.equal(report.imported,1);
 assert.equal(app.state('p').progress.completed,2);
});

test('an interrupted network body can retry without treating local save failures as network errors',async()=>{
 let tries=0;
 const app=await picker([video('one')],async()=>{
  tries++;
  return tries===1?new Response(new ReadableStream({start(controller){controller.error(new Error('network reset'));}}),{headers:{'content-type':'video/mp4'}})
   :new Response(new Uint8Array([1,2]),{headers:{'content-type':'video/mp4'}});
 });
 const result=await app.importSelection('p',async({body})=>{for await(const chunk of body){} return 'imported';});
 assert.equal(tries,2);assert.equal(result.imported,1);
 let localTries=0;
 const local=await picker([video('one')],async()=>{localTries++;return new Response(new Uint8Array([1]),{headers:{'content-type':'video/mp4'}});});
 const failed=await local.importSelection('p',async()=>{throw new Error('disk full');});
 assert.equal(localTries,1);assert.equal(failed.failed,1);
});

test('media transport receives only validated download hops and its own cancellation signal', async () => {
  const requests = [];
  const app = await picker([video('one')], () => assert.fail('API transport used for video bytes'), {
    mediaRequest: async (url, {headers, signal}) => {
      requests.push({host: url.hostname, hasAuth: Boolean(headers.Authorization), signal});
      if (requests.length === 1) {
        return new Response(null, {status: 302, headers: {Location: 'https://video-downloads.googleusercontent.com/test'}});
      }
      return new Response(new Uint8Array([1]), {headers: {'Content-Type': 'video/mp4'}});
    },
  });
  const result = await app.importSelection('p', async ({body}) => {
    let bytes = 0;
    for await (const chunk of body) bytes += chunk.length;
    assert.equal(bytes, 1);
    return 'imported';
  });
  assert.equal(result.imported, 1);
  assert.deepEqual(requests.map(({host, hasAuth}) => [host, hasAuth]), [
    ['lh3.googleusercontent.com', true], ['video-downloads.googleusercontent.com', false],
  ]);
  assert.ok(requests[0].signal instanceof AbortSignal);
  assert.equal(requests[0].signal, requests[1].signal);
});
