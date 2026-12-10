"""Record observed browser results in a separate workbook and package evidence."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from datetime import datetime, timezone, timedelta
from collections import Counter
import json
import os
import re
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
docker_mode=os.environ.get('COURTBOOK_LAB_MODE')=='docker'
out=root/('output/docker-lab-session' if docker_mode else 'output/lab-session')
suffix='_Docker' if docker_mode else ''
documents=root/'output/documents'
source=documents/'Module_3_PreLab_CourtBook_Reviewed.xlsx'
dest=documents/f'Module_3_Lab_Session_CourtBook{suffix}.xlsx'
report=json.loads((out/'execution.json').read_text(encoding='utf8'))
environment=json.loads((out/'environment.json').read_text(encoding='utf8'))
assert len(report['cases'])==9 and not report.get('setupError')
assert all(c['status']=='Lulus' for c in report['cases']), 'Review genuine failures before generating incident documentation.'
assert not report['pageErrors']
NS='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG='http://schemas.openxmlformats.org/package/2006/relationships'
ET.register_namespace('',NS)
ET.register_namespace('r',REL)
q=lambda t:'{'+NS+'}'+t
with ZipFile(source) as z:
    parts={name:z.read(name) for name in z.namelist()}
sheets={i:ET.fromstring(parts[f'xl/worksheets/sheet{i}.xml']) for i in range(1,8)}
def setcell(sheet,address,text):
    parent=sheets[sheet]
    c=parent.find(f".//{q('c')}[@r='{address}']")
    assert c is not None,address
    for child in list(c):c.remove(child)
    c.set('t','inlineStr')
    t=ET.SubElement(ET.SubElement(c,q('is')),q('t'))
    t.text=str(text)
def getcell(sheet,address):
    return ''.join(t.text or '' for t in sheets[sheet].findall(f".//{q('c')}[@r='{address}']//{q('t')}"))
def localtime(iso):
    return datetime.fromisoformat(iso.replace('Z','+00:00')).astimezone(timezone(timedelta(hours=7))).strftime('%d/%m/%Y %H:%M:%S WIB')

setcell(1,'A29','HASIL LAB SESSION COURTBOOK | 5 BVA + 4 EP = 9 kasus; seluruhnya Lulus pada otomatisasi browser Edge oleh Codex. '
        'Input, hasil halaman, dan kondisi database sebelum-sesudah tersimpan sebagai bukti. '
        'Tidak ditemukan defect pada sembilan kasus ini. Praktikan tetap perlu demonstrasi manual dan menjawab sampling asisten.')
setcell(2,'B5','Praktikan: Teguh Setia | Kelas B. Eksekutor: Codex, otomatisasi browser Edge; bukan eksekusi manual praktikan.')
setcell(2,'B7',f'Lab Session{suffix} v1.0 | 12 November 2026 | HEAD e045f9755b1f167c9aba2d5757402e73e87fef93 | 9/9 Lulus (otomatisasi)')
setcell(2,'A27',f"LINGKUNGAN EKSEKUSI: {environment['php']}; {environment['laravel']}; Node {environment['node']}; "
        f"Edge {report['browser']}; host Windows{' / container Linux Docker' if docker_mode else ''}; viewport 1440x1080; locale id-ID dan WIB; {report['base']}. "
        f"Database SQLite: {environment['database']}. {'Akun dan lapangan uji berlabel MOD3; backup sebelum pengujian tersedia. ' if docker_mode else ''}Fixture pembayaran lokal, tanpa transaksi provider. "
        'Baseline Modul 2 berbeda commit; aturan alasan 5-200 tetap sesuai test basis. '
        'Eksekusi oleh Codex melalui otomatisasi; persetujuan asisten dan demo manual belum dilakukan.')
setcell(5,'C6',getcell(5,'C6').replace('siapkan ulang sebelum SETIAP kasus; belum dibuat/dieksekusi',
        'dibuat ulang sebelum setiap kasus pada eksekusi ini').replace('Catat ID/kode aktual fixture saat eksekusi; jangan pakai ID buatan sebagai hasil.',
        'Kode booking aktual dan kondisi sebelum-sesudah dicatat pada hasil serta result.json tiap kasus. '
        'Setiap kasus menggunakan lapangan tenis fixture tersendiri dengan tarif dan kondisi setara; tidak ada bentrok antarkasus. '
        'Akun A adalah '+environment.get('testAccount','pelanggan@courtbook.test')+'.').replace(
        'Gunakan database uji terpisah dan fixture lokal yang sah, tanpa pembayaran eksternal.',
        'Gunakan akun dan lapangan fixture MOD3 pada database Docker lokal yang telah dicadangkan; tanpa pembayaran eksternal.'
        if docker_mode else 'Gunakan database uji terpisah dan fixture lokal yang sah, tanpa pembayaran eksternal.'))
if docker_mode:
    setcell(1,'A29','HASIL LAB SESSION DOCKER | 5 BVA + 4 EP = 9 kasus, seluruhnya Lulus. '
            'Eksplorasi tambahan 7 pengamatan juga Lulus, dicatat terpisah pada laporan. '
            'Data input, screenshot dan snapshot database tersedia. Eksekutor Codex melalui otomatisasi; demonstrasi manual praktikan dan validasi asisten masih diperlukan.')
setcell(5,'A20','HASIL EKSEKUSI: 9/9 Lulus, 0 Gagal, 0 Terblokir. Browser dioperasikan otomatis oleh Codex; '
        'tidak diklaim sebagai pengujian manual oleh Teguh Setia. Kolom I membuka ringkasan bukti per kasus; '
        'folder tersebut juga memuat screenshot input, screenshot hasil, dan result.json. '
        'Kasus 201 karakter mengubah hanya maxlength di DOM; request benar-benar mengirim 201 karakter dengan CSRF sah. '
        'Demonstrasi manual praktikan dan validasi asisten tetap perlu dilakukan.')
setcell(6,'A17','TTM HASIL: 9 ID kasus pada RQ-018 -> FS-008 -> TCond-061 -> CI-039 sudah dieksekusi melalui otomatisasi browser, seluruhnya Lulus. '
        'Cakupan hanya panjang alasan pembatalan berbayar. Ini bukan klaim seluruh kebutuhan CourtBook telah diuji. '
        'Tidak ada Incident ID karena tidak ditemukan defect dalam kasus yang dijalankan.')
setcell(7,'A18','HASIL: tidak ditemukan defect pada 9 kasus yang dieksekusi melalui otomatisasi browser. '
        'Tabel incident tetap kosong; tidak membuat Incident Report fiktif. '
        'Hasil ini terbatas pada cakupan input alasan, bukan pernyataan bahwa seluruh aplikasi bebas defect. '
        'Bila demo manual menemukan selisih, buat laporan dari temuan nyata dan perbarui sheet 04-06.')

for i,c in enumerate(report['cases']):
    assert c['submittedLength']==c['length'] and c['csrfPresent']
    before,after=c['before'],c['after']
    valid=5<=c['length']<=200
    if valid:
        assert after['booking']['status']=='cancelled' and len(after['reservations'])==0
        assert len(after['refunds'])==1 and after['refunds'][0]['reason']==c['input']
        observed=(f"Input {c['length']} karakter diterima. Booking {c['fixture']['code']}: confirmed -> cancelled; "
                  f"reservasi 2 -> 0. Refund 0 -> 1, ID {after['refunds'][0]['id']}, requested, Rp200.000; "
                  'alasan tersimpan sama dengan input. Dialihkan ke Refund saya; UI menyatakan penanganan manual.')
    else:
        assert after['booking']['status']=='confirmed' and after['booking']['payment_status']=='paid'
        assert len(after['reservations'])==2 and len(after['refunds'])==0
        observed=(f"Input {c['length']} karakter ditolak: {c['validation']} Booking {c['fixture']['code']} "
                  'tetap confirmed/paid; reservasi tetap 2; refund tetap 0. Tetap pada detail booking.')
    if c['length']==201:
        observed+=' Maxlength DOM 200 -> 201; panjang pada POST terverifikasi 201.'
    observed+=' HTTP POST 302 diikuti halaman hasil; penilaian berdasarkan UI dan data, bukan kode HTTP saja.'
    c['observedSummary']=observed
    r=9+i
    assert getcell(5,f'A{r}')==c['id']
    setcell(5,f'F{r}',observed)
    setcell(5,f'G{r}',c['status'])
    setcell(5,f'H{r}',localtime(c['finishedAt'])+'\nCodex (otomatisasi Edge)')
    setcell(5,f'I{r}','Buka bukti '+c['id']+'\nREADME.md + 2 screenshot + result.json')
    setcell(6,f'D{6+i}',c['status']+' (otomatisasi)')
    setcell(6,f'F{6+i}',f"Booking {c['fixture']['code']}; lihat bukti sheet 04. Demo manual praktikan masih diperlukan.")
    if i<5:
        setcell(3,f'G{9+i}',observed)
        sheets[3].find(f".//{q('row')}[@r='{9+i}']").set('ht','190')

    evidence=out/'evidence'/c['id']
    note=(f"# {c['id']}\n\nStatus: **{c['status']}**. Waktu: {localtime(c['finishedAt'])}.\n\n"
          'Eksekutor: Codex melalui otomatisasi browser Edge. Bukan eksekusi manual praktikan.\n\n'
          f"Booking fixture lokal: `{c['fixture']['code']}` (ID {c['fixture']['id']}); jadwal {c['fixture']['starts_at']}.\n\n"
          f"{observed}\n\n"
          '| Pemeriksaan | Sebelum | Sesudah |\n|---|---|---|\n'
          f"| Status booking | {before['booking']['status']} | {after['booking']['status']} |\n"
          f"| Status pembayaran | {before['booking']['payment_status']} | {after['booking']['payment_status']} |\n"
          f"| Reservasi booking | {len(before['reservations'])} | {len(after['reservations'])} |\n"
          f"| Refund booking | {len(before['refunds'])} | {len(after['refunds'])} |\n\n"
          f"Panjang input di browser: {c['length']}; panjang yang benar-benar dikirim: {c['submittedLength']}; CSRF sah hadir.\n\n"
          '[Data pengamatan lengkap](result.json)\n\n'
          '## Input sebelum submit\n\n![Input](01-input.png)\n\n'
          '## Hasil sesudah submit\n\n![Hasil](02-result.png)\n')
    (evidence/'README.md').write_text(note,encoding='utf8')

# Add portable links relative to the workbook; keep evidence next to its documents directory.
links=ET.Element(q('hyperlinks'))
sheet=sheets[5]
children=list(sheet)
position=next((j for j,x in enumerate(children) if x.tag in (q('printOptions'),q('pageMargins'),q('pageSetup'))),len(children))
sheet.insert(position,links)
relationships=ET.Element('Relationships',xmlns=PKG)
for i,c in enumerate(report['cases'],1):
    rid='rIdLabEvidence'+str(i)
    ET.SubElement(links,q('hyperlink'),{'ref':f'I{8+i}','{'+REL+'}id':rid,'tooltip':'Ringkasan, screenshot, dan data sebelum-sesudah'})
    ET.SubElement(relationships,'Relationship',{'Id':rid,'Type':REL+'/hyperlink',
        'Target':f"../{out.name}/evidence/{c['id']}/README.md",'TargetMode':'External'})
parts['xl/worksheets/_rels/sheet5.xml.rels']=ET.tostring(relationships,encoding='utf-8',xml_declaration=True)
for i,sheet in sheets.items():
    parts[f'xl/worksheets/sheet{i}.xml']=ET.tostring(sheet,encoding='utf-8',xml_declaration=True)
with ZipFile(dest,'w',ZIP_DEFLATED) as z:
    for name,content in parts.items():z.writestr(name,content)

counts=Counter(c['status'] for c in report['cases'])
summary=['# Lab Session Modul 3 — CourtBook','',
    'Praktikan: Teguh Setia, 202310370311061, kelas B.', '',
    f"Eksekusi: {localtime(report['startedAt'])} sampai {localtime(report['finishedAt'])}.",'',
    '**Hasil: 9 Lulus, 0 Gagal, 0 Terblokir.** Tidak ditemukan defect dalam sembilan kasus yang dijalankan.','',
    'Metode: otomatisasi browser Edge oleh Codex pada aplikasi lokal. Ini adalah bukti eksekusi berbantuan otomatisasi; '
    'modul meminta kemampuan pengujian manual, sehingga praktikan tetap perlu mendemonstrasikan sampel kepada asisten. '
    'Belum ada persetujuan asisten.','',
    '## Cakupan dan lingkungan','',
    'Validasi panjang alasan pembatalan berbayar: RQ-018 → FS-008 → TCond-061 → CI-039. '
    'Satu variabel panjang teks; bukan seluruh fitur pembatalan atau seluruh aplikasi.','',
    f"- {environment['php']}",f"- {environment['laravel']}; Node {environment['node']}",
    f"- Edge {report['browser']}; Windows; viewport 1440×1080; locale id-ID dan Asia/Jakarta.",
    f"- URL {report['base']}; database `{environment['database']}`.",
    '- Booking fixture terpisah per kasus, lunas Rp200.000, dua slot, D+3 pukul 10.00–12.00 WIB. '
    'Pembayaran adalah fixture lokal, bukan transaksi Midtrans; koneksi browser di luar localhost diblokir.',
    ('- Container Docker dan scheduler tetap berjalan; data dan bukti dipertahankan.' if docker_mode else
     '- Server dihentikan sesudah eksekusi; data dan bukti dipertahankan.'),'',
    '## Hasil per kasus','',
    '| Kasus | Panjang | Status | Booking | Bukti |','|---|---:|---|---|---|']
for c in report['cases']:
    summary.append(f"| {c['id']} | {c['length']} | {c['status']} | {c['fixture']['code']} | [Buka](evidence/{c['id']}/README.md) |")
summary += ['', 'Input valid membatalkan booking, melepas dua slot, dan membuat tepat satu refund requested Rp200.000. '
    'Input invalid menampilkan validasi alasan serta mempertahankan booking confirmed/paid, dua slot, dan nol refund. '
    'Tiap kasus menyimpan screenshot input/hasil dan snapshot database baca-saja sebelum/sesudah.','',
    '## Penjelasan untuk sampling','',
    '1. **Mengapa n=1?** Yang dianalisis hanya panjang field reason. Sesi, kepemilikan, pembayaran, dan waktu '
    'merupakan prasyarat valid, bukan variabel batas tambahan.',
    '2. **Mengapa 5 kasus BVA?** Min 5, Min+ 6, Nominal 100, Max− 199, Max 200. '
    '5n=5 kandidat; n−1=0 duplikat nominal; final 5=4n+1. n=1 diperbolehkan oleh template.',
    '3. **Mengapa 4 partisi EP?** Panjang 0 (wajib), 1–4 (terlalu pendek), 5–200 (valid), ≥201 (terlalu panjang). '
    'Partisi saling lepas; satu perwakilan per partisi cukup untuk cakupan panjang ini.',
    '4. **Mengapa Weak Robust?** Pada kasus invalid hanya reason yang tidak valid. Input dan prasyarat lain tetap sah.',
    '5. **Mengapa 201 karakter bisa dikirim?** Untuk menguji server, maxlength pada DOM diubah 200 menjadi 201; '
    'request POST terbukti membawa 201 karakter dengan CSRF sah. Kode server tidak diubah.',
    '6. **Mengapa tidak ada Incident Report?** Tidak ditemukan selisih terhadap expected result pada kasus yang '
    'dijalankan. Jika demo manual menghasilkan selisih, dokumentasikan defect nyata dan perbarui sheet 04–06.',
    '7. **Mengapa nominal BVA dan EP valid sama?** Nilainya sama-sama 100, tetapi ID dipisah untuk menunjukkan '
    'cakupan tiap teknik. Totalnya 9 ID kasus dengan 8 nilai panjang yang berbeda.','',
    '## Persiapan demonstrasi manual','',
    'Jalankan perintah berikut dari root proyek untuk menyalakan kembali lingkungan yang sama dan membuat '
    'dua booking demo baru; hasil pengujian yang sudah dicatat tidak ditimpa.','',
    '```powershell',r'powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-lab-demo.ps1','```','',
    'Buka URL yang dicetak, login dengan akun demo Pelanggan dari README proyek. '
    'Demonstrasikan alasan `Batal` (5 karakter) pada booking DEMO-BVA dan alasan 201 karakter pada booking DEMO-EP '
    '(ubah maxlength dahulu). Jangan memakai booking valid lama yang sudah cancelled. '
    'Siapkan penjelasan alur requirement → input → batas/partisi → test case → hasil → bukti.','',
    'Untuk 201 karakter, gunakan teks di Data Uji TC-EP-RF-04, tanpa awalan `reason =` dan tanpa baris baru. '
    'Simpan hasil demo manual sebagai catatan baru dengan tanggal serta nama penguji yang benar.','',
    '## Berkas penyerahan','',
    '- Workbook hasil: `../documents/Module_3_Lab_Session_CourtBook.xlsx`.',
    '- Data mentah: `execution.json`, `environment.json`, dan folder `evidence`.',
    '- Paket ZIP berisi workbook, laporan, dan bukti dengan struktur folder yang menjaga tautan relatif. '
    'Ekstrak seluruh paket sebelum membuka workbook; jangan hanya memindahkan file XLSX.',
    '- Jika bukti diserahkan lewat Drive/LMS, unggah paket atau folder lengkap dan pastikan asisten bisa membukanya.',
    '- Percobaan awal gagal pada konfigurasi router sebelum satu pun kasus berjalan; dicatat pada '
    '`previous-attempt-1.json`. Router peluncur diperbaiki, lalu seluruh kasus dijalankan pada database baru. '
    'Ini kendala persiapan, bukan defect aplikasi dalam cakupan pengujian.','']
if docker_mode:
    # Replace the portable-PHP demo section with instructions for the actual Docker app.
    start=summary.index('## Persiapan demonstrasi manual')
    end=summary.index('## Berkas penyerahan')
    demo=['## Persiapan demonstrasi manual','',
          'Lingkungan praktikum adalah Docker Compose: app healthy dan scheduler running, pada http://127.0.0.1:8000. '
          'Tidak perlu menjalankan PHP portabel atau artisan serve di host.','',
          f"Akun uji khusus: `{environment['testAccount']}`; kata sandi demo: `CourtBook123!`. "
          'Akun dibuat melalui form registrasi, bukan mengubah akun pengguna sebelumnya.','']
    for fixture in environment.get('demoFixtures',[]):
        demo.append(f"- {fixture['demo']}: {fixture['code']}, {fixture['url']}. Status: disiapkan, belum didemonstrasikan manual.")
    demo+=['','Pada DEMO-BVA-01 masukkan alasan `Batal` (5 karakter); pada DEMO-EP-04 gunakan teks 201 karakter dari '
           'TC-EP-RF-04 (ubah maxlength DOM terlebih dahulu). Selalu konfirmasi pembatalan dan periksa hasil. '
           'Jangan memakai booking hasil pengujian valid yang sudah cancelled.','',
           'Untuk menyiapkan booking demo baru jika sudah terpakai atau melewati batas 24 jam, jalankan dari root proyek:','',
           '```powershell',r"& 'C:\Users\Akbar\AppData\Local\Python\pythoncore-3.15-64\python.exe' scripts\prepare-docker-demo.py",'```','',
           'Catat hasil manual dengan nama praktikan dan waktu sebenarnya pada salinan workbook. '
           'Persetujuan asisten belum dicatat.','']
    summary[start:end]=demo
    summary=[line.replace('../documents/Module_3_Lab_Session_CourtBook.xlsx','../documents/'+dest.name) for line in summary]
    summary=[line for line in summary if not line.startswith('- Percobaan awal gagal pada konfigurasi router')]
    summary+=['','## Eksplorasi tambahan pada Docker','',
        'Pengamatan berikut membantu memahami alur aplikasi. Pengamatan ini tidak menambah jumlah partisi EP '
        'atau kasus BVA dan tidak mengklaim seluruh kondisi Modul 2 sudah diuji.','',
        '| ID | Alur yang diamati | Hasil | Bukti |','|---|---|---|---|']
    for item in report.get('exploration',[]):
        summary.append(f"| {item['id']} | {item['description']} | {item['status']} | [Screenshot](exploration/{item['id']}.png) |")
    summary+=['','Pemulihan password hanya diuji pada validasi email kosong; alur token reset lengkap, '
        'otorisasi lintas akun, contention booking, dan pembayaran provider tidak diuji pada sesi eksplorasi ini.','',
        'Skrip eksplorasi sempat tidak menemukan tombol Lanjut karena exact-match tidak memasukkan simbol panah. '
        'Pencocokan skrip diperbaiki tanpa mengubah aplikasi, kemudian booking dan pembatalan unpaid berhasil. '
        'Pengamatan awal disimpan dalam exploration/observations-initial.json. Kendala skrip ini bukan defect aplikasi.','',
        '## Integritas lingkungan dan data','',
        'Sebelum pengujian terdapat 2 akun, 3 lapangan, 0 booking, dan 0 refund. '
        'Database dicadangkan secara konsisten melalui SQLite VACUUM INTO sebelum mutasi. '
        'Pengujian menambah akun/lapangan berlabel khusus; tidak mereset database atau mengubah akun yang sudah ada. '
        'Backup privat tidak dimasukkan ke paket bukti.','',
        'Hash SHA-256 empat file penting (validasi alasan, controller refund, layanan booking, dan formulir) '
        'di container sama dengan file sumber yang direview. Metadata container dan versi ada di environment.json. '
        'Bukti pengujian PHP portabel sebelumnya tetap disimpan terpisah; berkas berakhiran _Docker adalah hasil lingkungan praktikum terbaru.','']
(out/'Laporan_Lab_Session.md').write_text('\n'.join(summary),encoding='utf8')

bundle=documents/f'Module_3_Lab_Session_CourtBook{suffix}_Paket.zip'
files=[dest,out/'Laporan_Lab_Session.md',out/'execution.json',out/'environment.json',out/'cases.json',out/'previous-attempt-1.json']
files += sorted((out/'evidence').rglob('*'))
if docker_mode:
    files+=sorted((out/'exploration').rglob('*'))
    files+=[out/'before.json',out/'after.json']
with ZipFile(bundle,'w',ZIP_DEFLATED) as z:
    for file in files:
        if file.is_file():z.write(file,str(file.relative_to(root/'output')).replace('\\','/'))

with ZipFile(dest) as z:
    assert z.testzip() is None
    for name in z.namelist():
        if name.endswith('.xml'):ET.fromstring(z.read(name))
    for c in report['cases']:
        for name in ['README.md','01-input.png','02-result.png','result.json']:
            assert (out/'evidence'/c['id']/name).is_file()
    assert len(links)==9
    for r in range(9,18):
        assert getcell(5,f'G{r}')=='Lulus' and getcell(5,f'J{r}')==''
print('Saved:',dest)
print('Saved:',bundle)
print('Verified 9 results, 18 screenshots, 9 evidence links, empty incident IDs, and XML/ZIP integrity.')
