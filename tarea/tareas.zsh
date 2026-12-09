# tareas.zsh — Una tarea = un worktree = una rama = una conversación de Claude Code = una MR/PR.
#
# Instalación: añade a ~/.zshrc
#   source "$HOME/Documents/src/Metodologia_Trabajo/tarea/tareas.zsh"   (ajusta la ruta)
#
# Ayuda: tarea ayuda

typeset -g _TAREA_HOME=${${(%):-%x}:A:h}
: ${TAREA_DIR:=.worktrees}   # carpeta de los worktrees, relativa a la raíz del repo
: ${TAREA_CLAUDE:=claude}    # comando que lanza el agente en cada tarea

_tarea_err() { print -u2 -- "tarea: $*"; return 1 }

# Raíz del repositorio principal, aunque estemos dentro de un worktree
_tarea_root() {
  emulate -L zsh
  local common
  common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) \
    || { _tarea_err "no estás dentro de un repositorio git"; return 1 }
  print -r -- ${common:h}
}

# Rama base: argumento > git config tarea.base > origin/HEAD > main
_tarea_base() {
  emulate -L zsh
  local root=$1 base=$2
  [[ -n $base ]] || base=$(git -C $root config --get tarea.base)
  [[ -n $base ]] || base=$(git -C $root symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null)
  base=${base#origin/}
  print -r -- ${base:-main}
}

# Carpeta del worktree de una rama (feature/123-x -> .worktrees/feature-123-x)
_tarea_dir() { print -r -- "$1/$TAREA_DIR/${2//\//-}" }

# Worktree de la tarea indicada, o el del directorio actual si no se indica
_tarea_ubicar() {
  emulate -L zsh
  local root=$1 dir
  if [[ -n $2 ]]; then
    dir=$(_tarea_dir $root $2)
  else
    dir=$(git rev-parse --show-toplevel 2>/dev/null)
    [[ ${dir:A} == ${root:A}/$TAREA_DIR/* ]] \
      || { _tarea_err "indica la tarea o ejecútalo dentro de su worktree"; return 1 }
  fi
  [[ -d $dir ]] || { _tarea_err "no existe la tarea en $dir"; return 1 }
  print -r -- $dir
}

# Ignora los worktrees y TASK.md solo en local (.git/info/exclude), sin tocar .gitignore
_tarea_excluir() {
  emulate -L zsh
  local f p
  f=$(git -C $1 rev-parse --path-format=absolute --git-common-dir)/info/exclude
  mkdir -p ${f:h}
  for p in "/$TAREA_DIR/" "/TASK.md"; do
    grep -qxF -- $p $f 2>/dev/null || print -r -- $p >> $f
  done
}

# Copia al worktree los archivos ignorados por git que hacen falta (.env...).
# Lista en .worktreeinclude (un patrón por línea); por defecto .env y .env.local
_tarea_copiar() {
  emulate -L zsh -o extended_glob
  local root=$1 dir=$2 pat f rel
  local -a pats
  if [[ -f $root/.worktreeinclude ]]; then
    pats=(${(f)"$(<$root/.worktreeinclude)"})
  else
    pats=(.env .env.local)
  fi
  for pat in $pats; do
    pat=${${pat##[[:space:]]#}%%[[:space:]]#}
    [[ -z $pat || $pat == \#* ]] && continue
    for f in $root/${~pat}(N); do
      rel=${f#$root/}
      [[ -e $dir/$rel ]] && continue
      mkdir -p $dir/${rel:h} && cp -R $f $dir/$rel && print "  copiado $rel"
    done
  done
}

# Crea worktree, rama y TASK.md sin abrir Claude. Deja la carpeta en REPLY
_tarea_crear() {
  emulate -L zsh
  local rama=$1 root base dir inicio
  git check-ref-format --branch $rama >/dev/null || return 1
  root=$(_tarea_root) || return 1
  base=$(_tarea_base $root $2)
  dir=$(_tarea_dir $root $rama)
  [[ -e $dir ]] && { _tarea_err "ya existe $dir → tarea abrir $rama"; return 1 }

  _tarea_excluir $root
  git -C $root fetch --quiet origin 2>/dev/null || print -u2 "tarea: aviso, no se pudo hacer fetch de origin"

  if git -C $root show-ref --verify --quiet refs/heads/$rama; then
    git -C $root worktree add $dir $rama
  elif git -C $root show-ref --verify --quiet refs/remotes/origin/$rama; then
    git -C $root worktree add --track -b $rama $dir origin/$rama
  else
    inicio=origin/$base
    git -C $root rev-parse --verify --quiet $inicio >/dev/null || inicio=$base
    git -C $root worktree add --no-track -b $rama $dir $inicio
  fi || return 1

  git -C $root config --get branch.$rama.tareaBase >/dev/null \
    || git -C $root config branch.$rama.tareaBase $base
  _tarea_copiar $root $dir
  if [[ -x $root/.tarea-setup.sh ]]; then
    print "Ejecutando .tarea-setup.sh…"
    (cd $dir && $root/.tarea-setup.sh) || print -u2 "tarea: aviso, .tarea-setup.sh falló"
  fi
  sed -e "s|{{RAMA}}|$rama|g" -e "s|{{BASE}}|$base|g" -e "s|{{FECHA}}|$(date +%F)|g" \
    $_TAREA_HOME/TASK.template.md > $dir/TASK.md

  print "Tarea lista: $dir (rama $rama, base $base)"
  REPLY=$dir
}

_tarea_nueva() {
  emulate -L zsh
  [[ -n $1 ]] || { _tarea_err "uso: tarea nueva <rama> [rama-base]"; return 1 }
  _tarea_crear $1 $2 || return 1
  cd $REPLY && ${=TAREA_CLAUDE}
}

# Tarea delegada: Claude la lleva en segundo plano con la skill delegar (plan → código → juez → MR/PR draft)
_tarea_delegar() {
  emulate -L zsh
  local rama=$1 encargo=$2 dir
  [[ -n $rama && -n $encargo ]] \
    || { _tarea_err 'uso: tarea delegar <rama> "<objetivo>" | @archivo | S-n [rama-base]'; return 1 }
  if [[ $encargo == @* ]]; then
    [[ -f ${encargo#@} ]] || { _tarea_err "no existe el encargo ${encargo#@}"; return 1 }
    encargo=$(<${encargo#@})
  fi
  _tarea_crear $rama $3 || return 1
  dir=$REPLY
  if [[ $encargo == S-<-> ]]; then
    sed -i '' "s/^- \*\*Spec:\*\* —.*/- **Spec:** $encargo/" $dir/TASK.md
    encargo="Implementar la spec $encargo"
  fi
  # ENVIRON en lugar de -v: admite encargos de varias líneas
  TAREA_OBJ=$encargo awk '{ print } /^## Objetivo$/ { print ENVIRON["TAREA_OBJ"] }' $dir/TASK.md > $dir/TASK.md.tmp \
    && mv $dir/TASK.md.tmp $dir/TASK.md
  sed -i '' 's/^- \*\*Estado:\*\* en análisis/- **Estado:** delegada/' $dir/TASK.md
  (cd $dir && ${=TAREA_CLAUDE} --bg --name ${dir:t} --permission-mode auto "/delegar") || return 1
  print "Delegada en segundo plano. Seguimiento: claude agents · tarea lista · $dir/TASK.md"
}

_tarea_abrir() {
  emulate -L zsh
  local root dir
  root=$(_tarea_root) || return 1
  dir=$(_tarea_ubicar $root $1) || return 1
  cd $dir && ${=TAREA_CLAUDE} --continue
}

_tarea_lista() {
  emulate -L zsh
  local root d rama cambios sync estado sesion mtime now diff
  root=$(_tarea_root) || return 1
  printf '%-30s %-34s %-8s %-10s %-15s %s\n' TAREA RAMA CAMBIOS PUSH 'ÚLTIMA SESIÓN' ESTADO
  for d in $root/$TAREA_DIR/*(N/); do
    [[ -e $d/.git ]] || continue
    rama=$(git -C $d branch --show-current)
    cambios=$(git -C $d status --porcelain | wc -l | tr -d ' ')
    if git -C $d rev-parse --verify --quiet '@{u}' >/dev/null 2>&1; then
      sync=$(git -C $d rev-list --left-right --count '@{u}...HEAD' | awk '{print "+"$2"/-"$1}')
    else
      sync="sin push"
    fi
    estado=$(grep -m1 '^- \*\*Estado:\*\*' $d/TASK.md 2>/dev/null \
      | sed -e 's/^- \*\*Estado:\*\* *//' -e 's/ *<!--.*//')
    sesion='-'
    if [[ -f $d/TASK.md ]]; then
      mtime=$(stat -f %m $d/TASK.md 2>/dev/null)
      now=$(date +%s)
      diff=$(( now - mtime ))
      if   (( diff < 3600   )); then sesion="hace $(( diff / 60 ))min"
      elif (( diff < 86400  )); then sesion="hace $(( diff / 3600 ))h"
      elif (( diff < 604800 )); then sesion="hace $(( diff / 86400 ))d"
      else sesion=$(date -r $mtime +%Y-%m-%d 2>/dev/null)
      fi
    fi
    printf '%-30s %-34s %-8s %-10s %-15s %s\n' ${d:t} $rama $cambios $sync $sesion ${estado:--}
  done
}

# Plataforma del remoto origin: github | gitlab (por defecto, incluye GitLab autoalojado)
_tarea_forja() {
  case $(git -C $1 remote get-url origin 2>/dev/null) in
    *github.com[:/]*) print github ;;
    *)                print gitlab ;;
  esac
}

# Primer push en GitHub: sube la rama y abre la PR en draft con gh. Deja la URL en REPLY
_tarea_push_github() {
  emulate -L zsh
  local dir=$1 rama=$2 base=$3 cuerpo titulo
  command -v gh >/dev/null || { _tarea_err "falta gh (brew install gh && gh auth login)"; return 1 }
  git -C $dir push -u origin $rama || return 1
  # Título: asunto del primer commit de la rama (respeta convenciones tipo conventional commits
  # que algunos repos comprueban en CI); si no hay, el nombre de la rama
  titulo=$(git -C $dir log --reverse --format=%s "origin/$base..HEAD" 2>/dev/null | head -1)
  [[ -n $titulo ]] || titulo=$rama
  # Cuerpo de la PR: el Objetivo de TASK.md (TASK.md no se sube, se cita)
  cuerpo=$(awk '/^## Objetivo$/{f=1;next} /^## /{f=0} f && !/^<!--/' $dir/TASK.md 2>/dev/null)
  [[ -n ${cuerpo//[[:space:]]/} ]] || cuerpo="Tarea \`$rama\`."
  REPLY=$(cd $dir && gh pr create --draft --base $base --head $rama --title $titulo --body $cuerpo) || return 1
  print -r -- $REPLY
}

# Push de la tarea. El primer push crea la MR/PR en draft: GitLab con push options, GitHub con gh
_tarea_push() {
  emulate -L zsh
  local root dir rama base pending output mr_url
  root=$(_tarea_root) || return 1
  dir=$(_tarea_ubicar $root $1) || return 1
  rama=$(git -C $dir branch --show-current)

  if git -C $dir rev-parse --verify --quiet '@{u}' >/dev/null 2>&1; then
    pending=$(git -C $dir rev-list --count '@{u}..HEAD')
    (( pending == 0 )) && { print "tarea: nada que subir — la rama ya está al día con origin"; return 0 }
    if (( $(git -C $dir rev-list --count 'HEAD..@{u}') > 0 )); then
      # Local y origin han divergido: lo normal es que `tarea sync` haya reescrito la rama con rebase.
      # Solo se fuerza si todo lo que hay en origin está ya en local (reescrito); si hay commits ajenos, se para.
      if (( $(git -C $dir rev-list --count --cherry-pick --right-only 'HEAD...@{u}') > 0 )); then
        _tarea_err "origin tiene commits que no están en local; revísalos antes de subir: git log HEAD..@{u}"
        return 1
      fi
      print "tarea: la rama se reescribió con rebase (tarea sync); subiendo con --force-with-lease"
      git -C $dir push --force-with-lease
    else
      git -C $dir push
    fi
  else
    base=$(git -C $root config --get branch.$rama.tareaBase 2>/dev/null || _tarea_base $root)
    if git -C $root rev-parse --verify --quiet origin/$base >/dev/null 2>&1; then
      pending=$(git -C $dir rev-list --count "origin/$base..HEAD" 2>/dev/null)
      (( ${pending:-0} == 0 )) && { _tarea_err "no hay commits respecto a origin/$base — nada que subir"; return 1 }
    fi
    if [[ $(_tarea_forja $root) == github ]]; then
      _tarea_push_github $dir $rama $base || return 1
      mr_url=$REPLY
    else
      output=$(git -C $dir push -u origin $rama \
        -o merge_request.create \
        -o merge_request.target=$base \
        -o "merge_request.title=Draft: $rama" \
        -o merge_request.remove_source_branch 2>&1)
      print -r -- "$output"
      mr_url=$(print -r -- "$output" | grep -oE 'https://[^ ]+/-/merge_requests/[0-9]+' | head -1)
    fi
    if [[ -n $mr_url ]]; then
      sed -i.bak "s|<!-- enlaces de la MR o PR -->|$mr_url|" $dir/TASK.md && rm -f $dir/TASK.md.bak
      print "MR/PR registrada en TASK.md: $mr_url"
    fi
  fi
}

_tarea_sync() {
  emulate -L zsh
  local root dir rama base
  root=$(_tarea_root) || return 1
  dir=$(_tarea_ubicar $root $1) || return 1
  rama=$(git -C $dir branch --show-current)
  base=$(git -C $root config --get branch.$rama.tareaBase 2>/dev/null)
  [[ -n $base ]] || base=$(_tarea_base $root)
  print "Actualizando $rama desde origin/$base…"
  git -C $dir fetch origin $base || return 1
  git -C $dir rebase origin/$base
}

_tarea_cerrar() {
  emulate -L zsh
  local root dir rama pend archivo spec
  root=$(_tarea_root) || return 1
  dir=$(_tarea_ubicar $root $1) || return 1
  rama=$(git -C $dir branch --show-current)

  if [[ -n $(git -C $dir status --porcelain) ]]; then
    _tarea_err "hay cambios sin commitear en $dir"
    git -C $dir status --short
    return 1
  fi
  git -C $dir rev-parse --verify --quiet '@{u}' >/dev/null 2>&1 \
    || { _tarea_err "la rama $rama no tiene push → tarea push"; return 1 }
  pend=$(git -C $dir rev-list --count '@{u}..HEAD')
  (( pend == 0 )) || { _tarea_err "$pend commit(s) sin push → tarea push"; return 1 }

  # Si la tarea implementaba una spec, recordar su seguimiento (módulo spec-plan)
  [[ -f $dir/TASK.md ]] && spec=$(grep -oE '^- \*\*Spec:\*\* S-[0-9]+' $dir/TASK.md | grep -oE 'S-[0-9]+')

  archivo=$root/$TAREA_DIR/.archivo
  mkdir -p $archivo
  [[ -f $dir/TASK.md ]] && cp $dir/TASK.md $archivo/${dir:t}-$(date +%F).md
  [[ ${PWD:A} == ${dir:A}(|/*) ]] && cd $root
  git -C $root worktree remove --force $dir || return 1
  git -C $root worktree prune
  print "Tarea cerrada. La rama $rama se conserva (su MR/PR sigue abierta en el remoto)."
  print "TASK.md archivado en $archivo/"
  [[ -n $spec ]] && print "Spec $spec: cuando la MR/PR se mergee, revisa su estado en docs/tracking/SPECS.md (VERIFIED → cerrarla con spec-plan)."
  return 0
}

_tarea_ayuda() {
  cat <<'EOF'
tarea nueva  <rama> [base]  Crea worktree + rama desde origin/<base>, copia .env, genera TASK.md y abre Claude
tarea delegar <rama> "<objetivo>" | @archivo | S-n [base]
                            Crea la tarea y la deja a Claude en segundo plano: plan → código → juez → MR/PR draft
tarea abrir  [tarea]        Entra en la tarea y retoma su conversación (claude --continue)
tarea lista                 Tareas abiertas: cambios, commits por subir/bajar y estado de TASK.md
tarea push   [tarea]        Push; el primero crea la MR (GitLab) o PR (GitHub) en draft hacia la base
tarea sync   [tarea]        Actualiza la rama de la tarea con rebase desde origin/<base> (después, tarea push sube con --force-with-lease)
tarea cerrar [tarea]        Comprueba que todo está commiteado y subido, archiva TASK.md y borra el worktree

[tarea] = nombre de la rama o de la carpeta; si se omite, la del directorio actual.
Rama base por repo: git config tarea.base dev
EOF
}

tarea() {
  local cmd=$1
  (( $# )) && shift
  case $cmd in
    nueva|n)          _tarea_nueva "$@" ;;
    delegar|d)        _tarea_delegar "$@" ;;
    abrir|a)          _tarea_abrir "$@" ;;
    lista|l|'')       _tarea_lista ;;
    push|p)           _tarea_push "$@" ;;
    sync|s)           _tarea_sync "$@" ;;
    cerrar|c)         _tarea_cerrar "$@" ;;
    ayuda|-h|--help)  _tarea_ayuda ;;
    *)                _tarea_err "subcomando desconocido: $cmd (tarea ayuda)" ;;
  esac
}

