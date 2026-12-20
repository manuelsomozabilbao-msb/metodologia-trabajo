#!/usr/bin/env python3
"""Guardia de delegar: hook PreToolUse del plugin `metodologia`.

Solo actúa en sesiones delegadas: las que tienen la marca `metodologia-delegada` en su
carpeta de git (la crea la skill delegar en su §0, con la rama base dentro). Sin marca, deja
pasar todo: no molesta cuando trabajo yo con Claude.

En una sesión delegada bloquea, antes de que ocurra:
- cambiar una spec o un plan (`docs/specs/`) fuera de su sección *Verification*;
- tocar CI, configuración de Claude o `REVIEW.md` (del repo y de `~/.claude`);
- borrar o cambiar la marca;
- push a la rama base o a main/master, push forzado (salvo --force-with-lease), borrar ramas
  protegidas;
- mergear PRs/MRs;
- cambiar el entorno de la nube (herramientas de entorno).

Bloquear = salir con código 2 y el motivo en stderr: Claude Code no ejecuta la herramienta y
le pasa el motivo al agente. Lo de Bash es de mejor esfuerzo (no es un parser de shell).
"""

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

MARCA = "metodologia-delegada"
SIEMPRE_PROTEGIDAS = {"main", "master"}
# Rutas del repo que una delegación no toca (configuración, CI y verificación).
RUTAS_REPO = (".github/workflows/", ".gitlab-ci.yml", ".claude/", "REVIEW.md")
# Rutas de ~/.claude que son configuración (no la memoria ni los proyectos).
RUTAS_HOME = ("settings.json", "settings.local.json", "CLAUDE.md", "plugins/", "skills/",
              "agents/", "hooks/")
SECCION_LIBRE = "verification"
HERRAMIENTAS_FICHERO = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
ENTORNO = re.compile(r"^mcp__.+__(update_environment|create_environment|switch_environment)$")
ESCRITURA_SHELL = re.compile(
    r"(>|\btee\b|\bsed\s+-i|\bperl\s+-i|\brm\b|\bmv\b|\bcp\b|\btruncate\b|\bln\b|\bchmod\b|"
    r"\bgit\s+(rm|mv|checkout|restore|apply)\b|\bpython3?\b|\bnode\b|\bdd\b|\binstall\b)"
)
SEPARADORES = re.compile(r"&&|\|\||;|\||\n")


class Bloqueo(Exception):
    pass


def _git(cwd, *args):
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def _marca(cwd):
    git_dir = _git(cwd, "rev-parse", "--absolute-git-dir")
    if not git_dir:
        return None, None
    p = Path(git_dir) / MARCA
    return (p, Path(git_dir)) if p.is_file() else (None, Path(git_dir))


def _protegidas(marca: Path):
    ramas = set(SIEMPRE_PROTEGIDAS)
    for linea in marca.read_text(encoding="utf-8").splitlines():
        if linea.startswith("base="):
            ramas.add(linea.split("=", 1)[1].strip())
    ramas.discard("")
    return ramas


# --- ficheros -------------------------------------------------------------------------

def _sin_seccion_libre(texto: str) -> str:
    """El documento sin su sección *Verification* (lo único que la delegación puede tocar)."""
    fuera, saltando = [], False
    for linea in texto.splitlines():
        if linea.startswith("## "):
            saltando = linea[3:].strip().lower() == SECCION_LIBRE
        if not saltando:
            fuera.append(linea.rstrip())
    return "\n".join(fuera).strip()


def _contenido_nuevo(herramienta, entrada, actual):
    if herramienta == "Write":
        return entrada.get("content", "")
    if herramienta == "Edit":
        cambios = [entrada]
    elif herramienta == "MultiEdit":
        cambios = entrada.get("edits", [])
    else:
        return None  # NotebookEdit en una spec: no aplica
    texto = actual
    for c in cambios:
        viejo, nuevo = c.get("old_string", ""), c.get("new_string", "")
        texto = texto.replace(viejo, nuevo) if c.get("replace_all") else texto.replace(viejo, nuevo, 1)
    return texto


def _revisa_fichero(herramienta, entrada, cwd, git_dir):
    ruta = entrada.get("file_path") or entrada.get("notebook_path")
    if not ruta:
        return
    p = Path(ruta)
    p = (Path(cwd) / p) if not p.is_absolute() else p
    p = p.resolve()

    if git_dir and (p == git_dir / MARCA or git_dir in p.parents):
        raise Bloqueo(f"no se toca la carpeta de git ni la marca de delegación ({p})")

    home_claude = (Path.home() / ".claude").resolve()
    if home_claude in p.parents:
        rel = p.relative_to(home_claude).as_posix()
        if rel.startswith(RUTAS_HOME):
            raise Bloqueo(f"no se toca la configuración de Claude Code (~/.claude/{rel})")
        return

    raiz = _git(cwd, "rev-parse", "--show-toplevel")
    if not raiz or Path(raiz).resolve() not in p.parents:
        return
    rel = p.relative_to(Path(raiz).resolve()).as_posix()

    if rel.startswith(RUTAS_REPO):
        raise Bloqueo(f"una delegación no toca CI, configuración de Claude ni REVIEW.md ({rel})")

    if rel.startswith("docs/specs/") and rel.endswith(".md") and p.is_file():
        actual = p.read_text(encoding="utf-8")
        nuevo = _contenido_nuevo(herramienta, entrada, actual)
        if nuevo is not None and _sin_seccion_libre(nuevo) != _sin_seccion_libre(actual):
            raise Bloqueo(
                f"de una spec o un plan solo se rellena su sección Verification ({rel}); "
                "los criterios, el alcance y lo demás no son tuyos"
            )


# --- shell ----------------------------------------------------------------------------

def _palabras(trozo):
    try:
        return shlex.split(trozo)
    except ValueError:
        return trozo.split()


def _revisa_push(palabras, protegidas, cwd):
    i = palabras.index("push")
    args = palabras[i + 1:]
    opciones = [a for a in args if a.startswith("-")]
    posicionales = [a for a in args if not a.startswith("-")]
    if any(o in ("--force", "-f") or (o.startswith("-") and not o.startswith("--") and "f" in o)
           for o in opciones):
        raise Bloqueo("push forzado (solo se permite --force-with-lease sobre tu rama)")
    if "--mirror" in opciones or "--all" in opciones:
        raise Bloqueo("push de todas las ramas")
    borrar = "--delete" in opciones or "-d" in opciones
    refspecs = posicionales[1:]  # el primero es el remoto
    for r in refspecs:
        if r.startswith("+"):
            raise Bloqueo(f"push forzado con '+' ({r})")
        destino = r.split(":", 1)[1] if ":" in r else r
        destino = destino.removeprefix("refs/heads/")
        if destino == "HEAD":
            destino = _git(cwd, "branch", "--show-current")
        if destino in protegidas:
            accion = "borrar" if (borrar or r.startswith(":")) else "push a"
            raise Bloqueo(f"{accion} la rama protegida '{destino}'")
    if not refspecs and not borrar:
        actual = _git(cwd, "branch", "--show-current")
        if actual in protegidas:
            raise Bloqueo(f"push estando en la rama protegida '{actual}'")


def _revisa_bash(comando, protegidas, cwd):
    for trozo in SEPARADORES.split(comando):
        palabras = _palabras(trozo.strip())
        if not palabras:
            continue
        if "git" in palabras and "push" in palabras[palabras.index("git"):]:
            _revisa_push(palabras[palabras.index("git"):], protegidas, cwd)
        if palabras[:3] == ["gh", "pr", "merge"] or palabras[:3] == ["glab", "mr", "merge"]:
            raise Bloqueo("mergear es siempre del usuario")
        if palabras[:2] == ["gh", "api"] and re.search(r"/pulls/\d+/merge\b", trozo):
            raise Bloqueo("mergear es siempre del usuario")
    if MARCA in comando and ESCRITURA_SHELL.search(comando):
        raise Bloqueo("no se borra ni se cambia la marca de delegación")
    for ruta in RUTAS_REPO:
        if ruta in comando and ESCRITURA_SHELL.search(comando):
            raise Bloqueo(f"una delegación no toca CI, configuración de Claude ni REVIEW.md ({ruta})")


# --- entrada --------------------------------------------------------------------------

def revisa(evento: dict):
    """Lanza Bloqueo si la herramienta no se puede usar en esta sesión delegada."""
    cwd = evento.get("cwd") or "."
    marca, git_dir = _marca(cwd)
    if marca is None:
        return  # no es una sesión delegada
    herramienta = evento.get("tool_name", "")
    entrada = evento.get("tool_input") or {}
    protegidas = _protegidas(marca)

    if ENTORNO.match(herramienta):
        raise Bloqueo("el entorno de la nube no se cambia en una delegación: lo arregla el usuario")
    if herramienta in HERRAMIENTAS_FICHERO:
        _revisa_fichero(herramienta, entrada, cwd, git_dir)
    elif herramienta == "Bash":
        _revisa_bash(entrada.get("command", ""), protegidas, cwd)


def main():
    try:
        evento = json.load(sys.stdin)
    except Exception:
        return 0  # sin entrada legible no sabemos si es delegada: no estorbar
    try:
        revisa(evento)
    except Bloqueo as b:
        print(f"Bloqueado por la guardia de delegar: {b}. Si de verdad hace falta, bloquea "
              "(§8 de delegar) y pregúntaselo al usuario.", file=sys.stderr)
        return 2
    except Exception as e:  # fallo de la guardia en una sesión delegada: mejor parar
        print(f"La guardia de delegar ha fallado ({e!r}); no se ejecuta la herramienta. "
              "Bloquea (§8) y avisa al usuario.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
