import { chromium, expect } from '@playwright/test';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { exploreDocker } from './docker-exploration.mjs';

const root = process.cwd();
const out = process.env.COURTBOOK_LAB_OUTPUT || path.join(root, 'output/lab-session');
const dockerMode = process.env.COURTBOOK_LAB_MODE === 'docker';
const cases = JSON.parse(await readFile(path.join(out, 'cases.json'), 'utf8'));
await mkdir(path.join(out, 'evidence'), { recursive: true });
const browser = await chromium.launch({
  executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless: true,
});
const report = {
  method: 'Browser automation assisted by Codex (not a manual run by the student).',
  base: process.env.COURTBOOK_LAB_BASE || 'http://127.0.0.1:8013', browser: await browser.version(),
  platform: process.platform, startedAt: new Date().toISOString(), cases: [],
};
const context = await browser.newContext({viewport: {width:1440, height:1080}, locale:'id-ID', timezoneId:'Asia/Jakarta'});
const page = await context.newPage();
const errors = [];
page.on('pageerror', e => errors.push(String(e)));
// Block external network so no provider or unrelated service can be contacted.
await context.route('**/*', route => {
  const url = new URL(route.request().url());
  return url.hostname === '127.0.0.1' ? route.continue() : route.abort();
});
try {
  if (dockerMode) {
    report.exploration = await exploreDocker({page, report, out, control:dockerControl});
    await writeFile(path.join(out,'execution.json'),JSON.stringify(report,null,2));
  }
  if (!dockerMode) {
  await page.goto(report.base+'/login');
  await page.getByLabel('Email', {exact:true}).fill(process.env.COURTBOOK_LAB_EMAIL || 'pelanggan@courtbook.test');
  await page.getByLabel('Kata sandi', {exact:true}).fill('CourtBook123!');
  await page.getByRole('button',{name:'Masuk',exact:false}).click();
  await page.waitForURL('**/bookings');
  }
  for (const test of cases) {
    const result = {id:test.id, length:test.input.length, startedAt:new Date().toISOString(), errors:[]};
    const evidence = path.join(out, 'evidence', test.id);
    await mkdir(evidence,{recursive:true});
    try {
      const fixture = dockerMode ? dockerControl('fixture',test.id) : JSON.parse(execFileSync(process.env.COURTBOOK_LAB_PHP,
        ['scripts/lab-refund-fixture.php', test.id], {cwd:root,env:process.env,encoding:'utf8'}));
      result.fixture = fixture;
      await page.goto(`${report.base}/bookings/${fixture.id}`);
      await page.getByText('Ingin membatalkan dan mengajukan refund?',{exact:true}).click();
      const field = page.getByLabel('Alasan refund',{exact:true});
      if (test.input.length===201) {
        result.htmlMaxLengthBefore = await field.getAttribute('maxlength');
        await field.evaluate(el => el.maxLength=201);
      }
      await field.fill(test.input);
      await expect(field).toHaveValue(test.input);
      result.input = await field.inputValue();
      result.before = await snapshot(fixture.id);
      expect(result.before.booking.status).toBe('confirmed');
      expect(result.before.booking.payment_status).toBe('paid');
      expect(result.before.reservations).toHaveLength(2);
      expect(result.before.refunds).toHaveLength(0);
      await page.screenshot({path:path.join(evidence,'01-input.png'),fullPage:true});
      const sent = page.waitForRequest(r => r.method()==='POST' && r.url().endsWith(`/bookings/${fixture.id}/refund`));
      const response = page.waitForResponse(r => r.request().method()==='POST' && r.url().endsWith(`/bookings/${fixture.id}/refund`));
      await page.getByRole('button',{name:'Ajukan refund & batalkan booking',exact:true}).click();
      await expect(page.getByRole('dialog')).toBeVisible();
      await page.getByRole('dialog').getByRole('button',{name:'Ajukan refund & batalkan',exact:true}).click();
      const request = await sent;
      const form = new URLSearchParams(request.postData());
      result.submittedLength = (form.get('reason') || '').length;
      result.csrfPresent = Boolean(form.get('_token'));
      expect(result.submittedLength).toBe(test.input.length);
      expect(result.csrfPresent).toBeTruthy();
      result.httpStatus = (await response).status();
      await page.waitForLoadState('networkidle');
      result.url = page.url();
      result.after = await snapshot(fixture.id);
      result.pageText = await page.locator('body').innerText();
      if (test.valid) {
        await expect(page).toHaveURL(report.base+'/refunds');
        await expect(page.getByText('Refund diajukan dan booking dibatalkan.',{exact:false})).toBeVisible();
        expect(result.after.booking.status).toBe('cancelled');
        expect(result.after.reservations).toHaveLength(0);
        expect(result.after.refunds).toHaveLength(1);
        expect(result.after.refunds[0].amount).toBe(200000);
        expect(result.after.refunds[0].status).toBe('requested');
        expect(result.after.refunds[0].reason).toBe(test.input);
      } else {
        await expect(page).toHaveURL(`${report.base}/bookings/${fixture.id}`);
        await expect(field).toHaveAttribute('aria-invalid','true');
        result.validation = await page.locator('#reason-help').innerText();
        expect(result.validation.trim().length).toBeGreaterThan(0);
        expect(result.after.booking.status).toBe('confirmed');
        expect(result.after.booking.payment_status).toBe('paid');
        expect(result.after.reservations).toHaveLength(2);
        expect(result.after.refunds).toHaveLength(0);
      }
      result.status='Lulus';
    } catch (error) {
      result.status = result.fixture ? 'Gagal' : 'Terblokir';
      result.errors.push(String(error));
      if (result.fixture) result.after = await snapshot(result.fixture.id);
    }
    result.finishedAt=new Date().toISOString();
    await page.screenshot({path:path.join(evidence,'02-result.png'),fullPage:true});
    await writeFile(path.join(evidence,'result.json'), JSON.stringify(result,null,2));
    report.cases.push(result);
    await writeFile(path.join(out,'execution.json'),JSON.stringify(report,null,2));
    console.log(test.id,result.status,result.errors.join(' '));
  }
} catch (error) {
  report.setupError=String(error);
  console.error(error);
} finally {
  report.pageErrors=errors;
  report.finishedAt=new Date().toISOString();
  await writeFile(path.join(out,'execution.json'),JSON.stringify(report,null,2));
  await browser.close();
}
async function snapshot(id) {
  if(dockerMode)return dockerControl('snapshot',String(id));
  const output = execFileSync(process.env.COURTBOOK_LAB_PYTHON,
    ['scripts/lab-snapshot.py',String(id)],{cwd:root,env:process.env,encoding:'utf8'});
  return JSON.parse(output);
}
function dockerControl(action, id='') {
  return JSON.parse(execFileSync(process.env.COURTBOOK_LAB_PYTHON,
    ['scripts/run-docker-lab.py','control',action,id],{cwd:root,env:process.env,encoding:'utf8'}));
}
if(report.setupError || report.cases.length!==cases.length || report.cases.some(c=>c.status!=='Lulus')) process.exitCode=1;
