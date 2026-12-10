"""Start a dedicated local app, run real-browser cases, then stop the app."""
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import base64
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

root=Path(__file__).resolve().parents[1]
out=root/'output/lab-session'
out.mkdir(parents=True,exist_ok=True)
runtime=out/'runtime'
php=runtime/'php84/php.exe'
node=Path(r'C:\laragon\bin\nodejs\node-v22\node.exe')
env=os.environ.copy()
env.update({
    'APP_ENV':'local','APP_DEBUG':'false','APP_URL':'http://127.0.0.1:8013',
    'APP_KEY':'base64:'+base64.b64encode(os.urandom(32)).decode(),
    'APP_LOCALE':'id','APP_FALLBACK_LOCALE':'id','DB_CONNECTION':'sqlite',
    'DB_DATABASE':str(out/'lab-session.sqlite'),'SESSION_DRIVER':'file',
    'CACHE_STORE':'file','MAIL_MAILER':'log','QUEUE_CONNECTION':'sync',
    'MIDTRANS_SERVER_KEY':'','MIDTRANS_CLIENT_KEY':'','MIDTRANS_MERCHANT_ID':'','MIDTRANS_PUBLIC_URL':'',
    'COURTBOOK_LAB_PHP':str(php),'COURTBOOK_LAB_PYTHON':sys.executable,
    'PATH':str(php.parent)+';'+str(node.parent)+';'+env.get('PATH',''),
})
ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
with ZipFile(root/'output/documents/Module_3_PreLab_CourtBook_Reviewed.xlsx') as z:
    sheet=ET.fromstring(z.read('xl/worksheets/sheet5.xml'))
def cell(address):
    return ''.join(t.text or '' for t in sheet.findall(f".//s:c[@r='{address}']//s:t",ns))
cases=[]
for row in range(9,18):
    raw=cell(f'D{row}').split('reason = ',1)[1]
    raw='' if raw=='(string kosong)' else raw
    cases.append({'id':cell(f'A{row}'),'input':raw,'valid':5<=len(raw)<=200})
(out/'cases.json').write_text(json.dumps(cases,indent=2),encoding='utf8')
attempt=1
while Path(env['DB_DATABASE']).exists():
    attempt+=1
    env['DB_DATABASE']=str(out/f'lab-session-{attempt}.sqlite')
if (out/'execution.json').exists():
    shutil.copy2(out/'execution.json',out/f'previous-attempt-{attempt-1}.json')
Path(env['DB_DATABASE']).touch()
for args in [['artisan','migrate','--seed','--force'], ['artisan','about','--only=environment']]:
    result=subprocess.run([str(php),*args],cwd=root,env=env,capture_output=True,text=True)
    with (out/'setup.log').open('a',encoding='utf8') as log:
        log.write(result.stdout+result.stderr)
    if result.returncode:
        print(result.stdout,result.stderr)
        sys.exit(result.returncode)
metadata={
    'php':subprocess.check_output([str(php),'-v'],env=env,text=True).splitlines()[0],
    'node':subprocess.check_output([str(node),'-v'],text=True).strip(),
    'laravel':subprocess.check_output([str(php),'artisan','--version'],cwd=root,env=env,text=True).strip(),
    'database':str(Path(env['DB_DATABASE']).relative_to(root)),'base':'http://127.0.0.1:8013',
    'method':'Automated Edge browser run by Codex; manual student demonstration still required.',
}
(out/'environment.json').write_text(json.dumps(metadata,indent=2),encoding='utf8')
with (out/'server.log').open('w',encoding='utf8') as log:
    server=subprocess.Popen([str(php),'-S','127.0.0.1:8013','-t',str(root/'public'),
                             str(root/'vendor/laravel/framework/src/Illuminate/Foundation/resources/server.php')],
                            cwd=root/'public',env=env,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        for attempt in range(30):
            try:
                urllib.request.urlopen('http://127.0.0.1:8013/up',timeout=2).read()
                break
            except Exception:
                if server.poll() is not None:
                    raise RuntimeError('Local server stopped; inspect server.log')
                time.sleep(0.5)
        else:
            raise RuntimeError('Local server did not become ready')
        result=subprocess.run([str(node),'scripts/lab-refund-browser.mjs'],cwd=root,env=env)
        sys.exit(result.returncode)
    finally:
        server.terminate()
        server.wait(timeout=10)
