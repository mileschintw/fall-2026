// Full dump of one Canvas course incl. my own submissions (for the Graduate Seminar EE P 500, which is outside courses.yaml):
//   python scripts/pw_run.py scripts/browser/canvas_course_dump.js <out.json> --pre "window.COURSE=1829038" --url https://canvas.uw.edu/courses/1829038
// Attachment download URLs carry a verifier token: only ids/metadata leave the page (fetch bytes with canvas_file.js-style snippet).
if (location.origin !== 'https://canvas.uw.edu') throw 'LOGIN_EXPIRED:' + location.origin;
if (!window.COURSE) throw 'USAGE: --pre "window.COURSE=<id>"';
async function all(url){let out=[];while(url){const r=await fetch(url,{headers:{Accept:'application/json'}});
  if(!r.ok)return {err:r.status,url};const j=await r.json();out=out.concat(j);
  const m=(r.headers.get('Link')||'').match(/<([^>]+)>;\s*rel="next"/);url=m?m[1]:null;}return out;}
const txt=h=>{const d=document.createElement('div');d.style.cssText='position:absolute;left:-99999px;width:800px';d.innerHTML=h||'';document.body.append(d);
  const links=[...d.querySelectorAll('a[href]')].map(a=>({text:a.innerText.trim(),href:a.getAttribute('href').replace(/([?&])verifier=[^&#]*&?/,'$1')}));
  const t=d.innerText.replace(/\n{3,}/g,'\n\n').trim();d.remove();return {t,links};};
const att=a=>({id:a.id,name:a.display_name,size:a.size,type:a['content-type'],created_at:a.created_at});
const b='/api/v1/courses/'+window.COURSE;
const course=await (await fetch(b+'?include[]=syllabus_body&include[]=term')).json();
const asg=await all(b+'/assignments?per_page=100&include[]=submission&include[]=submission_comments');
const subs=await all(b+'/students/submissions?student_ids[]=self&include[]=submission_comments&include[]=submission_history&include[]=rubric_assessment&per_page=100');
const mods=await all(b+'/modules?include[]=items&per_page=100');
const pages=await all(b+'/pages?per_page=100');
const ann=await all(`/api/v1/announcements?context_codes[]=course_${window.COURSE}&start_date=2025-01-01&end_date=2027-06-01&per_page=100`);
const topics=await all(b+'/discussion_topics?per_page=100');
const files=await all(b+'/files?per_page=100');
const pageBodies=[];
if(!pages.err) for(const p of pages){const j=await (await fetch(b+'/pages/'+p.url)).json();const x=txt(j.body);pageBodies.push({url:p.url,title:p.title,text:x.t,links:x.links});}
const subById={};if(!subs.err)for(const s of subs)subById[s.assignment_id]=s;
const S=s=>s&&({state:s.workflow_state,submitted_at:s.submitted_at,type:s.submission_type,score:s.score,grade:s.grade,late:s.late,missing:s.missing,
  body:s.body?txt(s.body).t:null,url:s.url,attachments:(s.attachments||[]).map(att),
  history:(s.submission_history||[]).map(h=>({attempt:h.attempt,submitted_at:h.submitted_at,body:h.body?txt(h.body).t:null,url:h.url,attachments:(h.attachments||[]).map(att)})),
  comments:(s.submission_comments||[]).map(c=>({author:c.author_name,at:c.created_at,text:c.comment,attachments:(c.attachments||[]).map(att)})),
  rubric:s.rubric_assessment||null});
({course:{id:course.id,name:course.name,term:(course.term||{}).name,syllabus:txt(course.syllabus_body).t,syllabus_links:txt(course.syllabus_body).links},
 asg:asg.err?asg:asg.map(a=>{const d=txt(a.description);return {id:a.id,name:a.name,due_at:a.due_at,unlock_at:a.unlock_at,lock_at:a.lock_at,points:a.points_possible,
   types:a.submission_types,grading:a.grading_type,published:a.published,html_url:a.html_url,text:d.t,links:d.links,
   rubric:(a.rubric||[]).map(r=>({desc:r.description,long:r.long_description,points:r.points})),sub:S(subById[a.id]||a.submission)};}),
 mods:mods.err?mods:mods.map(m=>({name:m.name,items:(m.items||[]).map(i=>({type:i.type,title:i.title,id:i.content_id,url:i.external_url||i.page_url}))})),
 pages:pageBodies,
 ann:ann.err?ann:ann.map(a=>({title:a.title,posted_at:a.posted_at,author:(a.author||{}).display_name,text:txt(a.message).t})),
 topics:topics.err?topics:topics.map(t=>({id:t.id,title:t.title,posted_at:t.posted_at,text:txt(t.message).t,assignment_id:t.assignment_id})),
 files:files.err?files:files.map(f=>({id:f.id,name:f.display_name,size:f.size,updated_at:f.updated_at}))})
