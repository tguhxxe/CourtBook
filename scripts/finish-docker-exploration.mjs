import {chromium} from '@playwright/test';
import {readFile,writeFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import path from 'node:path';
import {exploreDocker} from './docker-exploration.mjs';

const root=process.cwd();
const out=path.join(root,'output/docker-lab-session');
const env=JSON.parse(await readFile(path.join(out,'environment.json'),'utf8'));
const processEnv={...process.env,COURTBOOK_LAB_RUN:env.run,COURTBOOK_LAB_OUTPUT:out};
process.env.COURTBOOK_LAB_RUN=env.run;
process.env.COURTBOOK_LAB_EMAIL=env.testAccount;
const control=(action,id='')=>JSON.parse(execFileSync(process.env.COURTBOOK_LAB_PYTHON,
  ['scripts/run-docker-lab.py','control',action,String(id)],{cwd:root,env:processEnv,encoding:'utf8'}));
const browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
try{
  const context=await browser.newContext({viewport:{width:1440,height:1080},locale:'id-ID',timezoneId:'Asia/Jakarta'});
  await context.route('**/*',route=>new URL(route.request().url()).hostname==='127.0.0.1'?route.continue():route.abort());
  const page=await context.newPage();
  await page.goto(env.base+'/login');
  await page.getByLabel('Email',{exact:true}).fill(env.testAccount);
  await page.getByLabel('Kata sandi',{exact:true}).fill('CourtBook123!');
  await page.getByRole('button',{name:'Masuk',exact:false}).click();
  await page.waitForURL('**/bookings');
  const report=JSON.parse(await readFile(path.join(out,'execution.json'),'utf8'));
  report.exploration=await exploreDocker({page,report,out,control,resume:true});
  report.explorationFinishedAt=new Date().toISOString();
  await writeFile(path.join(out,'execution.json'),JSON.stringify(report,null,2));
  await writeFile(path.join(out,'after.json'),JSON.stringify(control('inspect'),null,2));
}finally{await browser.close();}
