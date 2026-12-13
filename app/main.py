import json, shutil, tempfile, uuid, zipfile
from pathlib import Path, PurePosixPath
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from .analyzer import inspect_project
from .test_generator import generate_tests, write_generated_tests
from .runner import run_tests
from .reporting import build_report

BASE = Path("workspaces")
BASE.mkdir(exist_ok=True)
MAX_UPLOAD = 20 * 1024 * 1024
app = FastAPI(title="Self-Learning AI Software Testing Platform")
SESSIONS = {}

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return HTML

@app.post("/api/projects")
async def upload_project(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(400, "Upload a .zip project archive.")
    raw = await file.read()
    if len(raw) > MAX_UPLOAD:
        raise HTTPException(413, "ZIP exceeds the 20 MB upload limit.")
    pid = uuid.uuid4().hex[:12]
    dest = BASE / pid
    dest.mkdir()
    try:
        with zipfile.ZipFile(__import__("io").BytesIO(raw)) as zf:
            total = 0
            for info in zf.infolist():
                member = PurePosixPath(info.filename)
                if member.is_absolute() or ".." in member.parts:
                    raise HTTPException(400, "Unsafe ZIP path detected.")
                total += info.file_size
                if total > 100 * 1024 * 1024:
                    raise HTTPException(413, "Expanded project exceeds 100 MB.")
            zf.extractall(dest)
        # Flatten a single wrapper folder for common GitHub ZIP archives.
        children = list(dest.iterdir())
        if len(children) == 1 and children[0].is_dir():
            nested = children[0]
            for child in list(nested.iterdir()):
                shutil.move(str(child), dest / child.name)
            nested.rmdir()
        analysis = inspect_project(dest)
        tests = generate_tests(dest)
        SESSIONS[pid] = {"path": dest, "analysis": analysis, "tests": tests, "test_result": None}
        return {"project_id": pid, "analysis": analysis, "generated_tests": tests}
    except zipfile.BadZipFile:
        shutil.rmtree(dest, ignore_errors=True)
        raise HTTPException(400, "The uploaded file is not a valid ZIP archive.")
    except Exception:
        shutil.rmtree(dest, ignore_errors=True)
        raise

@app.post("/api/projects/{pid}/run")
def execute(pid: str):
    session = SESSIONS.get(pid)
    if not session:
        raise HTTPException(404, "Project session not found. Upload it again.")
    write_generated_tests(session["path"], session["tests"])
    result = run_tests(session["path"])
    session["test_result"] = result
    return {"test_execution": result}

@app.get("/api/projects/{pid}/report")
def report(pid: str):
    session = SESSIONS.get(pid)
    if not session:
        raise HTTPException(404, "Project session not found.")
    return JSONResponse(build_report(session["analysis"], session["tests"], session["test_result"]))

HTML = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CodeSentinel AI</title><style>
:root{--bg:#101827;--panel:#182438;--panel2:#202f46;--text:#eaf0f8;--muted:#9eacc0;--accent:#38c6b3;--line:#304159}
*{box-sizing:border-box}body{margin:0;background:linear-gradient(135deg,#101827,#14283a);color:var(--text);font:15px Inter,Segoe UI,Arial}
header{padding:24px 5%;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center}
.brand{font-size:22px;font-weight:750}.brand span{color:var(--accent)}main{max-width:1200px;margin:32px auto;padding:0 22px}
.hero{padding:26px;border:1px solid var(--line);border-radius:18px;background:var(--panel);display:flex;justify-content:space-between;gap:20px;align-items:center}
h1{margin:0 0 8px;font-size:27px}.muted{color:var(--muted)}button,.upload{background:var(--accent);color:#06221f;border:0;padding:12px 18px;border-radius:10px;font-weight:700;cursor:pointer}
input[type=file]{max-width:240px;color:var(--muted)}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:20px 0}
.card,.panel{background:var(--panel);border:1px solid var(--line);border-radius:15px;padding:18px}.metric{font-size:28px;font-weight:750;margin-top:7px}
.layout{display:grid;grid-template-columns:1.3fr .7fr;gap:16px}.panel h2{font-size:18px;margin:0 0 16px}
.finding{padding:13px 0;border-top:1px solid var(--line)}.pill{font-size:11px;text-transform:uppercase;padding:4px 8px;border-radius:20px;background:#3b2930;color:#ff9ca9}
.medium{background:#423a26;color:#ffd77d}.low{background:#263c4b;color:#a8dafa}.critical,.high{background:#492a32;color:#ff9ca9}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#0d1522;padding:13px;border-radius:9px;color:#c9d8e9}
.actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}.secondary{background:var(--panel2);color:var(--text);border:1px solid var(--line)}
@media(max-width:800px){.hero{display:block}.cards{grid-template-columns:repeat(2,1fr)}.layout{grid-template-columns:1fr}}
</style></head><body>
<header><div class="brand">◈ Code<span>Sentinel</span> AI</div><div class="muted">Intelligent Software Quality Assurance</div></header>
<main><section class="hero"><div><h1>Find bugs before they find users.</h1><div class="muted">Static analysis · AI-assisted review · Automated test generation · Quality reports</div></div>
<div><input id="file" type="file" accept=".zip"><button onclick="upload()">Analyze project</button></div></section>
<div id="status" class="muted" style="margin:16px 2px">Upload a ZIP project to begin analysis.</div>
<div id="results" style="display:none"><section class="cards" id="metrics"></section><section class="layout">
<div class="panel"><h2>Detected defects & recommendations</h2><div id="findings"></div></div>
<div><div class="panel"><h2>Automated testing</h2><p class="muted">Generated smoke tests are added only to the temporary workspace. Original source is not auto-fixed.</p>
<div id="tests"></div><div class="actions"><button onclick="runTests()">Run tests</button><button class="secondary" onclick="downloadReport()">Download report</button></div><div id="testresult"></div></div>
<div class="panel" style="margin-top:16px"><h2>Dependencies detected</h2><div id="deps" class="muted"></div></div></div></section></div></main>
<script>
let projectId=null, latest=null;
async function upload(){let f=document.getElementById('file').files[0];if(!f){alert('Choose a ZIP file first.');return}
let fd=new FormData();fd.append('file',f);statusText('Uploading and analyzing...');
try{let r=await fetch('/api/projects',{method:'POST',body:fd}),d=await r.json();if(!r.ok)throw Error(d.detail||'Upload failed');projectId=d.project_id;latest=d;
document.getElementById('results').style.display='block';render(d);statusText('Analysis complete. Review findings and run tests when ready.')}
catch(e){statusText('Error: '+e.message)}}
function statusText(s){document.getElementById('status').textContent=s}
function render(d){let m=d.analysis.metrics,c=m.finding_counts;
document.getElementById('metrics').innerHTML=[['Quality score',m.quality_score+'/100'],['Python files',m.python_files],['Source lines',m.total_lines],['Total findings',d.analysis.findings.length]].map(x=>`<div class="card"><div class="muted">${x[0]}</div><div class="metric">${x[1]}</div></div>`).join('');
document.getElementById('findings').innerHTML=d.analysis.findings.length?d.analysis.findings.map(f=>`<div class="finding"><span class="pill ${f.severity}">${f.severity}</span><b style="margin-left:8px">${esc(f.title)}</b><div class="muted">${esc(f.file)}:${f.line}</div><p>${esc(f.likely_cause)}</p><div><b>Suggested fix:</b> ${esc(f.suggested_fix)}</div></div>`).join(''):'<p class="muted">No heuristic findings detected.</p>';
document.getElementById('tests').innerHTML=`<b>${d.generated_tests.length}</b> generated test(s)`+(d.generated_tests.length?'<ul>'+d.generated_tests.map(t=>`<li>${esc(t.name)}</li>`).join('')+'</ul>':'');
document.getElementById('deps').textContent=d.analysis.dependencies.join(', ')||'No dependency imports detected.'}
async function runTests(){if(!projectId)return;statusText('Running tests in temporary workspace...');let r=await fetch(`/api/projects/${projectId}/run`,{method:'POST'}),d=await r.json();if(!r.ok){statusText(d.detail||'Test run failed');return}
let t=d.test_execution;document.getElementById('testresult').innerHTML=`<p><b>${t.passed?'Tests passed':'Tests failed'}</b> · ${t.duration_seconds}s</p><pre>${esc(t.stdout+'\\n'+t.stderr)}</pre>`;statusText('Test execution finished.')}
async function downloadReport(){let r=await fetch(`/api/projects/${projectId}/report`),d=await r.json(),blob=new Blob([JSON.stringify(d,null,2)],{type:'application/json'}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='quality-report.json';a.click();URL.revokeObjectURL(a.href)}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
</script></body></html>"""
