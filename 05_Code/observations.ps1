# PowerShell 7
$ErrorActionPreference = 'Stop'
$folder = Join-Path $PSScriptRoot '../cache/observations'
New-Item -ItemType Directory -Force $folder | Out-Null
Invoke-WebRequest https://roman-docs.stsci.edu/files/278176851/278176859/1/1796739026385/visits_L.csv -OutFile "$folder/roman.csv"
Invoke-WebRequest https://api.lsst.fink-portal.org/api/v1/sources -Method Post -ContentType application/json -Body '{"diaObjectId":"313761043604045880","output-format":"json"}' -OutFile "$folder/rubin.json"
1..24 | ForEach-Object -Parallel {
    $id = "r01055_p_v0100100100{0:D1}{1:D3}_249p38x38y28_f146_cat.parquet" -f (4 + [int][math]::Floor(($_-1)/12)), (1+(($_-1)%12))
    $path = Join-Path $using:folder $id
    if (!(Test-Path $path)) {
        Invoke-WebRequest "https://mast.stsci.edu/search/roman/api/v0.1/retrieve_product?product_name=$id" -OutFile $path -TimeoutSec 90 -MaximumRetryCount 2 -RetryIntervalSec 5
    }
} -ThrottleLimit 3
