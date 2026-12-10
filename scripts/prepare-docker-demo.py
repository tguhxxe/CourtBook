"""Create two fresh Docker bookings for the student's live manual demonstration."""
from pathlib import Path
import subprocess
import json
import os
import sys

root=Path(__file__).resolve().parents[1]
folder=root/'output/docker-lab-session'
path=folder/'environment.json'
environment=json.loads(path.read_text(encoding='utf8'))
env=os.environ.copy()
env.update({'COURTBOOK_LAB_RUN':environment['run'],'COURTBOOK_LAB_OUTPUT':str(folder)})
fixtures=[]
for case in ['DEMO-BVA-01','DEMO-EP-04']:
    output=subprocess.check_output([sys.executable,'scripts/run-docker-lab.py','control','fixture',case],cwd=root,env=env,text=True)
    fixture=json.loads(output)
    fixture.update({'demo':case,'url':environment['base']+'/bookings/'+str(fixture['id']),
                    'status':'Disiapkan; belum diuji manual.'})
    fixtures.append(fixture)
    print(case,fixture['code'],fixture['url'])
environment['demoFixtures']=fixtures
path.write_text(json.dumps(environment,indent=2),encoding='utf8')
print('Login with the dedicated test account recorded in environment.json; fixtures are local simulations.')
