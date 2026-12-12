// Submit PDFs to Canvas online_upload assignments as myself. Needs window.COURSE and
// window.UPLOADS=[{assignment_id, name, b64}] defined before this code; use scripts/canvas_submit.py, which builds that
// prefix into a temp snippet (the data is too big for a command-line --pre) and runs it through pw_run.py.
// Steps per file: request an upload slot, POST the bytes to the returned upload_url, confirm, then create the submission.
// Upload URLs/params carry one-time tokens: only file ids, names, sizes and submission state leave the page.
if (location.origin !== 'https://canvas.uw.edu') throw 'LOGIN_EXPIRED:' + location.origin;
if (!window.COURSE || !window.UPLOADS) throw 'USAGE: define window.COURSE and window.UPLOADS first';
const csrf = decodeURIComponent((document.cookie.match(/(?:^|;\s*)_csrf_token=([^;]+)/) || [])[1] || '');
if (!csrf) throw 'NO_CSRF_TOKEN';
const H = {'X-CSRF-Token': csrf, Accept: 'application/json'};
const out = [];
for (const u of window.UPLOADS) {
  const rec = {assignment_id: u.assignment_id, name: u.name};
  try {
    const bin = atob(u.b64), bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    const base = `/api/v1/courses/${window.COURSE}/assignments/${u.assignment_id}/submissions`;
    // 1. upload slot
    const f1 = new FormData();
    f1.append('name', u.name); f1.append('size', bytes.length); f1.append('content_type', 'application/pdf');
    const r1 = await fetch(`${base}/self/files`, {method: 'POST', headers: H, body: f1});
    if (!r1.ok) throw 'slot HTTP ' + r1.status + ' ' + (await r1.text()).slice(0, 200);
    const slot = await r1.json();
    // 2. bytes to upload_url (params first, file last)
    const f2 = new FormData();
    for (const [k, v] of Object.entries(slot.upload_params || {})) f2.append(k, v);
    f2.append('file', new Blob([bytes], {type: 'application/pdf'}), u.name);
    const r2 = await fetch(slot.upload_url, {method: 'POST', body: f2, redirect: 'follow'});
    if (!r2.ok) throw 'upload HTTP ' + r2.status;
    let file = await r2.json().catch(() => ({}));
    // 3. some Canvas setups return a location to confirm instead of the file object
    if (!file.id && file.location) {
      const r3 = await fetch(file.location, {headers: H});
      file = await r3.json();
    }
    if (!file.id) throw 'no file id after upload';
    rec.file_id = file.id; rec.size = file.size;
    // 4. submission
    const f4 = new FormData();
    f4.append('submission[submission_type]', 'online_upload');
    f4.append('submission[file_ids][]', file.id);
    const r4 = await fetch(base, {method: 'POST', headers: H, body: f4});
    if (!r4.ok) throw 'submit HTTP ' + r4.status + ' ' + (await r4.text()).slice(0, 200);
    const s = await r4.json();
    rec.state = s.workflow_state; rec.submitted_at = s.submitted_at;
    rec.attachments = (s.attachments || []).map(a => ({id: a.id, name: a.display_name, size: a.size}));
  } catch (e) { rec.error = String(e); }
  out.push(rec);
}
out
