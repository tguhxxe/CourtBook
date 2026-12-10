"""Fill the supplied Module 3 workbook using only Python's standard library."""
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(r'C:\Users\Akbar\Downloads\Module_3_Test_Artifacts.xlsx')
DEST = ROOT / 'output/documents/Module_3_PreLab_CourtBook_Reviewed.xlsx'
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
ET.register_namespace('', NS)
ET.register_namespace('r', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships')
q = lambda tag: '{' + NS + '}' + tag
original_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
with ZipFile(SOURCE) as archive:
    parts = {item.filename: archive.read(item.filename) for item in archive.infolist()}
sheets = {i: ET.fromstring(parts[f'xl/worksheets/sheet{i}.xml']) for i in range(1, 8)}

# Extend existing body/header styles with wrapping; retain the original template palette.
styles = ET.fromstring(parts['xl/styles.xml'])
xfs = styles.find(q('cellXfs'))
def wrapped_style(base):
    xf = deepcopy(xfs[int(base)])
    alignment = xf.find(q('alignment'))
    if alignment is None:
        alignment = ET.SubElement(xf, q('alignment'))
    alignment.set('wrapText', '1')
    alignment.set('vertical', 'top')
    xf.set('applyAlignment', '1')
    index = len(xfs)
    xfs.append(xf)
    xfs.set('count', str(len(xfs)))
    return str(index)
BODY, HEADER = wrapped_style(20), wrapped_style(4)

def row(sheet, number, height=None):
    data = sheets[sheet].find(q('sheetData'))
    found = data.find(f"{q('row')}[@r='{number}']")
    if found is None:
        found = ET.SubElement(data, q('row'), {'r': str(number)})
    if height is not None:
        found.set('ht', str(height))
        found.set('customHeight', '1')
    return found

def setcell(sheet, address, value, style=None):
    number = int(re.search(r'\d+', address)[0])
    parent = row(sheet, number)
    c = parent.find(f"{q('c')}[@r='{address}']")
    if c is None:
        c = ET.SubElement(parent, q('c'), {'r': address, 's': BODY})
    for child in list(c):
        c.remove(child)
    if style is not None:
        c.set('s', style)
    if isinstance(value, (int, float)):
        c.attrib.pop('t', None)
        ET.SubElement(c, q('v')).text = str(value)
    else:
        c.set('t', 'inlineStr')
        t = ET.SubElement(ET.SubElement(c, q('is')), q('t'))
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        t.text = str(value)

def tablerow(sheet, number, values, height=72, header=False):
    for i, value in enumerate(values):
        setcell(sheet, f'{chr(65+i)}{number}', value, HEADER if header else BODY)
    row(sheet, number, height)

def merge(sheet, reference):
    parent = sheets[sheet].find(q('mergeCells'))
    ET.SubElement(parent, q('mergeCell'), {'ref': reference})
    parent.set('count', str(len(parent)))

def note(sheet, number, text, end='G', height=65):
    merge(sheet, f'A{number}:{end}{number}')
    setcell(sheet, f'A{number}', text, BODY)
    row(sheet, number, height)

def widths(sheet, values):
    cols = sheets[sheet].find(q('cols'))
    for child in list(cols):
        cols.remove(child)
    for i, width in enumerate(values, 1):
        ET.SubElement(cols, q('col'), {'min': str(i), 'max': str(i), 'width': str(width), 'customWidth': '1'})

def freeze(sheet, header):
    view = sheets[sheet].find(q('sheetViews')).find(q('sheetView'))
    for child in list(view):
        if child.tag in (q('pane'), q('selection')):
            view.remove(child)
    ET.SubElement(view, q('pane'), {'ySplit': str(header), 'topLeftCell': f'A{header+1}', 'activePane': 'bottomLeft', 'state': 'frozen'})
    ET.SubElement(view, q('selection'), {'pane': 'bottomLeft', 'activeCell': f'A{header+1}', 'sqref': f'A{header+1}'})

FEATURE = 'Pembatalan booking berbayar: panjang alasan refund (reason)'
BASIS = 'RQ-018 / FS-008 / TCond-061 / CI-039'
ACCEPT = ('Alasan diterima; booking menjadi cancelled; seluruh slot reservasi booking dilepas; '
          'tepat satu refund manual berstatus requested sebesar Rp200.000 tercatat, dengan alasan sesuai input; '
          'halaman Refund saya menampilkan pengajuan. Tidak menyatakan transfer dana selesai.')
def reject(cause):
    return (f'Pengajuan ditolak dengan validasi pada alasan refund: {cause}. '
            'Booking tetap confirmed/paid, reservasi tetap terisi, dan tidak ada refund baru. '
            'Tidak mewajibkan redaksi pesan tertentu.')

def data(length):
    return ('Batal' * ((length + 4)//5))[:length]

bva = [(f'TC-BVA-RF-{i:02}', boundary, length, data(length))
       for i, (boundary, length) in enumerate(zip(['Min','Min+','Nominal','Max-','Max'], [5,6,100,199,200]), 1)]
ep = [
    ('TC-EP-RF-01', 'P1 - Kosong', 'L = 0; field wajib tidak diisi', False, '', reject('alasan wajib diisi')),
    ('TC-EP-RF-02', 'P2 - Terlalu pendek', '1 <= L <= 4', False, data(4), reject('panjang minimal 5 karakter')),
    ('TC-EP-RF-03', 'P3 - Panjang valid', '5 <= L <= 200', True, data(100), ACCEPT),
    ('TC-EP-RF-04', 'P4 - Terlalu panjang', 'L >= 201', False, data(201), reject('panjang maksimal 200 karakter')),
]

note(1, 29, 'ISIAN PRE-LAB COURTBOOK | Fokus FS-008, field reason. 5 kasus BVA + 4 kasus EP = 9 ID kasus. '
     'Hasil aktual, status, tanggal/tester eksekusi, bukti, dan incident belum diisi karena belum dieksekusi. '
     'Sheet 05 memuat pemetaan rancangan awal. Sheet 06 tetap kosong.', 'H', 60)
note(1, 31, 'Pengembangan format: tabel penurunan BVA dan alasan pemilihan EP ditambahkan di bawah tabel utama; '
     'kolom K pada sheet 04 memuat langkah pengujian. Kolom asli template dipertahankan. '
     'Data BVA nominal dan EP valid sengaja sama namun ID berbeda untuk menunjukkan cakupan masing-masing teknik.', 'H', 60)
row(1, 3, 115)

for address, value in {
    'B4':'CourtBook', 'B5':'Teguh Setia | Kelas B', 'B6':'202310370311061',
    'B7':'Pre-Lab Modul 3 v1.1 (review) | 12 November 2026 | HEAD e045f9755b1f167c9aba2d5757402e73e87fef93; belum diuji',
}.items():
    setcell(2, address, value, BODY)
row(2, 7, 48)
tablerow(2, 11, [FEATURE, 1, 5, 4, BASIS], 80)
note(2, 21, 'TEST BASIS: Test Plan CourtBook v1.3 dan Test Design Specification dan TTM CourtBook v1.3 '
     '(23 Oktober 2026). Identitas dari dokumen tersebut. RQ-018 dan TCond-061: alasan wajib 5-200 karakter; '
     'setiap variasi memakai fixture baru. Kode saat persiapan: CustomerRefundRequest::rules, '
     'Customer\\RefundController::store, BookingService::cancel, Booking::canCancel.', 'F', 100)
note(2, 23, 'ATURAN INPUT: reason berupa teks wajib; L adalah panjang teks yang dikirim, dengan langkah 1 karakter. '
     'Data utama menggunakan huruf ASCII tanpa spasi awal/akhir untuk menghindari perubahan panjang saat trimming. '
     'Batas valid inklusif 5-200. Output: diterima dan dibatalkan/refund manual, atau ditolak tanpa mutasi.', 'F', 85)
note(2, 25, 'RUANG LINGKUP: hanya validasi panjang alasan dalam FS-008. Role, kepemilikan, status pembayaran, '
     'batas waktu 24 jam, dan slot dibuat valid sebagai prasyarat; bukan variabel BVA tambahan. '
     'Keempat partisi EP mencakup seluruh panjang L >= 0 untuk input teks. Missing field, whitespace-only, '
     'tipe nonteks, Unicode, pengujian waktu/ownership, dan fitur lain tidak termasuk set kasus awal ini.', 'F', 100)
note(2, 27, 'BASELINE: dokumen Modul 2 merujuk commit 39fb8ee + perubahan lokal 23 Oktober 2026; '
     'checkout saat persiapan Modul 3 adalah e045f9755b1f167c9aba2d5757402e73e87fef93. '
     'Pemeriksaan source menunjukkan aturan alasan tetap required/string/min:5/max:200. '
     'Versi runtime, kesiapan fixture, dan hasil eksekusi belum diverifikasi. Persetujuan asisten belum dinyatakan.', 'F', 100)

setcell(3, 'C6', 'Alasan refund berbayar', BODY)
setcell(3, 'E6', 'n = 1', BODY)
setcell(3, 'F6', '4n+1 = 5', BODY)
row(3, 6, 32)
for r, (case, boundary, length, literal) in enumerate(bva, 9):
    tablerow(3, r, [case, 'L = panjang reason', boundary, f'{length} karakter\n{literal}',
                   'Tidak ada field bebas lain. Gunakan fixture F-RF yang valid (sheet 04).', ACCEPT, ''], 125)
note(3, 16, 'PENURUNAN: satu field teks (reason), satu variabel terurut L, sehingga n=1. '
     'Min=5; Min+=6; Nominal=100; Max-=199; Max=200 karakter. Nominal dipilih sebagai nilai interior '
     'yang berbeda dari empat titik batas. BVA tradisional menguji nilai dalam rentang; 4 dan 201 diuji melalui EP.', height=75)
tablerow(3, 18, ['Kandidat mentah','Variabel','Titik batas','Panjang / nilai','Keputusan','ID final','Duplikat dari'], 36, True)
for r, (case, boundary, length, literal) in enumerate(bva, 19):
    tablerow(3, r, [f'RAW-RF-{r-18:02}', 'L(reason)', boundary, f'{length} karakter', 'Pertahankan', case, 'Tidak ada'], 35)
note(3, 25, 'VALIDASI JUMLAH: 5n = 5(1) = 5 kandidat. Duplikat nominal yang dihapus = n-1 = 0. '
     'Kandidat dihapus: tidak ada. Jumlah final = 5-0 = 5 = 4(1)+1. '
     'Semua lima input berbeda. Tidak perlu menciptakan duplikat ketika n=1.', height=65)

setcell(4, 'D6', 'Alasan refund berbayar | 4 partisi', BODY)
row(4, 6, 32)
for r, (case, partition, rule, valid, literal, expected) in enumerate(ep, 9):
    tablerow(4, r, [case, partition, rule, 'Valid' if valid else 'Invalid',
                   f'{len(literal)} karakter\n'+(literal if literal else '(kosong; jangan ketik tanda kutip)'), expected], 145)
tablerow(4, 16, ['Partisi','Perwakilan','Alasan masuk partisi','Input lain','Asumsi','Kasus terkait'], 38, True)
for r, (case, partition, rule, valid, literal, expected) in enumerate(ep, 17):
    why = ['L=0 melanggar aturan wajib.', 'L=4 berada di rentang 1-4 dan di bawah minimum 5.',
           'L=100 berada di rentang valid 5-200.', 'L=201 melebihi maksimum 200.'][r-17]
    tablerow(4, r, [partition, len(literal), why, 'Fixture F-RF valid; sesi dan CSRF sah.',
                   'Seluruh input valid; mewakili kelas pengajuan diterima.' if valid else
                   'Hanya reason invalid; tidak menggabungkan fault lain.', case], 65)
note(4, 22, 'CAKUPAN WEAK ROBUST: 1 partisi valid + 3 partisi invalid = 4 kasus untuk satu field reason. '
     'P1/P2/P3/P4 saling lepas untuk input teks: L=0, 1-4, 5-200, >=201. '
     'Jumlah ini berasal dari analisis, bukan rumus BVA. Kasus P3 dan BVA Nominal memakai data sama '
     'tetapi dipertahankan sebagai dua ID teknik, bukan dua partisi berbeda.', 'F', 85)
note(4, 24, 'KHUSUS P4: maxlength=200 pada HTML membatasi pengetikan biasa. Untuk menguji server dengan '
     '201 karakter, ubah hanya atribut maxlength field reason menjadi 201 melalui Inspect Element, '
     'lalu isi ulang 201 karakter dan submit form dengan sesi serta CSRF yang tetap sah. '
     'Jika atribut tidak bisa diubah, tandai Terblokir saat eksekusi; jangan mengganti dengan 200 karakter.', 'F', 100)

fixture = ('F-RF (siapkan ulang sebelum SETIAP kasus; belum dibuat/dieksekusi): login akun customer A, '
           'gunakan booking milik A berstatus confirmed dan payment_status=paid, lapangan tenis aktif, '
           'durasi 2 jam pada 10.00-12.00 WIB di D+3 (D=tanggal eksekusi WIB), '
           'tarif snapshot Rp100.000/jam, total=paid_amount=Rp200.000, balance_due_at masih di masa depan. '
           'Dua slot reservasi terisi oleh booking tersebut; belum ada refund untuk booking. '
           'Catat ID/kode aktual fixture saat eksekusi; jangan pakai ID buatan sebagai hasil. '
           'Buka detail booking > Ingin membatalkan dan mengajukan refund? > formulir Ajukan refund; '
           'sesi customer dan CSRF sah. '
           'Gunakan database uji terpisah dan fixture lokal yang sah, tanpa pembayaran eksternal. '
           'Kasus berikutnya wajib memakai booking baru/setara atau restore snapshot, karena kasus valid membatalkan booking.')
setcell(5, 'C6', fixture, BODY)
row(5, 6, 170)
setcell(5, 'K8', 'Langkah Pengujian', HEADER)
allcases = [(case, f'BVA / {boundary}', literal, ACCEPT) for case, boundary, length, literal in bva]
allcases += [(case, f'EP Weak Robust / {partition}', literal, expected) for case, partition, rule, valid, literal, expected in ep]
for r, (case, technique, literal, expected) in enumerate(allcases, 9):
    prefix = ('1. Siapkan fixture F-RF baru/setara dan catat kode booking.\n'
              '2. Buka detail booking milik A. Buka bagian "Ingin membatalkan dan mengajukan refund?" '
              'untuk menampilkan formulir Ajukan refund.\n')
    if len(literal) == 201:
        steps = (prefix + '3. Melalui Inspect Element, ubah hanya maxlength pada input reason dari 200 menjadi 201; '
                 'isi teks 201 karakter persis dari kolom Data Uji. Jangan mengubah sesi/CSRF/booking.\n')
    elif not literal:
        steps = prefix + '3. Kosongkan field alasan; kirim sebagai string kosong, bukan teks tanda kutip.\n'
    else:
        steps = prefix + f'3. Isi alasan dengan teks {len(literal)} karakter persis dari kolom Data Uji.\n'
    steps += ('4. Klik Ajukan refund & batalkan booking dan konfirmasi dialog.\n'
              '5. Bandingkan validasi/halaman hasil, status booking, slot, dan refund dengan expected result. '
              'Gunakan pemeriksaan database uji baca-saja untuk memastikan jumlah refund dan reservasi.\n'
              '6. Catat hasil aktual, status, tanggal/tester, bukti, serta incident bila ditemukan defect.')
    tablerow(5, r, [case, BASIS, technique,
                   'Fixture F-RF; '+f'L={len(literal)} karakter.\nreason = '+(literal if literal else '(string kosong)'),
                   expected, '', '', '', '', '', steps], 255)
note(5, 20, 'STATUS PRE-LAB: 9 ID kasus sudah dirancang, belum dieksekusi. '
     'Kolom F-J sengaja kosong. Nama perancang ada pada 01_Proyek; tanggal/tester eksekusi hanya diisi '
     'setelah pengujian. Bukti invalid perlu memperlihatkan input dan pesan; bukti valid perlu menunjukkan '
     'perubahan status, pelepasan slot, dan satu refund. Simpan kode fixture dan catatan verifikasi data '
     'di hasil aktual atau bukti. Baris tambahan di luar sembilan kasus bukan kasus yang belum selesai.', 'K', 80)

for r, (case, technique, literal, expected) in enumerate(allcases, 6):
    tablerow(6, r, ['RQ-018 / TCond-061', f'FS-008 / CI-039 / {technique}', case,
                   'Belum dieksekusi', '', 'Pemetaan desain awal; hanya validasi panjang alasan.'], 75)
note(6, 17, 'TTM MODUL 3: memperinci subset RQ-018 -> FS-008 -> TCond-061 -> CI-039 menjadi 9 ID kasus. '
     'Tidak mengklaim semua 21 requirement atau 61 kondisi Modul 2 telah diuji. '
     'Status diperbarui dari sheet 04 sesudah eksekusi; Incident ID hanya bila ada defect yang diamati.', 'F', 80)
note(7, 18, 'BELUM ADA EKSEKUSI: tabel incident tetap kosong. Ini bukan pernyataan bahwa aplikasi bebas defect. '
     'Isi hanya berdasarkan defect nyata setelah pengujian, dengan laporan terpisah mengikuti template Incident_Report.docx.', 'G', 65)

for sheet, values in {
    2:[34,18,14,22,58,12], 3:[24,22,24,40,38,66,36], 4:[24,28,32,15,44,68],
    5:[24,29,30,48,68,48,17,25,35,23,80], 6:[32,48,24,24,24,50], 7:[24,24,50,18,20,22,40],
}.items():
    widths(sheet, values)
for sheet, header, end, last in [(2,10,'E',29),(3,8,'G',25),(4,8,'F',24),(5,8,'K',20),(6,5,'F',17),(7,5,'G',18)]:
    freeze(sheet, header)
    row(sheet, header, 44)
    data_el = sheets[sheet].find(q('sheetData'))
    # Remove unused preformatted rows below actual content to keep scrolling/printing manageable.
    for item in list(data_el):
        if int(item.get('r')) > last:
            data_el.remove(item)
    page = sheets[sheet].find(q('pageSetup'))
    if page is not None:
        page.set('orientation', 'landscape')
        page.set('paperSize', '8')  # A3 for wide test-artifact tables.
        page.set('fitToWidth', '1')
        page.set('fitToHeight', '0')
    for c in data_el.findall('.//' + q('c')):
        if c.get('s') == '4':
            c.set('s', HEADER)

# Set workbook print ranges; Excel may recalculate these when users add execution rows.
workbook = ET.fromstring(parts['xl/workbook.xml'])
names = workbook.find(q('definedNames'))
if names is None:
    names = ET.Element(q('definedNames'))
    calc = workbook.find(q('calcPr'))
    workbook.insert(list(workbook).index(calc) if calc is not None else len(workbook), names)
for child in list(names):
    if child.get('name') in ('_xlnm.Print_Area','_xlnm.Print_Titles'):
        names.remove(child)
sheet_names = [s.get('name') for s in workbook.find(q('sheets'))]
for i, end, last, header in [(0,'H',31,0),(1,'F',29,10),(2,'G',25,8),(3,'F',24,8),(4,'K',20,8),(5,'F',17,5),(6,'G',18,5)]:
    ET.SubElement(names,q('definedName'),{'name':'_xlnm.Print_Area','localSheetId':str(i)}).text = f"'{sheet_names[i]}'!$A$1:${end}${last}"
    if header:
        ET.SubElement(names,q('definedName'),{'name':'_xlnm.Print_Titles','localSheetId':str(i)}).text = f"'{sheet_names[i]}'!${header}:${header}"

def col_index(address):
    value = 0
    for char in re.match('[A-Z]+',address)[0]:
        value = value*26 + ord(char)-64
    return value

for i, root in sheets.items():
    data_el = root.find(q('sheetData'))
    data_el[:] = sorted(data_el, key=lambda el:int(el.get('r')))
    for r in data_el:
        r[:] = sorted(r, key=lambda el:col_index(el.get('r')))
    parts[f'xl/worksheets/sheet{i}.xml'] = ET.tostring(root,encoding='utf-8',xml_declaration=True)
parts['xl/styles.xml'] = ET.tostring(styles,encoding='utf-8',xml_declaration=True)
parts['xl/workbook.xml'] = ET.tostring(workbook,encoding='utf-8',xml_declaration=True)
DEST.parent.mkdir(parents=True, exist_ok=True)
with ZipFile(DEST,'w',ZIP_DEFLATED) as archive:
    for name, contents in parts.items():
        archive.writestr(name,contents)

# Validate saved workbook content, ID links, input lengths, and blank execution cells.
def saved_value(root,address):
    c=root.find(f".//{q('c')}[@r='{address}']")
    if c is None:
        return ''
    return ''.join(t.text or '' for t in c.findall('.//'+q('t')))
with ZipFile(DEST) as archive:
    assert archive.testzip() is None
    for name in archive.namelist():
        if name.endswith('.xml'):
            ET.fromstring(archive.read(name))
    saved={i:ET.fromstring(archive.read(f'xl/worksheets/sheet{i}.xml')) for i in range(1,8)}
    design_ids={saved_value(saved[5],f'A{r}') for r in range(9,18)}
    technique_ids={saved_value(saved[3],f'A{r}') for r in range(9,14)} | {saved_value(saved[4],f'A{r}') for r in range(9,13)}
    trace_ids={saved_value(saved[6],f'C{r}') for r in range(6,15)}
    assert len(design_ids)==9 and design_ids==technique_ids==trace_ids
    assert len({literal for _,_,_,literal in bva})==5
    assert all(len(literal)==length for _,_,length,literal in bva)
    assert [len(item[4]) for item in ep]==[0,4,100,201]
    for r in range(9,18):
        for col in 'FGHIJ':
            assert saved_value(saved[5],f'{col}{r}')==''
    # No filled cell is hidden inside a merged range.
    for root in saved.values():
        for merged in root.findall(f"{q('mergeCells')}/{q('mergeCell')}"):
            start,end=merged.get('ref').split(':')
            for c in root.findall('.//'+q('c')):
                address=c.get('r')
                rr=int(re.search(r'\d+',address)[0])
                if int(re.search(r'\d+',start)[0]) <= rr <= int(re.search(r'\d+',end)[0]) and col_index(start)<=col_index(address)<=col_index(end) and address!=start:
                    assert not saved_value(root,address), (address,merged.get('ref'))
assert original_hash==hashlib.sha256(SOURCE.read_bytes()).hexdigest()
print(f'Created: {DEST}')
print('Verified: 7 sheets; 5 BVA + 4 EP; 9 matching design/traceability IDs; input lengths; blank execution; XML/ZIP integrity; original template unchanged.')
