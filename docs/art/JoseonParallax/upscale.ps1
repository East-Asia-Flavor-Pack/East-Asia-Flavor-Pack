param([string[]]$Shots=@('03','04','05','06','07','08','09','10','11','12','13','14','16','18'))
$ErrorActionPreference="Stop"
Set-Location -LiteralPath $PSScriptRoot
$ffpath=Get-Command ffmpeg -ErrorAction SilentlyContinue
if($ffpath){$ff=$ffpath.Source}
else{$ff=python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"}
foreach($id in $Shots){
    $out=Join-Path $PSScriptRoot "textures\$id"
    New-Item -ItemType Directory -Path $out -Force | Out-Null
    foreach($layer in @('plate','actors','near')){
        $inputImage=Join-Path $PSScriptRoot "art\$id\$layer.png"
        $outputImage=Join-Path $out "$layer.png"
        if(!(Test-Path -LiteralPath $inputImage)){continue}
        if((Test-Path -LiteralPath $outputImage) -and ((Get-Item -LiteralPath $outputImage).LastWriteTime -gt (Get-Item -LiteralPath $inputImage).LastWriteTime)){continue}
        $filter=if($layer -eq 'plate'){'format=gbrp,scale=iw*2:ih*2:flags=lanczos,format=rgb24'}else{'format=gbrap,premultiply=inplace=1,scale=iw*2:ih*2:flags=lanczos,unpremultiply=inplace=1,format=rgba'}
        & $ff -hide_banner -loglevel error -y -i $inputImage -filter_threads 3 -vf $filter -frames:v 1 -update 1 $outputImage
        if($LASTEXITCODE -ne 0){throw "Cannot double resolution of $id $layer"}
        Write-Output "$id $layer x2"
    }
}
