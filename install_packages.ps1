$ErrorActionPreference = "Continue"
Add-Type -AssemblyName System.IO.Compression.FileSystem

$root = "c:\Users\fozzthefozz\Desktop\school-examination-syste\school-examination-system\backend"
$sitePackages = "$root\venv\Lib\site-packages"
$tmpDir = $env:TEMP
$logFile = "$tmpDir\install_log3.txt"
"Starting..." | Out-File $logFile

function Write-Log($msg) {
    $ts = Get-Date -Format "HH:mm:ss"
    $line = "$ts $msg"
    Write-Host $line
    Add-Content -Path $logFile -Value $line
}

function Install-WheelFile($whlPath) {
    $zip = [System.IO.Compression.ZipFile]::OpenRead($whlPath)
    $count = 0
    foreach ($entry in $zip.Entries) {
        if ($entry.FullName.EndsWith("/")) { continue }
        $destPath = [System.IO.Path]::Combine($sitePackages, $entry.FullName.Replace("/", "\"))
        $destDir = [System.IO.Path]::GetDirectoryName($destPath)
        if (-not [System.IO.Directory]::Exists($destDir)) {
            New-Item -ItemType Directory -Path $destDir -Force | Out-Null
        }
        $stream = $entry.Open()
        $fs = [System.IO.File]::Create($destPath)
        $stream.CopyTo($fs)
        $fs.Dispose()
        $stream.Dispose()
        $count++
    }
    $zip.Dispose()
    return $count
}

function Download-And-Install($pkg, $url, $filename) {
    try {
        $dest = Join-Path $tmpDir $filename
        if (-not (Test-Path $dest)) {
            Write-Log "Downloading $filename..."
            Invoke-WebRequest -Uri $url -OutFile $dest -TimeoutSec 120 -UseBasicParsing | Out-Null
            Write-Log "Downloaded $filename ($((Get-Item $dest).Length) bytes)"
        } else {
            Write-Log "Cached: $filename"
        }
        $n = Install-WheelFile $dest
        Write-Log "INSTALLED $pkg ($n files)"
    } catch {
        Write-Log "FAILED $pkg : $($_.Exception.Message)"
    }
}

$pkgList = @(
    @{pkg="djangorestframework"; url="https://files.pythonhosted.org/packages/c4/dd/de5f4543765bec94e036a5e9593a42f8fa7efec8de78eb56b9ca834385f3/djangorestframework-3.18.3-py3-none-any.whl"; name="djangorestframework-3.18.3-py3-none-any.whl"},
    @{pkg="djangorestframework-simplejwt"; url="https://files.pythonhosted.org/packages/60/94/fdfb7b2f0b16cd3ed4d4171c55c1c07a2d1e3b106c5978c8ad0c15b4a48b/djangorestframework_simplejwt-5.5.1-py3-none-any.whl"; name="djangorestframework_simplejwt-5.5.1-py3-none-any.whl"},
    @{pkg="django-cors-headers"; url="https://files.pythonhosted.org/packages/30/d8/19ed1e47badf477d17fb177c1c19b5a21da0fd2d9f093f23be3fb86c5fab/django_cors_headers-4.9.0-py3-none-any.whl"; name="django_cors_headers-4.9.0-py3-none-any.whl"},
    @{pkg="drf-spectacular"; url="https://files.pythonhosted.org/packages/c3/56/74dd7b45bbde6d24494220b98d6961cb1200b63a1800332b430daa2c4551/drf_spectacular-0.30.0-py3-none-any.whl"; name="drf_spectacular-0.30.0-py3-none-any.whl"},
    @{pkg="django-filter"; url="https://files.pythonhosted.org/packages/4a/92/6b098caa5b980a9d13a8db4825b7670410fa572e9195e39648f7700f2a37/django_filter-26.2-py3-none-any.whl"; name="django_filter-26.2-py3-none-any.whl"},
    @{pkg="python-decouple"; url="https://files.pythonhosted.org/packages/a2/d4/9193206c4563ec771faf2ccf54815ca7918529fe81f6adb22ee6d0e06622/python_decouple-3.8-py3-none-any.whl"; name="python_decouple-3.8-py3-none-any.whl"},
    @{pkg="pytest"; url="https://files.pythonhosted.org/packages/51/39/1f5d8c8877a0fa327db959c19341d4be61660de1ab6b7391f9eb805bcd67/pytest-9.2.0-py3-none-any.whl"; name="pytest-9.2.0-py3-none-any.whl"},
    @{pkg="pytest-django"; url="https://files.pythonhosted.org/packages/9c/03/850bffad2b581c440ca51c039d74504d5a422c94bda0bdb8a8ba5068d48b/pytest_django-4.14.0-py3-none-any.whl"; name="pytest_django-4.14.0-py3-none-any.whl"},
    @{pkg="factory-boy"; url="https://files.pythonhosted.org/packages/27/8d/2bc5f5546ff2ccb3f7de06742853483ab75bf74f36a92254702f8baecc79/factory_boy-3.3.3-py2.py3-none-any.whl"; name="factory_boy-3.3.3-py2.py3-none-any.whl"},
    @{pkg="Faker"; url="https://files.pythonhosted.org/packages/ed/5f/9400d7011cb65f18de9fd74fe47596bf03a2b2a91e5df25f64d649b6960a/faker-40.83.0-py3-none-any.whl"; name="faker-40.83.0-py3-none-any.whl"},
    @{pkg="PyJWT"; url="https://files.pythonhosted.org/packages/50/ca/44de4e75f8aadc457f0634be3b542815078ded46dca30efb960edeecad6e/pyjwt-2.15.1-py3-none-any.whl"; name="pyjwt-2.15.1-py3-none-any.whl"},
    @{pkg="psycopg"; url="https://files.pythonhosted.org/packages/fb/b2/6d06a808607fd17bd53f2ea5af1f743b59ec798b3619d4fec29e6804f826/psycopg-3.3.11-py3-none-any.whl"; name="psycopg-3.3.11-py3-none-any.whl"},
    @{pkg="inflection"; url="https://files.pythonhosted.org/packages/32/9d/e074e9f1a0acd0804e3f9666d80bf981ff80bc7d91d6d83ca47f59747880/inflection-0.6.1-py3-none-any.whl"; name="inflection-0.6.1-py3-none-any.whl"},
    @{pkg="uritemplate"; url="https://files.pythonhosted.org/packages/a9/99/3ae339466c9183ea5b8ae87b34c0b897eda475d2aec2307cae60e5cd4f29/uritemplate-4.2.0-py3-none-any.whl"; name="uritemplate-4.2.0-py3-none-any.whl"},
    @{pkg="pluggy"; url="https://files.pythonhosted.org/packages/40/9e/2b38731e0fc536806f16490e1a12d7f0dc2a1235aa8cc07bcc75416a7daa/pluggy-1.7.0-py3-none-any.whl"; name="pluggy-1.7.0-py3-none-any.whl"},
    @{pkg="iniconfig"; url="https://files.pythonhosted.org/packages/56/43/4ca9e49d27a1fcf6bece6f6aec0ea46bb9112489b93d4b688fb415457bdb/iniconfig-2.3.1-py3-none-any.whl"; name="iniconfig-2.3.1-py3-none-any.whl"},
    @{pkg="packaging"; url="https://files.pythonhosted.org/packages/ba/7b/5504f91c9c2733f693d7759e50ede5d27119d4da7e5836c46d3b5ff81d56/packaging-26.4-py3-none-any.whl"; name="packaging-26.4-py3-none-any.whl"},
    @{pkg="pyyaml"; url="https://files.pythonhosted.org/packages/03/5e/5d53fea63184b75c8feac06df4c6ac13b63df5210fbcd1dbc73a99e4e726/pyyaml-6.0.5-cp313-cp313-win_amd64.whl"; name="pyyaml-6.0.5-cp313-cp313-win_amd64.whl"},
    @{pkg="python-dateutil"; url="https://files.pythonhosted.org/packages/2f/a9/52b89563d154433d79b51ed1eb4842bf7334cb2696891a7fe135618853d7/python_dateutil-4.0.0-py3-none-any.whl"; name="python_dateutil-4.0.0-py3-none-any.whl"},
    @{pkg="six"; url="https://files.pythonhosted.org/packages/b7/ce/149a00dd41f10bc29e5921b496af8b574d8413afcd5e30dfa0ed46c2cc5e/six-1.17.0-py2.py3-none-any.whl"; name="six-1.17.0-py2.py3-none-any.whl"},
    @{pkg="typing_extensions"; url="https://files.pythonhosted.org/packages/49/d3/b8441a820a491ddfc024b0b0cf0393375b75ea13866d9c66727e54c2fc80/typing_extensions-4.16.0-py3-none-any.whl"; name="typing_extensions-4.16.0-py3-none-any.whl"},
    @{pkg="attrs"; url="https://files.pythonhosted.org/packages/64/b4/17d4b0b2a2dc85a6df63d1157e028ed19f90d4cd97c36717afef2bc2f395/attrs-26.1.0-py3-none-any.whl"; name="attrs-26.1.0-py3-none-any.whl"},
    @{pkg="tomli"; url="https://files.pythonhosted.org/packages/60/3f/3e3f8fd0919249b0200c80fbc4f9a1e70be19f9883da71dfb7f8b9ab8aca/tomli-2.5.0-py3-none-any.whl"; name="tomli-2.5.0-py3-none-any.whl"}
)

foreach ($item in $pkgList) {
    Download-And-Install $item.pkg $item.url $item.name
}

Write-Log "=== ALL DONE ==="
Write-Host ""
Write-Host "Packages installed:"
Get-ChildItem $sitePackages -Directory | Select-Object -ExpandProperty Name | Where-Object { $_ -notlike "*.dist-info" -and $_ -notlike "__pycache__" } | Sort-Object
