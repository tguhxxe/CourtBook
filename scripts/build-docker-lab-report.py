"""Produce a native DOCX lab report and include it in the portable evidence package."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
from zipfile import ZipFile,ZIP_DEFLATED
import xml.etree.ElementTree as E
import json

root=Path(__file__).resolve().parents[1]
out=root/'output/docker-lab-session'
docs=root/'output/documents'
report=json.loads((out/'execution.json').read_text(encoding='utf8'))
env=json.loads((out/'environment.json').read_text(encoding='utf8'))
cases=report['cases']
assert len(cases)==9 and all(c['status']=='Lulus' for c in cases)
assert len(report['exploration'])==7 and all(c['status']=='Lulus' for c in report['exploration'])
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
P='http://schemas.openxmlformats.org/package/2006/relationships'
E.register_namespace('w',W)
E.register_namespace('r',R)
q=lambda t:'{'+W+'}'+t
document=E.Element(q('document'))
body=E.SubElement(document,q('body'))
rels=E.Element('Relationships',xmlns=P)
E.SubElement(rels,'Relationship',{'Id':'rIdStyles','Type':R+'/styles','Target':'styles.xml'})
def paragraph(text='',style=None,parent=None,bold=False):
    parent=body if parent is None else parent
    p=E.SubElement(parent,q('p'))
    if style:
        pp=E.SubElement(p,q('pPr'))
        E.SubElement(pp,q('pStyle'),{q('val'):style})
    run=E.SubElement(p,q('r'))
    if bold:E.SubElement(E.SubElement(run,q('rPr')),q('b'))
    E.SubElement(run,q('t')).text=text
    return p
def table(headers,rows,widths=None):
    t=E.SubElement(body,q('tbl'))
    props=E.SubElement(t,q('tblPr'))
    E.SubElement(props,q('tblW'),{q('w'):'0',q('type'):'auto'})
    borders=E.SubElement(props,q('tblBorders'))
    for edge in ['top','left','bottom','right','insideH','insideV']:
        E.SubElement(borders,q(edge),{q('val'):'single',q('sz'):'4',q('color'):'CCD5E0'})
    margin=E.SubElement(props,q('tblCellMar'))
    for edge in ['top','left','bottom','right']:
        E.SubElement(margin,q(edge),{q('w'):'90',q('type'):'dxa'})
    grid=E.SubElement(t,q('tblGrid'))
    widths=widths or [int(9600/len(headers))]*len(headers)
    for width in widths:E.SubElement(grid,q('gridCol'),{q('w'):str(width)})
    for index,row in enumerate([headers,*rows]):
        tr=E.SubElement(t,q('tr'))
        trpr=E.SubElement(tr,q('trPr'))
        E.SubElement(trpr,q('cantSplit'))
        if index==0:E.SubElement(trpr,q('tblHeader'))
        for col,value in enumerate(row):
            tc=E.SubElement(tr,q('tc'))
            pr=E.SubElement(tc,q('tcPr'))
            E.SubElement(pr,q('tcW'),{q('w'):str(widths[col]),q('type'):'dxa'})
            if index==0:E.SubElement(pr,q('shd'),{q('fill'):'EAF0F8'})
            if isinstance(value,tuple):
                label,target=value
                p=paragraph('',parent=tc,style='TableText')
                rid='rIdLink'+str(len(rels))
                E.SubElement(rels,'Relationship',{'Id':rid,'Type':R+'/hyperlink','Target':target,'TargetMode':'External'})
                link=E.SubElement(p,q('hyperlink'),{'{'+R+'}id':rid})
                run=E.SubElement(link,q('r'))
                E.SubElement(E.SubElement(run,q('rPr')),q('rStyle'),{q('val'):'Hyperlink'})
                E.SubElement(run,q('t')).text=label
            else:paragraph(str(value),parent=tc,style='TableText',bold=index==0)
    paragraph()
def heading(text):paragraph(text,style='Heading1')
def when(iso):return datetime.fromisoformat(iso.replace('Z','+00:00')).astimezone(timezone(timedelta(hours=7))).strftime('%d November %Y, %H:%M:%S WIB')

paragraph('LAPORAN PRAKTIKUM SQA',style='Title')
paragraph('Modul 3 — Black Box Functional Testing',style='Subtitle')
paragraph('CourtBook | Hasil pengujian Docker | Versi 1.0 | 12 November 2026',style='Subtitle')
table(['Identitas','Keterangan'],[
    ['Praktikan','Teguh Setia'],['NIM / kelas','202310370311061 / B'],['Role','Pelanggan (Customer)'],
    ['Eksekutor','Codex melalui otomatisasi browser Edge; bukan eksekusi manual praktikan.'],
    ['Status dokumen','Hasil aktual berbantuan otomatisasi; siap direview. Demonstrasi manual dan persetujuan asisten belum dilakukan.'],
],[2200,7400])
paragraph('Ringkasan hasil: 5 kasus BVA dan 4 kasus EP Lulus. Tujuh pengamatan eksplorasi tambahan juga Lulus. '
          'Tidak ditemukan defect pada cakupan yang dijalankan; tidak dibuat Incident Report fiktif.',bold=True)

heading('1. Tujuan, dasar pengujian, dan cakupan')
paragraph('Pengujian menerapkan BVA tradisional dan EP Weak Robust pada panjang alasan pembatalan booking berbayar '
          'di proyek CourtBook. Dasar pengujian adalah Modul 3 versi 2.0, Test Plan CourtBook versi 1.3, '
          'serta Test Design Specification dan TTM CourtBook versi 1.3, diperbarui 23 Oktober 2026.')
table(['Elemen','Rujukan'],[
    ['Requirement','RQ-018: pembatalan berbayar yang memenuhi batas waktu; alasan wajib 5–200 karakter.'],
    ['Feature set','FS-008 — Pembatalan booking.'],['Test condition','TCond-061 — Validasi panjang alasan; tiap variasi menggunakan fixture baru.'],
    ['Coverage item','CI-039 — Field alasan pada formulir refund, required/minimum 5/maksimum 200.'],
    ['Ruang lingkup formal','Hanya validasi panjang field reason. Waktu, pembayaran, kepemilikan, dan sesi dibuat valid sebagai prasyarat.'],
    ['Di luar pengujian formal sesi ini','Seluruh kondisi Modul 2 lainnya, pembayaran provider nyata, transfer refund, beban, contention, dan pemeriksaan keamanan menyeluruh.'],
],[2200,7400])
paragraph('Satu variabel yang dianalisis adalah L, panjang teks reason dengan langkah satu karakter. '
          'Nilai uji berupa huruf ASCII tanpa spasi awal/akhir. Missing field, whitespace-only, tipe nonteks, '
          'dan Unicode tidak diklaim tercakup dalam empat partisi panjang yang dipilih.')

heading('2. Lingkungan dan persiapan data')
table(['Komponen','Kondisi aktual'],[
    ['Aplikasi','http://127.0.0.1:8000 melalui Docker Compose, app healthy dan scheduler running.'],
    ['Container',f"Image courtbook-local; PHP {env['php']}; Laravel {env['laravel']}; OS {env['containerOs']}."],
    ['Browser',f"Edge {report['browser']} di host Windows; viewport 1440×1080; locale id-ID; Asia/Jakarta."],
    ['Database',env['database']+' pada volume Docker. Backup konsisten dibuat sebelum mutasi.'],
    ['Akun uji',env['testAccount']+'; akun khusus yang dibuat melalui UI registrasi.'],
    ['Waktu kasus formal',when(report['startedAt'])+' sampai '+when(report['finishedAt'])],
    ['Baseline','HEAD e045f9755b1f167c9aba2d5757402e73e87fef93. Hash empat file penting pada container cocok dengan source lokal yang direview.'],
],[2200,7400])
paragraph('Sebelum eksplorasi, database berisi 2 akun dan 3 lapangan, tanpa booking/refund. '
          'Data tidak direset. Akun dan lapangan berlabel MOD3 ditambahkan khusus pengujian. '
          'Backup privat disimpan di output/docker-lab-session/private/database-before.sqlite dan di volume /data; '
          'backup tidak disertakan dalam paket bukti.')
paragraph('Setiap kasus formal memakai booking baru milik akun uji, confirmed/paid, dua jam pada D+3 '
          'pukul 10.00–12.00 WIB, tarif Rp100.000 per jam, total dan paid_amount Rp200.000, dua reservasi, '
          'dan belum memiliki refund. Pembayaran adalah fixture lokal yang konsisten, bukan transaksi Midtrans. '
          'Koneksi browser ke luar localhost diblokir. Database hanya dibaca untuk snapshot pengamatan; '
          'perubahan aplikasi dilakukan melalui formulir web setelah fixture siap.')

heading('3. Analisis Boundary Value Analysis')
paragraph('n = 1 karena hanya panjang alasan yang menjadi variabel batas. Lima nilai dipilih: '
          'Min=5, Min+=6, Nominal=100, Max−=199, dan Max=200 karakter. Semua berada di rentang valid inklusif.')
table(['Kandidat','Titik','Panjang','Keputusan','ID kasus'],[
    [f'RAW-RF-{i+1:02}',label,str(length),'Pertahankan',cases[i]['id']]
    for i,(label,length) in enumerate(zip(['Min','Min+','Nominal','Max−','Max'],[5,6,100,199,200]))
],[1500,1200,1000,2100,3800])
paragraph('Penurunan jumlah: 5n=5 kandidat; duplikat nominal yang dihapus n−1=0; '
          'jumlah unik 5−0=5. Pemeriksaan dengan 4n+1=4(1)+1=5 sesuai. '
          'n=1 diperbolehkan template; tidak perlu memaksakan tiga variabel atau 13 kasus.')

heading('4. Analisis Equivalence Partitioning Weak Robust')
table(['Partisi','Aturan','Perwakilan','Kelas / alasan'],[
    ['P1','L=0','Kosong','Invalid: melanggar kewajiban pengisian.'],
    ['P2','1≤L≤4','4 karakter','Invalid: di bawah minimum 5.'],
    ['P3','5≤L≤200','100 karakter','Valid: memenuhi rentang panjang.'],
    ['P4','L≥201','201 karakter','Invalid: di atas maksimum 200.'],
],[1400,2000,1800,4400])
paragraph('Keempat partisi saling lepas untuk domain panjang teks L≥0. Satu partisi valid dan tiga '
          'partisi invalid menghasilkan empat kasus. Pada kasus invalid hanya reason yang tidak valid; '
          'sesi, CSRF, booking, kepemilikan, dan waktu tetap sah. EP tidak memakai rumus jumlah kasus BVA.')
paragraph('Nominal BVA dan perwakilan EP valid sama-sama 100 karakter. ID tetap dipisahkan untuk '
          'menunjukkan cakupan teknik: total 9 ID kasus dengan 8 panjang input berbeda.')

heading('5. Hasil eksekusi dan bukti')
paragraph('Kasus dijalankan pada browser sesungguhnya melalui formulir web. Masing-masing menyimpan '
          'screenshot sebelum submit, screenshot sesudah submit, dan result.json berisi input, panjang pada POST, '
          'keberadaan CSRF, kode booking, serta snapshot database sebelum/sesudah. HTTP 302 adalah redirect '
          'form; status Lulus ditentukan dari UI dan perubahan data, bukan HTTP 302 saja.')
rows=[]
for c in cases:
    short=(f"Diterima; cancelled; 0 slot; 1 refund Rp200.000 (requested)." if 5<=c['length']<=200 else
           f"Ditolak: {c['validation']} Booking tetap confirmed/paid; 2 slot; 0 refund.")
    rows.append([c['id'],str(c['length']),c['fixture']['code'],short,c['status'],
                 ('Buka',f"../docker-lab-session/evidence/{c['id']}/README.md")])
table(['ID','L','Booking','Hasil aktual ringkas','Status','Bukti'],rows,[1800,450,1750,4000,850,750])
paragraph('Pada P4, maxlength HTML diubah dari 200 menjadi 201 hanya melalui Inspect Element. '
          'Request benar-benar membawa 201 karakter dan CSRF sah; server menolak dengan pesan '
          '“alasan refund maksimal 200 karakter.” Kode aplikasi tidak diubah.')
paragraph('Kasus valid membuat tepat satu refund requested sebesar paid_amount Rp200.000 dan '
          'menyimpan alasan sesuai input, melepas dua slot, serta membuka halaman Refund saya. '
          'Kasus invalid tidak mengubah status booking/pembayaran, reservasi, atau jumlah refund. '
          'Tidak ada error JavaScript yang tercatat pada rangkaian kasus ini.')

heading('6. Hasil eksplorasi tambahan')
table(['ID','Alur','Hasil','Rujukan'],[
    [item['id'],item['description'],item['status'],
     ('Screenshot',f"../docker-lab-session/exploration/{item['id']}.png")]
    for item in report['exploration']
],[1300,5600,1200,1500])
paragraph('Eksplorasi memverifikasi proteksi guest, pencarian/filter dan hasil kosong, validasi email kosong '
          'pada pemulihan password, registrasi, jadwal/harga, pembuatan booking held, pembatalan unpaid '
          'tanpa refund, riwayat, serta logout/login. Pengujian token reset lengkap tidak dilakukan. '
          'Pengamatan eksplorasi bukan tambahan partisi BVA/EP dan tidak menggantikan seluruh kondisi Modul 2.')
paragraph('Percobaan awal EXP-05 berhenti karena skrip memakai pencocokan exact pada label tombol '
          'yang memiliki simbol panah. Skrip disesuaikan, lalu EXP-05/06 berhasil. '
          'Catatan awal dipertahankan di observations-initial.json; ini kendala alat uji, bukan defect aplikasi.')

heading('7. Traceability dan incident')
paragraph('RQ-018 → FS-008 → TCond-061 → CI-039 terhubung ke TC-BVA-RF-01 s.d. TC-BVA-RF-05 '
          'dan TC-EP-RF-01 s.d. TC-EP-RF-04. Status dan tautan bukti terisi pada sheet '
          '04_Rancangan_dan_Eksekusi dan 05_Traceability workbook Docker. '
          'Tidak ditemukan defect dalam kasus dan pengamatan yang dijalankan; indeks incident tetap kosong. '
          'Jika demonstrasi manual menemukan selisih, buat Incident Report berdasarkan template yang disediakan '
          'dan perbarui relasi pada sheet 04–06. Hasil ini tidak menyatakan seluruh aplikasi bebas defect.')

heading('8. Persiapan demonstrasi dan sampling')
paragraph('Praktikan tetap perlu menjalankan sampel secara manual serta menjawab pertanyaan asisten. '
          'Pengujian otomatis yang dicatat tidak diklaim sebagai eksekusi manual Teguh Setia. '
          'Dua booking berikut sudah disiapkan tetapi belum diuji manual:')
table(['Demo','Booking','URL'],[[f['demo'],f['code'],f['url']] for f in env.get('demoFixtures',[])],[2000,2500,5100])
paragraph('Login menggunakan akun uji pada Bagian 2, kata sandi demo CourtBook123!. '
          'Pada DEMO-BVA-01 masukkan “Batal” (5 karakter), konfirmasi, lalu amati pembatalan dan refund. '
          'Pada DEMO-EP-04 masukkan 201 karakter dari workbook, ubah maxlength dahulu, lalu amati penolakan. '
          'Jangan gunakan booking valid sebelumnya yang sudah cancelled. '
          'Jika fixture sudah terpakai atau melewati batas waktu, jalankan scripts/prepare-docker-demo.py untuk membuat yang baru.')
paragraph('Pokok jawaban sampling: (1) jelaskan n=1 dan penurunan 5n ke 4n+1; (2) jelaskan aturan '
          'dan alasan empat partisi; (3) jelaskan satu input invalid pada Weak Robust; (4) telusuri requirement '
          'ke kasus, hasil, dan bukti; (5) bedakan pengajuan refund manual dari transfer dana selesai.')

heading('9. Berkas dan status penyelesaian')
paragraph('Workbook utama: Module_3_Lab_Session_CourtBook_Docker.xlsx. '
          'Paket penyerahan: Module_3_Lab_Session_CourtBook_Docker_Paket.zip. '
          'Ekstrak seluruh paket agar tautan relatif dari workbook/laporan ke screenshot dan JSON tetap tersedia. '
          'Workbook PHP portabel sebelumnya dipertahankan terpisah dan tidak dicampur dengan hasil Docker.')
table(['Aktivitas','Status'],[
    ['Pre-Lab: identitas, test basis, BVA, EP dan rancangan','Selesai untuk input yang dipilih.'],
    ['Eksekusi berbantuan otomatisasi pada Docker','9/9 kasus Lulus; 7/7 pengamatan eksplorasi Lulus.'],
    ['Bukti dan traceability','Selesai dan terhubung.'],['Incident Report','Tidak diperlukan saat ini karena tidak ditemukan defect.'],
    ['Demonstrasi manual dan jawaban sampling praktikan','Belum dilakukan; panduan dan fixture siap.'],
    ['Validasi asisten dan pengumpulan ke LMS','Belum dikonfirmasi.'],
],[4700,4900])

section=E.SubElement(body,q('sectPr'))
E.SubElement(section,q('pgSz'),{q('w'):'11906',q('h'):'16838'})
E.SubElement(section,q('pgMar'),{q('top'):'1100',q('right'):'1100',q('bottom'):'1100',q('left'):'1100'})
styles=E.Element(q('styles'))
defaults=E.SubElement(styles,q('docDefaults'))
rdefault=E.SubElement(E.SubElement(defaults,q('rPrDefault')),q('rPr'))
E.SubElement(rdefault,q('rFonts'),{q('ascii'):'Calibri',q('hAnsi'):'Calibri'})
E.SubElement(rdefault,q('sz'),{q('val'):'22'})
pdefault=E.SubElement(E.SubElement(defaults,q('pPrDefault')),q('pPr'))
E.SubElement(pdefault,q('spacing'),{q('after'):'120',q('line'):'260',q('lineRule'):'auto'})
for sid,name,size,color in [('Normal','Normal','22','243447'),('Title','Title','34','17365D'),
                             ('Subtitle','Subtitle','23','52667A'),('Heading1','heading 1','26','17365D'),
                             ('TableText','Table Text','19','243447')]:
    st=E.SubElement(styles,q('style'),{q('type'):'paragraph',q('styleId'):sid})
    if sid=='Normal':st.set(q('default'),'1')
    E.SubElement(st,q('name'),{q('val'):name})
    pp=E.SubElement(st,q('pPr'))
    E.SubElement(pp,q('spacing'),{q('before'):'180' if sid=='Heading1' else '0',q('after'):'100'})
    if sid in ('Title','Subtitle','Heading1'):E.SubElement(pp,q('keepNext'))
    if sid=='Heading1':E.SubElement(pp,q('outlineLvl'),{q('val'):'0'})
    rp=E.SubElement(st,q('rPr'))
    E.SubElement(rp,q('sz'),{q('val'):size});E.SubElement(rp,q('color'),{q('val'):color})
    if sid in ('Title','Heading1'):E.SubElement(rp,q('b'))
hyperlink=E.SubElement(styles,q('style'),{q('type'):'character',q('styleId'):'Hyperlink'})
E.SubElement(hyperlink,q('name'),{q('val'):'Hyperlink'})
hp=E.SubElement(hyperlink,q('rPr'))
E.SubElement(hp,q('color'),{q('val'):'0563C1'});E.SubElement(hp,q('u'),{q('val'):'single'})
types=E.Element('Types',xmlns='http://schemas.openxmlformats.org/package/2006/content-types')
for ext,kind in [('rels','application/vnd.openxmlformats-package.relationships+xml'),('xml','application/xml')]:
    E.SubElement(types,'Default',{'Extension':ext,'ContentType':kind})
for name,kind in [('/word/document.xml','application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml'),
                   ('/word/styles.xml','application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml')]:
    E.SubElement(types,'Override',{'PartName':name,'ContentType':kind})
package_rels=E.Element('Relationships',xmlns=P)
E.SubElement(package_rels,'Relationship',{'Id':'rId1','Type':R+'/officeDocument','Target':'word/document.xml'})
dest=docs/'Laporan_Modul_3_CourtBook_Docker.docx'
with ZipFile(dest,'w',ZIP_DEFLATED) as z:
    for name,xml in [('[Content_Types].xml',types),('_rels/.rels',package_rels),
                     ('word/document.xml',document),('word/styles.xml',styles),('word/_rels/document.xml.rels',rels)]:
        z.writestr(name,E.tostring(xml,encoding='utf-8',xml_declaration=True))
bundle=docs/'Module_3_Lab_Session_CourtBook_Docker_Paket.zip'
with ZipFile(bundle,'a',ZIP_DEFLATED) as z:
    assert 'documents/'+dest.name not in z.namelist(),'Regenerate the evidence package before rebuilding the DOCX report.'
    z.write(dest,'documents/'+dest.name)
with ZipFile(dest) as z:
    assert z.testzip() is None
    for name in z.namelist():E.fromstring(z.read(name))
    text=' '.join(t.text or '' for t in document.findall('.//'+q('t')))
    assert all(c['id'] in text for c in cases)
    assert all(item['id'] in text for item in report['exploration'])
print('Created:',dest)
print('Included DOCX in Docker evidence package. Verified XML/ZIP structure, report counts, and evidence references.')
