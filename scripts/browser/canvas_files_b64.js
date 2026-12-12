// Several Canvas files (e.g. my own submission attachments) as base64, by file id. On any https://canvas.uw.edu page:
//   python scripts/pw_run.py scripts/browser/canvas_files_b64.js <out.json> --pre "window.FILE_IDS=[1,2]" --url https://canvas.uw.edu/
// Returns [{file_id, name, size, b64}]. Download URLs (verifier tokens) stay in the page.
if (location.origin !== 'https://canvas.uw.edu') throw 'LOGIN_EXPIRED:' + location.origin;
const out=[];
for (const id of window.FILE_IDS){
  const r=await fetch('/api/v1/files/'+id); const m=r.ok?await r.json():{};
  if(!m.url){out.push({file_id:id,error:r.status});continue;}
  const b=new Uint8Array(await (await fetch(m.url)).arrayBuffer()); let s='';
  for(let i=0;i<b.length;i+=8192) s+=String.fromCharCode(...b.subarray(i,i+8192));
  out.push({file_id:id,name:m.display_name,size:m.size,b64:btoa(s)});
}
out
