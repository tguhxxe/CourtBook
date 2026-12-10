$ErrorActionPreference = 'Stop'
$labRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $labRoot
$labRuntime = Join-Path $labRoot 'output\lab-session\runtime'
$labPhp = Join-Path $labRuntime 'php84\php.exe'
$labNode = 'C:\laragon\bin\nodejs\node-v22'
$env:PATH = "$labRuntime\php84;$labNode;C:\Program Files\Git\cmd;$env:PATH"
$env:COMPOSER_HOME = Join-Path $labRuntime 'composer-home'
$env:COMPOSER_CACHE_DIR = Join-Path $labRuntime 'composer-cache'
$env:npm_config_cache = Join-Path $labRuntime 'npm-cache'
& $labPhp 'C:\laragon\bin\composer\composer.phar' install --no-interaction --prefer-dist
if ($LASTEXITCODE -ne 0) { throw 'Composer install failed' }
& "$labNode\npm.cmd" ci --no-audit --no-fund
if ($LASTEXITCODE -ne 0) { throw 'npm ci failed' }
& "$labNode\npm.cmd" run build
if ($LASTEXITCODE -ne 0) { throw 'Asset build failed' }
