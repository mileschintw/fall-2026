// List every Canvas course of mine (all terms): python scripts/pw_run.py scripts/browser/canvas_courses.js <out.json> --url https://canvas.uw.edu/
if (location.origin !== 'https://canvas.uw.edu') throw 'LOGIN_EXPIRED:' + location.origin;
async function all(url){let out=[];while(url){const r=await fetch(url,{headers:{Accept:'application/json'}});
  if(!r.ok)throw 'HTTP '+r.status+' '+url;out=out.concat(await r.json());
  const m=(r.headers.get('Link')||'').match(/<([^>]+)>;\s*rel="next"/);url=m?m[1]:null;}return out;}
const cs=await all('/api/v1/courses?per_page=100&include[]=term&state[]=available&state[]=completed&state[]=unpublished');
cs.map(c=>({id:c.id,name:c.name,code:c.course_code,term:(c.term||{}).name,start:c.start_at,end:c.end_at,state:c.workflow_state}))
