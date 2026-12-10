import { expect } from '@playwright/test';
import { mkdir, writeFile, readFile } from 'node:fs/promises';
import path from 'node:path';

// Supplemental observations; they do not replace the nine designed BVA/EP cases.
export async function exploreDocker({page,report,out,control,resume=false}) {
  const folder=path.join(out,'exploration');
  await mkdir(folder,{recursive:true});
  const observations=resume?JSON.parse(await readFile(path.join(folder,'observations.json'),'utf8')):[];
  if(resume)await writeFile(path.join(folder,'observations-initial.json'),JSON.stringify(observations,null,2));
  const base=report.base;
  const email=process.env.COURTBOOK_LAB_EMAIL;
  const date=new Date(Date.now()+3*86400000).toLocaleDateString('en-CA',{timeZone:'Asia/Jakarta'});
  async function observe(id,description,action) {
    const item={id,description,startedAt:new Date().toISOString()};
    try {item.details=await action();item.status='Lulus';}
    catch(error){item.status='Perlu investigasi';item.error=String(error);}
    item.url=page.url();item.finishedAt=new Date().toISOString();
    await page.screenshot({path:path.join(folder,id+'.png'),fullPage:true});
    const previous=observations.findIndex(x=>x.id===id);
    if(previous>=0)observations[previous]=item;else observations.push(item);
    observations.sort((a,b)=>a.id.localeCompare(b.id));
    await writeFile(path.join(folder,'observations.json'),JSON.stringify(observations,null,2));
    console.log(id,item.status);
    return item;
  }
  if(!resume){
  await observe('EXP-01','Beranda publik dan proteksi riwayat tanpa login',async()=>{
    await page.goto(base);
    await expect(page.getByRole('heading',{level:1})).toBeVisible();
    await page.goto(base+'/bookings');
    await expect(page).toHaveURL(base+'/login');
    await expect(page.getByLabel('Email',{exact:true})).toBeVisible();
    return 'Pengunjung diarahkan dari /bookings ke /login.';
  });
  await observe('EXP-02','Pencarian, filter tenis, dan hasil kosong',async()=>{
    await page.goto(base+'/courts');
    await page.getByLabel('Nama lapangan',{exact:true}).fill('Tennis');
    await page.getByLabel('Jenis olahraga',{exact:true}).selectOption('tennis');
    await page.getByRole('button',{name:'Cari lapangan',exact:true}).click();
    await expect(page.getByRole('heading',{name:'Tennis Court A',exact:true})).toBeVisible();
    await page.getByLabel('Nama lapangan',{exact:true}).fill('TidakAda-'+process.env.COURTBOOK_LAB_RUN);
    await page.getByRole('button',{name:'Cari lapangan',exact:true}).click();
    await expect(page.getByRole('heading',{name:'Lapangan tidak ditemukan',exact:true})).toBeVisible();
    return 'Gabungan pencarian dan filter menghasilkan lapangan sesuai; query tanpa kecocokan menampilkan pesan kosong.';
  });
  await observe('EXP-03','Validasi form pemulihan password tanpa email',async()=>{
    await page.goto(base+'/forgot-password');
    await page.getByRole('button',{name:'Minta tautan reset',exact:true}).click();
    await expect(page.getByLabel('Email',{exact:true})).toHaveAttribute('aria-invalid','true');
    return 'Email kosong ditolak. Pengiriman/reset token lengkap tidak diuji pada eksplorasi ini.';
  });
  const registration=await observe('EXP-04','Registrasi akun Pelanggan khusus pengujian',async()=>{
    await page.goto(base+'/register');
    await page.getByLabel('Nama lengkap',{exact:true}).fill('Praktikum Modul 3 Docker');
    await page.getByLabel('Email',{exact:true}).fill(email);
    await page.getByLabel('Kata sandi',{exact:true}).fill('CourtBook123!');
    await page.getByLabel('Konfirmasi kata sandi',{exact:true}).fill('CourtBook123!');
    await page.getByRole('button',{name:'Buat akun pelanggan',exact:true}).click();
    await page.waitForURL('**/bookings');
    return 'Akun uji '+email+' dibuat melalui UI dan masuk ke riwayat kosong.';
  });
  if(registration.status!=='Lulus')throw new Error('Akun pengujian belum siap: '+registration.error);
  }
  const court=resume?control('inspect').activeCourts.find(x=>x.name==='MOD3 '+process.env.COURTBOOK_LAB_RUN+' Eksplorasi'):control('explore-court');
  let unpaidId;
  await observe('EXP-05','Jadwal, harga dua jam, dan pembuatan booking belum dibayar',async()=>{
    await page.goto(`${base}/courts/${court.id}?date=${date}`);
    await expect(page.getByRole('heading',{name:court.name,exact:true})).toBeVisible();
    await page.getByLabel('Lama bermain',{exact:true}).selectOption('2');
    await page.locator('[data-slot="15"]').check();
    await expect(page.locator('[data-price-total]')).toContainText('200.000');
    await page.getByRole('button',{name:'Lanjut: periksa pesanan',exact:false}).click();
    await page.waitForURL(/\/bookings\/\d+$/);
    unpaidId=Number(page.url().split('/').at(-1));
    const state=control('snapshot',String(unpaidId));
    expect(state.booking.status).toBe('held');expect(state.reservations).toHaveLength(2);
    expect(state.booking.paid_amount).toBe(0);
    return {booking:state.booking,slots:state.reservations.length,note:'Booking dibuat melalui UI; tidak memulai pembayaran eksternal.'};
  });
  if(unpaidId)await observe('EXP-06','Pembatalan booking belum dibayar dan riwayat',async()=>{
    await page.getByText('Ingin membatalkan pesanan?',{exact:true}).click();
    await page.getByRole('button',{name:'Batalkan booking',exact:true}).click();
    await expect(page.getByRole('dialog')).toBeVisible();
    await page.getByRole('dialog').getByRole('button',{name:'Batalkan booking',exact:true}).click();
    await page.waitForLoadState('networkidle');
    const state=control('snapshot',String(unpaidId));
    expect(state.booking.status).toBe('cancelled');expect(state.reservations).toHaveLength(0);expect(state.refunds).toHaveLength(0);
    await page.goto(base+'/bookings?status=cancelled');
    await expect(page.getByText(state.booking.code,{exact:true})).toBeVisible();
    return {booking:state.booking.code,status:state.booking.status,slots:0,refunds:0};
  });
  await observe('EXP-07','Logout dan login ulang dengan akun uji',async()=>{
    await page.goto(base+'/bookings');
    await page.locator('.home-account-menu summary').click();
    await page.locator('.home-account-menu').getByRole('button',{name:'Keluar',exact:true}).click();
    await page.goto(base+'/bookings');await expect(page).toHaveURL(base+'/login');
    await page.getByLabel('Email',{exact:true}).fill(email);
    await page.getByLabel('Kata sandi',{exact:true}).fill('CourtBook123!');
    await page.getByRole('button',{name:'Masuk',exact:false}).click();
    await page.waitForURL('**/bookings');
    return 'Logout mengakhiri akses; login benar memulihkan sesi akun uji.';
  });
  return observations;
}
