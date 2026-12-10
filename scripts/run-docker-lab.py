"""Inspect and test the currently running CourtBook Docker app without resetting data."""
from pathlib import Path
from zipfile import ZipFile
from datetime import datetime
import xml.etree.ElementTree as ET
import subprocess
import json
import os
import sys
import hashlib

root=Path(__file__).resolve().parents[1]
docker=Path(r'C:\Users\Akbar\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe')
node=Path(r'C:\laragon\bin\nodejs\node-v22\node.exe')
env=os.environ.copy()
run=env.get('COURTBOOK_LAB_RUN') or datetime.now().strftime('%Y%m%d-%H%M%S')
out=Path(env.get('COURTBOOK_LAB_OUTPUT',root/'output/docker-lab-session'))
env.update({'COURTBOOK_LAB_RUN':run,'COURTBOOK_LAB_OUTPUT':str(out),
    'COURTBOOK_LAB_EMAIL':'modul3.docker.'+run+'@courtbook.test',
    'COURTBOOK_LAB_PYTHON':sys.executable,'COURTBOOK_LAB_BASE':'http://127.0.0.1:8000',
    'COURTBOOK_LAB_MODE':'docker'})
def invoke(args,**kwargs):
    return subprocess.check_output([str(docker),'compose',*args],cwd=root,env=env,**kwargs)
def control(action,case=''):
    code=(root/'scripts/docker-lab-control.php').read_bytes()
    command=['exec','-T','-e','COURTBOOK_LAB_ACTION='+action,'-e','COURTBOOK_LAB_RUN='+run,
             '-e','COURTBOOK_LAB_CASE='+case,'app','php']
    return json.loads(invoke(command,input=code).decode('utf8'))
if len(sys.argv)>1 and sys.argv[1]=='control':
    print(json.dumps(control(sys.argv[2],sys.argv[3] if len(sys.argv)>3 else '')))
    sys.exit(0)
out.mkdir(parents=True,exist_ok=True)
assert not (out/'execution.json').exists(),'Retain prior evidence; choose a new output directory for another Docker run.'
before=control('inspect')
source_match={p:hashlib.sha256((root/p).read_bytes()).hexdigest()==sha for p,sha in before['sourceHashes'].items()}
assert all(source_match.values()),'Container source differs from local reviewed source; review before execution.'
(out/'before.json').write_text(json.dumps(before,indent=2),encoding='utf8')
backup=control('backup')
runtime=out/'private'
runtime.mkdir(exist_ok=True)
(runtime/'.gitignore').write_text('*\n!.gitignore\n')
invoke(['cp','app:'+backup['path'],str(runtime/'database-before.sqlite')])
containers=[json.loads(line) for line in invoke(['ps','--format','json']).decode().splitlines() if line.strip()]
metadata={'php':before['php'],'laravel':before['laravel'],'containerOs':before['os'],
    'node':subprocess.check_output([str(node),'-v'],text=True).strip(),
    'database':before['database'],'base':env['COURTBOOK_LAB_BASE'],'run':run,
    'testAccount':env['COURTBOOK_LAB_EMAIL'],'sourceMatch':source_match,'containers':containers,
    'backup':backup,'method':'Docker app on localhost:8000; browser automation by Codex; manual student demonstration pending.'}
(out/'environment.json').write_text(json.dumps(metadata,indent=2),encoding='utf8')
ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
with ZipFile(root/'output/documents/Module_3_PreLab_CourtBook_Reviewed.xlsx') as z:
    sheet=ET.fromstring(z.read('xl/worksheets/sheet5.xml'))
def value(address):return ''.join(t.text or '' for t in sheet.findall(f".//s:c[@r='{address}']//s:t",ns))
cases=[]
for r in range(9,18):
    text=value(f'D{r}').split('reason = ',1)[1]
    text='' if text=='(string kosong)' else text
    cases.append({'id':value(f'A{r}'),'input':text,'valid':5<=len(text)<=200})
(out/'cases.json').write_text(json.dumps(cases,indent=2),encoding='utf8')
print('Before counts:',before['counts'],flush=True)
print('Backup created; source hashes match. Browser exploration starting.',flush=True)
result=subprocess.run([str(node),'scripts/lab-refund-browser.mjs'],cwd=root,env=env)
after=control('inspect')
(out/'after.json').write_text(json.dumps(after,indent=2),encoding='utf8')
print('After counts:',after['counts'],flush=True)
sys.exit(result.returncode)
