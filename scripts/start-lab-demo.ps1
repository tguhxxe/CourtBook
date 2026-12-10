$ErrorActionPreference = 'Stop'
$labRoot = Split-Path -Parent $PSScriptRoot
$labOutput = Join-Path $labRoot 'output\lab-session'
$labMetadata = Get-Content -LiteralPath (Join-Path $labOutput 'environment.json') -Raw | ConvertFrom-Json
$labPhp = Join-Path $labOutput 'runtime\php84\php.exe'
$env:APP_ENV = 'local'
$env:APP_DEBUG = 'false'
$env:APP_URL = 'http://127.0.0.1:8013'
$labKeyBytes = New-Object byte[] 32
$labRng = [Security.Cryptography.RandomNumberGenerator]::Create()
$labRng.GetBytes($labKeyBytes)
$labRng.Dispose()
$env:APP_KEY = 'base64:' + [Convert]::ToBase64String($labKeyBytes)
$env:APP_LOCALE = 'id'
$env:APP_FALLBACK_LOCALE = 'id'
$env:DB_CONNECTION = 'sqlite'
$env:DB_DATABASE = Join-Path $labRoot $labMetadata.database
$env:SESSION_DRIVER = 'file'
$env:CACHE_STORE = 'file'
$env:MAIL_MAILER = 'log'
$env:QUEUE_CONNECTION = 'sync'
$env:MIDTRANS_SERVER_KEY = ''
$env:MIDTRANS_CLIENT_KEY = ''
$env:MIDTRANS_MERCHANT_ID = ''
$env:MIDTRANS_PUBLIC_URL = ''
Push-Location -LiteralPath $labRoot
try {
    foreach ($labCase in @('DEMO-BVA-01', 'DEMO-EP-04')) {
        $labFixture = & $labPhp 'scripts/lab-refund-fixture.php' $labCase
        if ($LASTEXITCODE -ne 0) { throw 'Gagal membuat fixture demo.' }
        $labBooking = $labFixture | ConvertFrom-Json
        Write-Host "$labCase | $($labBooking.code) | http://127.0.0.1:8013/bookings/$($labBooking.id)"
    }
    Write-Host 'Login akun demo Pelanggan dari README. Ctrl+C untuk menghentikan server.'
    Set-Location -LiteralPath (Join-Path $labRoot 'public')
    & $labPhp -S '127.0.0.1:8013' -t (Join-Path $labRoot 'public') (Join-Path $labRoot 'vendor\laravel\framework\src\Illuminate\Foundation\resources\server.php')
}
finally { Pop-Location }
