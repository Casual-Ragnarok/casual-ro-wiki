# Local Windows OCR for pages whose PDF text layer is missing or too short.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null = [Windows.Storage.Streams.IRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.SoftwareBitmap,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrResult,Windows.Foundation,ContentType=WindowsRuntime]
$null = [Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime]
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new("zh-Hans-CN"))
if (!$engine) {throw "Chinese OCR unavailable"}
$asTaskMethod = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.IsGenericMethod -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation' + [char]96 + '1' } | Select-Object -First 1
function Wait-PageOperation($Operation,[Type]$ResultType){
    $asTaskMethod.MakeGenericMethod($ResultType).Invoke($null,@($Operation)).GetAwaiter().GetResult()
}
$root = (Resolve-Path "$PSScriptRoot\..\..").Path
$entries = Get-Content -LiteralPath "$root\database\job-pdfs.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$output = [ordered]@{}
foreach ($doc in $entries) {
    foreach ($page in $doc.pages) {
        if ($page.text.Length -ge 22) {continue}
        $path = [IO.Path]::GetFullPath((Join-Path $root $page.image))
        $file = Wait-PageOperation ([Windows.Storage.StorageFile]::GetFileFromPathAsync($path)) ([Windows.Storage.StorageFile])
        $stream = Wait-PageOperation ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
        try {
            $decoder = Wait-PageOperation ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
            $bitmap = Wait-PageOperation ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
            try {
                $result = Wait-PageOperation ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
                $output[$page.image] = $result.Lines.Text -join [char]10
            } finally {$bitmap.Dispose()}
        } finally {$stream.Dispose()}
    }
}
[IO.File]::WriteAllText("$root\.deps\job-ocr.json",($output | ConvertTo-Json),[Text.UTF8Encoding]::new($false))
Write-Output $output.Count
