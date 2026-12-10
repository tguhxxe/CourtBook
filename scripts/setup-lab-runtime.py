"""Download a verified, workspace-local PHP runtime for the lab session."""
from pathlib import Path
from zipfile import ZipFile
from urllib.request import urlopen
import hashlib
import json

root = Path(__file__).resolve().parents[1]
runtime = root / 'output/lab-session/runtime'
runtime.mkdir(parents=True, exist_ok=True)
(runtime / '.gitignore').write_text('*\n!.gitignore\n')
def fetch(url):
    with urlopen(url, timeout=120) as response:
        return response.read()
manifest = json.loads(fetch('https://downloads.php.net/~windows/releases/releases.json'))
release = manifest['8.4']['nts-vs17-x64']['zip']
archive = runtime / release['path']
if not archive.exists():
    print('Downloading', release['path'], flush=True)
    archive.write_bytes(fetch('https://downloads.php.net/~windows/releases/' + release['path']))
assert hashlib.sha256(archive.read_bytes()).hexdigest() == release['sha256']
php = runtime / 'php84'
if not (php / 'php.exe').exists():
    with ZipFile(archive) as z:
        z.extractall(php)
ca = runtime / 'cacert.pem'
if not ca.exists():
    ca.write_bytes(fetch('https://curl.se/ca/cacert.pem'))
ini = '[PHP]\nextension_dir="'+str(php/'ext')+'"\n'
ini += '\n'.join('extension='+x for x in ['curl','fileinfo','mbstring','openssl','pdo_sqlite','sqlite3','zip'])
ini += '\ndate.timezone=Asia/Jakarta\nmemory_limit=512M\ncurl.cainfo="'+str(ca)+'"\nopenssl.cafile="'+str(ca)+'"\n'
(php/'php.ini').write_text(ini)
print('Verified PHP', manifest['8.4']['version'], 'at', php, flush=True)
