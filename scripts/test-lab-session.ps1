param([string]$XdebugPath)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$portablePhp = Join-Path $env:LOCALAPPDATA 'CourtBook/php84/php.exe'
$phpRunner = if (Test-Path -LiteralPath $portablePhp) { $portablePhp } else { (Get-Command php -ErrorAction Stop).Source }
$evidence = Join-Path $projectRoot 'docs/evidence/lab-session'
New-Item -ItemType Directory -Path $evidence -Force | Out-Null

$phpArguments = @('vendor/bin/phpunit', '-c', 'phpunit.lab.xml', '--testdox', '--colors=never', '--log-junit', 'docs/evidence/lab-session/phpunit.xml')
if ($XdebugPath) {
    $resolvedXdebug = (Resolve-Path -LiteralPath $XdebugPath).Path
    $phpArguments = @('-d', 'memory_limit=1G', '-d', "zend_extension=$resolvedXdebug", '-d', 'xdebug.mode=coverage', '-d', 'auto_prepend_file=scripts/lab-coverage-filter.php') + $phpArguments + @(
        '--path-coverage', '--coverage-html', 'docs/evidence/lab-session/coverage',
        '--coverage-clover', 'docs/evidence/lab-session/clover.xml',
        '--coverage-php', 'docs/evidence/lab-session/coverage.cov',
        '--coverage-text=docs/evidence/lab-session/coverage.txt'
    )
}

Push-Location $projectRoot
try {
    & $phpRunner @phpArguments 2>&1 | Tee-Object -FilePath (Join-Path $evidence 'test-output.txt')
    if ($LASTEXITCODE -ne 0) { throw "PHPUnit gagal dengan exit code $LASTEXITCODE" }
    if ($XdebugPath) {
        & $phpRunner scripts/lab-coverage-summary.php
        if ($LASTEXITCODE -ne 0) { throw 'Gagal menyusun ringkasan coverage.' }
    }
} finally {
    Pop-Location
}
