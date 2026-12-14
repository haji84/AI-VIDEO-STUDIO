/** Selected photos stay local and separate from the video-only timeline. */
import {mkdir,open,unlink,copyFile,lstat,statfs} from 'node:fs/promises';
import {constants} from 'node:fs';
import {join} from 'node:path';
import {randomUUID,createHash} from 'node:crypto';
import {atomicJson,hashFile,readLocalJson} from '../../packages/project/local-store.mjs';
const extensions=new Set(['.jpg','.png','.webp','.heic','.heif','.gif','.avif']);
export async function savePickedPhoto(workspace,{itemId,extension,body,length,onProgress}){
 if(!extensions.has(extension))throw new Error('PHOTO_FORMAT_UNSUPPORTED');
 const folder=join(workspace,'photos');await mkdir(folder,{recursive:true,mode:0o700});
 if(!(await lstat(folder)).isDirectory()||(await lstat(folder)).isSymbolicLink())throw new Error('PHOTO_FOLDER_INVALID');
 let receipt;
 if(itemId){
  const indexFolder=join(workspace,'.google-photo-ids');
  await mkdir(indexFolder,{recursive:true,mode:0o700});
  if(!(await lstat(indexFolder)).isDirectory())throw new Error('PHOTO_INDEX_INVALID');
  receipt=join(indexFolder,createHash('sha256').update(itemId).digest('hex')+'.json');
  try{
   const name=JSON.parse(await readLocalJson(receipt));
   if(typeof name!=='string'||!/^[a-f0-9]{64}\.(jpg|png|webp|heic|heif|gif|avif)$/.test(name))throw new Error('PHOTO_INDEX_INVALID');
   const existing=join(folder,name);
   if(!(await lstat(existing)).isFile()||await hashFile(existing)!==name.slice(0,64))throw new Error('PHOTO_EXISTING_BYTES_CHANGED');
   return 'duplicates';
  }catch(error){if(error.code!=='ENOENT')throw error;}
 }
 const disk=await statfs(folder),available=Number(disk.bavail)*Number(disk.bsize)-600*1024**2;
 const declared=length==null?null:Number(length),limit=Math.min(512*1024**2,available);
 if(limit<=0||(declared!==null&&(!Number.isSafeInteger(declared)||declared<=0||declared>limit)))throw new Error('PHOTO_SIZE_OR_SPACE_INVALID');
 const temp=join(folder,randomUUID()+'.tmp'),hash=createHash('sha256');let bytes=0;
 const handle=await open(temp,'wx',0o600);
 try{
  try{for await(const chunk of body){bytes+=chunk.byteLength;if(bytes>limit||(declared!==null&&bytes>declared))throw new Error('PHOTO_SIZE_INVALID');
    hash.update(chunk);let offset=0;while(offset<chunk.length){const {bytesWritten}=await handle.write(chunk,offset,chunk.length-offset,null);if(!bytesWritten)throw new Error('PHOTO_WRITE_FAILED');offset+=bytesWritten;}onProgress?.(chunk.byteLength);}
   await handle.sync();
  }finally{await handle.close();}
  if(!bytes||(declared!==null&&declared!==bytes))throw new Error('PHOTO_TRANSFER_INTERRUPTED');
  const sha=hash.digest('hex'),file=join(folder,sha+extension);
  // A missing file behind a receipt is re-downloaded if a previous copy was interrupted.
  if(receipt)await atomicJson(receipt,sha+extension);
  try{await copyFile(temp,file,constants.COPYFILE_EXCL);return 'photosImported';}
  catch(error){if(error.code!=='EEXIST')throw error;
   const stat=await lstat(file);if(!stat.isFile()||stat.isSymbolicLink()||stat.size!==bytes||await hashFile(file)!==sha)throw new Error('PHOTO_EXISTING_BYTES_CHANGED');return 'duplicates';}
 }finally{await unlink(temp);}
}
