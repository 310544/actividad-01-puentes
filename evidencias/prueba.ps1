# Ejecuta UNA de las 6 pruebas de la actividad, para capturar la pantalla de cada una.
#
#   .\evidencias\prueba.ps1 1      (crear parcela valida)
#   .\evidencias\prueba.ps1 2      (validaciones)
#   .\evidencias\prueba.ps1 3      (busqueda)
#   .\evidencias\prueba.ps1 4      (ordenamiento)
#   .\evidencias\prueba.ps1 5      (endpoint personalizado)
#   .\evidencias\prueba.ps1 6      (actualizacion parcial)
#
# Requiere el servidor corriendo:  python manage.py runserver

param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('1', '2', '3', '4', '5', '6')]
    [string]$Numero
)

$API = 'http://127.0.0.1:8000/api/parcelas'
$cuerpos = Join-Path $PSScriptRoot 'cuerpos'

function Escribir-Titulo($texto) {
    Write-Host ''
    Write-Host ('=' * 78) -ForegroundColor DarkCyan
    Write-Host "  $texto" -ForegroundColor Cyan
    Write-Host ('=' * 78) -ForegroundColor DarkCyan
}

function Mostrar-Cuerpo($archivo) {
    Write-Host 'BODY ENVIADO:' -ForegroundColor Yellow
    Get-Content $archivo -Raw | Write-Host
}

switch ($Numero) {
    '1' {
        Escribir-Titulo 'PRUEBA 1 - Crear una parcela valida (se espera HTTP 201 Created)'
        Write-Host "POST $API/" -ForegroundColor Green
        Mostrar-Cuerpo (Join-Path $cuerpos 'prueba_01.json')
        Write-Host 'RESPUESTA:' -ForegroundColor Yellow
        curl.exe -s -i -X POST "$API/" -H 'Content-Type: application/json' -d ('@' + (Join-Path $cuerpos 'prueba_01.json'))
    }
    '2' {
        Escribir-Titulo 'PRUEBA 2 - Validaciones de dominio (se espera HTTP 400 Bad Request)'
        Write-Host "POST $API/" -ForegroundColor Green
        Write-Host 'Viola 4 reglas: codigo mal formado, 0.10 ha, 50 plantas/ha y siembra a 98 dias.' -ForegroundColor DarkGray
        Mostrar-Cuerpo (Join-Path $cuerpos 'prueba_02.json')
        Write-Host 'RESPUESTA:' -ForegroundColor Yellow
        curl.exe -s -i -X POST "$API/" -H 'Content-Type: application/json' -d ('@' + (Join-Path $cuerpos 'prueba_02.json'))
    }
    '3' {
        Escribir-Titulo 'PRUEBA 3 - Busqueda por texto (se espera HTTP 200 con 2 resultados)'
        Write-Host "GET $API/?search=esperanza" -ForegroundColor Green
        Write-Host 'RESPUESTA:' -ForegroundColor Yellow
        curl.exe -s -i "$API/?search=esperanza"
    }
    '4' {
        Escribir-Titulo 'PRUEBA 4 - Ordenamiento por area descendente (se espera HTTP 200)'
        Write-Host "GET $API/?ordering=-area_hectareas" -ForegroundColor Green
        Write-Host 'RESPUESTA:' -ForegroundColor Yellow
        curl.exe -s -i "$API/?ordering=-area_hectareas"
    }
    '5' {
        Escribir-Titulo 'PRUEBA 5 - Endpoint personalizado: parcelas listas para cosecha (HTTP 200)'
        Write-Host "GET $API/listas_para_cosecha/" -ForegroundColor Green
        Write-Host 'RESPUESTA:' -ForegroundColor Yellow
        curl.exe -s -i "$API/listas_para_cosecha/"
    }
    '6' {
        Escribir-Titulo 'PRUEBA 6 - Actualizacion parcial de un campo (se espera HTTP 200 OK)'
        Write-Host "PATCH $API/2/" -ForegroundColor Green
        Mostrar-Cuerpo (Join-Path $cuerpos 'prueba_06.json')
        Write-Host 'RESPUESTA:' -ForegroundColor Yellow
        curl.exe -s -i -X PATCH "$API/2/" -H 'Content-Type: application/json' -d ('@' + (Join-Path $cuerpos 'prueba_06.json'))
    }
}

Write-Host ''
