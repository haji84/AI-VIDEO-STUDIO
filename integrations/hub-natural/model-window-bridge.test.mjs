import test from 'node:test';
import {collectWindowAnswers} from './model-window-bridge.mjs';
// Synthetic callback fixtures only; the base64 string is a structural stub, not an actual image.
test("fixedWindowAndSchema", async function fixedWindowAndSchema() {
  const w={sourceSha256:'a'.repeat(64),start:4,end:8,reviewNight:'synthetic'};
  let calls=0;
  const r=await collectWindowAnswers([w],(row,times)=>{
    if(JSON.stringify(times)!=='[5,6,7]'||Object.keys(row).length!==3)throw Error('bad samples');
    return '/9j/AA==';
  },(messages,schema)=>{
    calls++;
    if(messages[0].images[0]!=='/9j/AA=='||schema.additionalProperties!==false)throw Error('bad callback');
    return '{"event":"capture","species":"habu"}';
  });
  if(calls!==1||r[0].answer?.event!=='capture'||r[0].answer?.species!=='habu'||'reviewNight' in r[0])throw Error('binding failed');
});

test("invalidResponsesStayMissing", async function invalidResponsesStayMissing(){
  const w={sourceSha256:'b'.repeat(64),start:0,end:1};
  const values=['{"species":"habu","event":"capture","reviewed":true}','{"species":"habu","species":"not_habu"}','{"species":"unknown","event":"invented"}','```json {} ```',null];
  const windows=values.map((_,i)=>({...w,start:i,end:i+1}));
  let i=0;
  const result=await collectWindowAnswers(windows,()=>'/9j/AA==',()=>values[i++]);
  if(result.length!==values.length||result.some(r=>r.answer!==null))throw Error('invalid output accepted');
});

test("failedFramesAndModelStayMissing", async function failedFramesAndModelStayMissing(){
  let called=0;
  const w={sourceSha256:'c'.repeat(64),start:0,end:1};
  const r=await collectWindowAnswers([w,{...w,start:1,end:2},{...w,start:2,end:3}],row=>{
    if(row.start===0)throw Error('private path');
    return row.start===1?'bad-image':'/9j/AA==';
  },()=>{called++;throw Error('private model failure');});
  if(called!==1||r.length!==3||r.some(x=>x.answer!==null)||JSON.stringify(r).includes('private'))throw Error('failure lost or leaked');
});

test("rejectsInvalidPlanBeforeCallbacks", async function rejectsInvalidPlanBeforeCallbacks(){
  const w={sourceSha256:'d'.repeat(64),start:0,end:1};
  let calls=0;
  for(const windows of [[w,w],[w,{...w,start:2,end:1}],[w,{...w,sourceSha256:'invalid'}]]) {
    let rejected=false;
    try {await collectWindowAnswers(windows,()=>{calls++;},()=>{calls++;});}catch{rejected=true;}
    if(!rejected)throw Error('invalid plan not rejected');
  }
  if(calls!==0)throw Error('called before validation');
});

test("preservesExplicitUnknownAndNoEvent", async function preservesExplicitUnknownAndNoEvent(){
  const w={sourceSha256:'e'.repeat(64),start:0,end:1};
  let n=0;
  const r=await collectWindowAnswers([w,{...w,start:1,end:2}],()=>'/9j/AA==',()=>n++===0?'{"species":"unknown","event":"unknown"}':'{"species":"not_habu","event":"no_event"}');
  if(r[0].answer?.species!=='unknown'||r[1].answer?.event!=='no_event')throw Error('abstention lost');
});
