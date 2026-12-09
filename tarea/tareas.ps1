# tareas.ps1
# Una tarea = un worktree = una rama = una conversación de Claude Code = una MR.
#
# Instalación: añade a $PROFILE (Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1)
#   . "C:\ruta\a\metodologia-tareas\tareas.ps1"
#
# Si el perfil no carga por política de ejecución:
#   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
#
# Ayuda: tarea ayuda

if ($PSScriptRoot) {
    $script:_TAREA_HOME = $PSScriptRoot
} elseif ($MyInvocation.MyCommand.Path) {
    $script:_TAREA_HOME = Split-Path $MyInvocation.MyCommand.Path -Parent
} else {
    Write-Warning "tareas.ps1: no se pudo determinar la ruta del script. Usa dot-sourcing: . `"ruta\tareas.ps1`""
    $script:_TAREA_HOME = ''
}

if (-not $env:TAREA_DIR)    { $env:TAREA_DIR    = '.worktrees' }
if (-not $env:TAREA_CLAUDE) { $env:TAREA_CLAUDE = 'claude' }
if (-not $env:TAREA_REMOTE) { $env:TAREA_REMOTE = 'gitlab' }

# ---------------------------------------------------------------------------
# Helpers privados
# ---------------------------------------------------------------------------

function _Tarea-Err {
    param([string]$Msg)
    Write-Host "tarea: $Msg" -ForegroundColor Red
}

function _Tarea-Root {
    $common = git rev-parse --path-format=absolute --git-common-dir 2>$null
    if ($LASTEXITCODE -ne 0) {
        _Tarea-Err "no estás dentro de un repositorio git"
        return $null
    }
    return (Split-Path -Parent $common) -replace '\\', '/'
}

function _Tarea-Base {
    param([string]$Root, [string]$BaseArg)
    if ($BaseArg) { return $BaseArg }
    $fromConfig = git -C $Root config --get 'tarea.base' 2>$null
    if ($LASTEXITCODE -eq 0 -and $fromConfig) { return $fromConfig }
    $fromRemote = git -C $Root symbolic-ref --quiet --short "refs/remotes/$env:TAREA_REMOTE/HEAD" 2>$null
    if ($LASTEXITCODE -eq 0 -and $fromRemote) { return $fromRemote -replace "^$env:TAREA_REMOTE/", '' }
    return 'main'
}

function _Tarea-Dir {
    param([string]$Root, [string]$Rama)
    return "$Root/$env:TAREA_DIR/$($Rama -replace '/', '-')"
}

function _Tarea-Ubicar {
    param([string]$Root, [string]$TareaName)
    if ($TareaName) {
        $dir = _Tarea-Dir $Root $TareaName
    } else {
        $current = (git rev-parse --show-toplevel 2>$null) -replace '\\', '/'
        if ($LASTEXITCODE -ne 0 -or $current -notlike "$Root/$env:TAREA_DIR/*") {
            _Tarea-Err "indica la tarea o ejecútalo dentro de su worktree"
            return $null
        }
        $dir = $current
    }
    if (-not (Test-Path $dir)) {
        _Tarea-Err "no existe la tarea en $dir"
        return $null
    }
    return $dir
}

function _Tarea-Excluir {
    param([string]$Root)
    $gitCommonDir = git -C $Root rev-parse --path-format=absolute --git-common-dir 2>$null
    $excludeFile  = Join-Path $gitCommonDir "info\exclude"
    $excludeDir   = Split-Path $excludeFile -Parent
    if (-not (Test-Path $excludeDir)) { New-Item -ItemType Directory -Force $excludeDir | Out-Null }
    foreach ($p in @("/$env:TAREA_DIR/", '/TASK.md')) {
        if (Test-Path $excludeFile) {
            if ((Get-Content $excludeFile -ErrorAction SilentlyContinue) -notcontains $p) {
                Add-Content $excludeFile $p -Encoding UTF8
            }
        } else {
            Set-Content $excludeFile $p -Encoding UTF8
        }
    }
}

function _Tarea-Copiar {
    param([string]$Root, [string]$Dir)
    $includeFile = "$Root/.worktreeinclude"
    $pats = if (Test-Path $includeFile) {
        Get-Content $includeFile |
            Where-Object { $_ -match '\S' -and $_ -notmatch '^\s*#' } |
            ForEach-Object { $_.Trim() }
    } else {
        @('.env', '.env.local')
    }
    foreach ($pat in $pats) {
        Get-Item "$Root/$pat" -ErrorAction SilentlyContinue | ForEach-Object {
            $rel  = ($_.FullName -replace '\\', '/') -replace [regex]::Escape("$Root/"), ''
            $dest = "$Dir/$rel"
            if (-not (Test-Path $dest)) {
                $destDir = Split-Path $dest -Parent
                if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Force $destDir | Out-Null }
                Copy-Item $_.FullName $dest -Recurse
                Write-Host "  copiado $rel"
            }
        }
    }
}

# bash de Git for Windows; el 'bash' del PATH de PowerShell suele ser el de WSL
function _Tarea-Bash {
    $gitExe = (Get-Command git -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
    if ($gitExe) {
        $dir = Split-Path $gitExe -Parent
        foreach ($i in 1..3) {
            $dir = Split-Path $dir -Parent
            if (-not $dir) { break }
            if (Test-Path "$dir\bin\bash.exe") { return "$dir\bin\bash.exe" }
        }
    }
    return 'bash'
}

# ---------------------------------------------------------------------------
# Comandos principales
# ---------------------------------------------------------------------------

function _Tarea-Nueva {
    param([string]$Rama, [string]$BaseArg)
    if (-not $Rama) { _Tarea-Err "uso: tarea nueva <rama> [rama-base]"; return }

    git check-ref-format --branch $Rama 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) { _Tarea-Err "nombre de rama inválido: $Rama"; return }

    $root = _Tarea-Root
    if (-not $root) { return }
    $base = _Tarea-Base $root $BaseArg
    $dir  = _Tarea-Dir $root $Rama

    if (Test-Path $dir) { _Tarea-Err "ya existe $dir → tarea abrir $Rama"; return }

    if (-not $script:_TAREA_HOME -or -not (Test-Path "$script:_TAREA_HOME/TASK.template.md")) {
        _Tarea-Err "no se encuentra TASK.template.md en '$script:_TAREA_HOME'. ¿Has cargado tareas.ps1 con dot-sourcing?"
        return
    }

    _Tarea-Excluir $root

    git -C $root fetch --quiet $env:TAREA_REMOTE 2>$null
    if ($LASTEXITCODE -ne 0) { Write-Host "tarea: aviso, no se pudo hacer fetch de $env:TAREA_REMOTE" -ForegroundColor Yellow }

    git -C $root show-ref --verify --quiet "refs/heads/$Rama" 2>$null
    if ($LASTEXITCODE -eq 0) {
        git -C $root worktree add $dir $Rama
    } else {
        git -C $root show-ref --verify --quiet "refs/remotes/$env:TAREA_REMOTE/$Rama" 2>$null
        if ($LASTEXITCODE -eq 0) {
            git -C $root worktree add --track -b $Rama $dir "$env:TAREA_REMOTE/$Rama"
        } else {
            $inicio = "$env:TAREA_REMOTE/$base"
            git -C $root rev-parse --verify --quiet $inicio 2>$null | Out-Null
            if ($LASTEXITCODE -ne 0) { $inicio = $base }
            git -C $root worktree add --no-track -b $Rama $dir $inicio
        }
    }
    if ($LASTEXITCODE -ne 0) { return }

    git -C $root config --get "branch.$Rama.tareaBase" 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) { git -C $root config "branch.$Rama.tareaBase" $base }

    _Tarea-Copiar $root $dir

    $setupScript = "$root/.tarea-setup.sh"
    if (Test-Path $setupScript) {
        Write-Host "Ejecutando .tarea-setup.sh..."
        Push-Location $dir
        & (_Tarea-Bash) $setupScript
        if ($LASTEXITCODE -ne 0) { Write-Host "tarea: aviso, .tarea-setup.sh falló" -ForegroundColor Yellow }
        Pop-Location
    }

    $template = Get-Content "$script:_TAREA_HOME/TASK.template.md" -Raw -Encoding UTF8
    $content  = $template `
        -replace '\{\{RAMA\}\}',  $Rama `
        -replace '\{\{BASE\}\}',  $base `
        -replace '\{\{FECHA\}\}', (Get-Date -Format 'yyyy-MM-dd')
    Set-Content "$dir/TASK.md" $content -Encoding UTF8 -NoNewline

    Write-Host "Tarea lista: $dir (rama $Rama, base $base)"
    Set-Location $dir
    & $env:TAREA_CLAUDE
}

function _Tarea-Abrir {
    param([string]$TareaName)
    $root = _Tarea-Root
    if (-not $root) { return }
    $dir = _Tarea-Ubicar $root $TareaName
    if (-not $dir) { return }
    Set-Location $dir
    & $env:TAREA_CLAUDE --continue
}

function _Tarea-Lista {
    $root = _Tarea-Root
    if (-not $root) { return }

    $worktreeBase = "$root/$env:TAREA_DIR"
    $items = @()
    if (Test-Path $worktreeBase) {
        $items = Get-ChildItem $worktreeBase -Directory | Where-Object {
            Test-Path (Join-Path $_.FullName '.git')
        } | ForEach-Object {
            $d    = $_.FullName -replace '\\', '/'
            $rama = git -C $d branch --show-current 2>$null

            $status  = git -C $d status --porcelain 2>$null
            $cambios = if ($status) { @($status).Count } else { 0 }

            $sync = 'sin push'
            git -C $d rev-parse --verify --quiet '@{u}' 2>$null | Out-Null
            if ($LASTEXITCODE -eq 0) {
                $counts = git -C $d rev-list --left-right --count '@{u}...HEAD' 2>$null
                if ($counts -match '(\d+)\s+(\d+)') { $sync = "+$($Matches[2])/-$($Matches[1])" }
            }

            $estado = ''
            $sesion = '-'
            if (Test-Path "$d/TASK.md") {
                $line = Get-Content "$d/TASK.md" -Encoding UTF8 |
                    Where-Object { $_ -match '^\- \*\*Estado:\*\*' } |
                    Select-Object -First 1
                if ($line) { $estado = $line -replace '^\- \*\*Estado:\*\* *', '' -replace ' *<!--.*', '' }

                $mtime = (Get-Item "$d/TASK.md").LastWriteTime
                $diff  = (Get-Date) - $mtime
                if     ($diff.TotalMinutes -lt 60) { $sesion = "hace $([int]$diff.TotalMinutes)min" }
                elseif ($diff.TotalHours   -lt 24) { $sesion = "hace $([int]$diff.TotalHours)h" }
                elseif ($diff.TotalDays    -lt 7)  { $sesion = "hace $([int]$diff.TotalDays)d" }
                else                               { $sesion = $mtime.ToString('yyyy-MM-dd') }
            }

            [PSCustomObject]@{ TAREA=$_.Name; RAMA=$rama; CAMBIOS=$cambios; PUSH=$sync; SESION=$sesion; ESTADO=$estado }
        }
    }

    if (-not $items) { Write-Host "No hay tareas abiertas."; return }

    $header = '{0,-30} {1,-34} {2,-8} {3,-10} {4,-15} {5}' -f 'TAREA', 'RAMA', 'CAMBIOS', 'PUSH', 'ÚLTIMA SESIÓN', 'ESTADO'
    Write-Host $header
    foreach ($item in $items) {
        '{0,-30} {1,-34} {2,-8} {3,-10} {4,-15} {5}' -f $item.TAREA, $item.RAMA, $item.CAMBIOS, $item.PUSH, $item.SESION, $item.ESTADO
    }
}

function _Tarea-Push {
    param([string]$TareaName)
    $root = _Tarea-Root
    if (-not $root) { return }
    $dir = _Tarea-Ubicar $root $TareaName
    if (-not $dir) { return }

    $rama = git -C $dir branch --show-current

    git -C $dir rev-parse --verify --quiet '@{u}' 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) {
        # Rama ya tiene upstream: push normal con guard
        $pending = git -C $dir rev-list --count '@{u}..HEAD' 2>$null
        if ([int]($pending -as [int]) -eq 0) {
            Write-Host "tarea: nada que subir — la rama ya está al día con $env:TAREA_REMOTE" -ForegroundColor Yellow
            return
        }
        $behind = git -C $dir rev-list --count 'HEAD..@{u}' 2>$null
        if ([int]($behind -as [int]) -gt 0) {
            # Local y remoto han divergido: lo normal es que `tarea sync` haya reescrito la rama con rebase.
            # Solo se fuerza si todo lo que hay en el remoto está ya en local (reescrito); si hay commits ajenos, se para.
            $ajenos = git -C $dir rev-list --count --cherry-pick --right-only 'HEAD...@{u}' 2>$null
            if ([int]($ajenos -as [int]) -gt 0) {
                _Tarea-Err "$env:TAREA_REMOTE tiene commits que no están en local; revísalos antes de subir: git log HEAD..@{u}"
                return
            }
            Write-Host "tarea: la rama se reescribió con rebase (tarea sync); subiendo con --force-with-lease" -ForegroundColor Yellow
            git -C $dir push --force-with-lease
        } else {
            git -C $dir push
        }
    } else {
        # Primer push: verificar que hay commits y crear la MR en draft
        $base = git -C $root config --get "branch.$rama.tareaBase" 2>$null
        if (-not $base) { $base = _Tarea-Base $root }

        git -C $root rev-parse --verify --quiet "$env:TAREA_REMOTE/$base" 2>$null | Out-Null
        if ($LASTEXITCODE -eq 0) {
            $pending = git -C $dir rev-list --count "$env:TAREA_REMOTE/$base..HEAD" 2>$null
            if ($LASTEXITCODE -eq 0 -and [int]($pending -as [int]) -eq 0) {
                _Tarea-Err "no hay commits respecto a $env:TAREA_REMOTE/$base — nada que subir"
                return
            }
        }

        # Captura la salida como texto (2>&1) para extraer la URL de la MR; un 2>archivo
        # en PowerShell 5.1 la guardaría como registros de error (NativeCommandError)
        $output = (git -C $dir push -u $env:TAREA_REMOTE $rama `
            -o merge_request.create `
            -o "merge_request.target=$base" `
            -o "merge_request.title=Draft: $rama" `
            -o merge_request.remove_source_branch `
            2>&1 | ForEach-Object { "$_" }) -join "`n"
        $pushOk = $LASTEXITCODE -eq 0

        if ($output) { Write-Host $output }

        if ($pushOk -and $output -match 'https://\S+/-/merge_requests/\d+') {
            $mrUrl    = $Matches[0]
            $taskFile = "$dir/TASK.md"
            if (Test-Path $taskFile) {
                $content = Get-Content $taskFile -Raw -Encoding UTF8
                $updated = $content -replace [regex]::Escape('<!-- enlaces de GitLab -->'), $mrUrl
                if ($updated -ne $content) {
                    Set-Content $taskFile $updated -Encoding UTF8 -NoNewline
                    Write-Host "MR registrada en TASK.md: $mrUrl" -ForegroundColor Green
                }
            }
        }
    }
}

function _Tarea-Sync {
    param([string]$TareaName)
    $root = _Tarea-Root
    if (-not $root) { return }
    $dir = _Tarea-Ubicar $root $TareaName
    if (-not $dir) { return }

    $rama = git -C $dir branch --show-current
    $base = git -C $root config --get "branch.$rama.tareaBase" 2>$null
    if (-not $base) { $base = _Tarea-Base $root }

    Write-Host "Actualizando $rama desde $env:TAREA_REMOTE/$base..."
    git -C $dir fetch $env:TAREA_REMOTE $base
    if ($LASTEXITCODE -ne 0) { return }
    git -C $dir rebase "$env:TAREA_REMOTE/$base"
}

function _Tarea-Cerrar {
    param([string]$TareaName)
    $root = _Tarea-Root
    if (-not $root) { return }
    $dir = _Tarea-Ubicar $root $TareaName
    if (-not $dir) { return }

    $rama = git -C $dir branch --show-current

    $uncommitted = git -C $dir status --porcelain 2>$null
    if ($uncommitted) {
        _Tarea-Err "hay cambios sin commitear en $dir"
        git -C $dir status --short
        return
    }

    git -C $dir rev-parse --verify --quiet '@{u}' 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) { _Tarea-Err "la rama $rama no tiene push → tarea push"; return }

    $pending = git -C $dir rev-list --count '@{u}..HEAD' 2>$null
    if ([int]($pending -as [int]) -ne 0) {
        _Tarea-Err "$pending commit(s) sin push → tarea push"
        return
    }

    $archivo = "$root/$env:TAREA_DIR/.archivo"
    if (-not (Test-Path $archivo)) { New-Item -ItemType Directory -Force $archivo | Out-Null }

    $taskFile = "$dir/TASK.md"
    if (Test-Path $taskFile) {
        $archiveName = "$(Split-Path $dir -Leaf)-$(Get-Date -Format 'yyyy-MM-dd').md"
        Copy-Item $taskFile "$archivo/$archiveName"
    }

    $currentNorm = (Get-Location).Path -replace '\\', '/'
    if ($currentNorm -like "$dir*") { Set-Location $root }

    git -C $root worktree remove --force $dir
    if ($LASTEXITCODE -ne 0) { return }
    git -C $root worktree prune

    Write-Host "Tarea cerrada. La rama $rama se conserva (su MR sigue en GitLab)."
    Write-Host "TASK.md archivado en $archivo/"
}

function _Tarea-Ayuda {
    Write-Host @'
tarea nueva  <rama> [base]  Crea worktree + rama desde origin/<base>, copia .env, genera TASK.md y abre Claude
tarea abrir  [tarea]        Entra en la tarea y retoma su conversación (claude --continue)
tarea lista                 Tareas abiertas: cambios, commits por subir/bajar y estado de TASK.md
tarea push   [tarea]        Push; el primero crea la MR en draft hacia la rama base
tarea sync   [tarea]        Actualiza la rama de la tarea con rebase desde origin/<base> (después, tarea push sube con --force-with-lease)
tarea cerrar [tarea]        Comprueba que todo está commiteado y subido, archiva TASK.md y borra el worktree

[tarea] = nombre de la rama o de la carpeta; si se omite, la del directorio actual.
Rama base por repo: git config tarea.base dev
'@
}

# ---------------------------------------------------------------------------
# Dispatcher público
# ---------------------------------------------------------------------------

# Sin param() declarado: así '-h' llega como argumento y no como nombre de parámetro
function tarea {
    $Cmd  = if ($args.Count -gt 0) { [string]$args[0] } else { '' }
    $Arg1 = if ($args.Count -gt 1) { [string]$args[1] } else { '' }
    $Arg2 = if ($args.Count -gt 2) { [string]$args[2] } else { '' }
    switch ($Cmd) {
        { $_ -in @('nueva',  'n') }           { _Tarea-Nueva  $Arg1 $Arg2 }
        { $_ -in @('abrir',  'a') }           { _Tarea-Abrir  $Arg1 }
        { $_ -in @('lista',  'l', '') }       { _Tarea-Lista }
        { $_ -in @('push',   'p') }           { _Tarea-Push   $Arg1 }
        { $_ -in @('sync',   's') }           { _Tarea-Sync   $Arg1 }
        { $_ -in @('cerrar', 'c') }           { _Tarea-Cerrar $Arg1 }
        { $_ -in @('ayuda',  '-h', '--help') } { _Tarea-Ayuda }
        default { _Tarea-Err "subcomando desconocido: $Cmd (tarea ayuda)" }
    }
}


