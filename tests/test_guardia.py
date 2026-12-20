"""Tests de hooks/guardia.py: qué bloquea y qué deja pasar en una sesión delegada."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

GUARDIA = Path(__file__).resolve().parent.parent / "hooks" / "guardia.py"

SPEC = """# S-1 — Algo

## Goal

Que funcione.

## Out of scope

- Nada más.

## Acceptance criteria

| # | Criterion | Checked by |
|---|---|---|
| AC-1 | Hace X | `make x` |

## Verification

- AC-1 — …
"""


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "proyecto"
    r.mkdir()
    _git(r, "init", "-q", "-b", "main")
    _git(r, "config", "user.email", "t@t")
    _git(r, "config", "user.name", "t")
    (r / "docs/specs").mkdir(parents=True)
    (r / "docs/specs/S-1-algo.md").write_text(SPEC, encoding="utf-8")
    (r / "src").mkdir()
    (r / "src/app.py").write_text("print(1)\n", encoding="utf-8")
    _git(r, "add", "-A")
    _git(r, "commit", "-q", "-m", "inicio")
    _git(r, "checkout", "-q", "-b", "delegada/algo")
    return r


def _delegada(repo, base="main"):
    git_dir = subprocess.run(["git", "-C", str(repo), "rev-parse", "--absolute-git-dir"],
                             capture_output=True, text=True, check=True).stdout.strip()
    (Path(git_dir) / "metodologia-delegada").write_text(f"base={base}\n", encoding="utf-8")


def _corre(repo, herramienta, entrada):
    evento = {"hook_event_name": "PreToolUse", "cwd": str(repo), "tool_name": herramienta,
              "tool_input": entrada}
    r = subprocess.run([sys.executable, str(GUARDIA)], input=json.dumps(evento),
                       capture_output=True, text=True)
    return r.returncode, r.stderr


def _bloquea(repo, herramienta, entrada):
    codigo, err = _corre(repo, herramienta, entrada)
    assert codigo == 2, f"debía bloquear y salió {codigo}: {err}"
    assert "Bloqueado por la guardia" in err


def _deja(repo, herramienta, entrada):
    codigo, err = _corre(repo, herramienta, entrada)
    assert codigo == 0, f"debía dejar pasar y salió {codigo}: {err}"


# --- sin marca: no estorba -------------------------------------------------------------

def test_sin_marca_deja_todo(repo):
    _deja(repo, "Bash", {"command": "git push --force origin main"})
    _deja(repo, "Write", {"file_path": str(repo / ".github/workflows/ci.yml"), "content": "x"})
    _deja(repo, "Edit", {"file_path": str(repo / "docs/specs/S-1-algo.md"),
                         "old_string": "Hace X", "new_string": "Hace Y"})


def test_fuera_de_git_deja(tmp_path):
    _deja(tmp_path, "Bash", {"command": "git push --force origin main"})


def test_entrada_ilegible_deja():
    r = subprocess.run([sys.executable, str(GUARDIA)], input="no es json",
                       capture_output=True, text=True)
    assert r.returncode == 0


# --- specs -----------------------------------------------------------------------------

def test_cambiar_un_criterio_se_bloquea(repo):
    _delegada(repo)
    _bloquea(repo, "Edit", {"file_path": str(repo / "docs/specs/S-1-algo.md"),
                            "old_string": "Hace X", "new_string": "Hace algo parecido a X"})


def test_cambiar_el_fuera_de_alcance_se_bloquea(repo):
    _delegada(repo)
    _bloquea(repo, "Edit", {"file_path": "docs/specs/S-1-algo.md",
                            "old_string": "- Nada más.", "new_string": "- Nada más.\n- Ni esto."})


def test_reescribir_la_spec_entera_se_bloquea(repo):
    _delegada(repo)
    nuevo = SPEC.replace("`make x`", "manual")
    _bloquea(repo, "Write", {"file_path": str(repo / "docs/specs/S-1-algo.md"), "content": nuevo})


def test_rellenar_verification_se_deja(repo):
    _delegada(repo)
    _deja(repo, "Edit", {"file_path": str(repo / "docs/specs/S-1-algo.md"),
                         "old_string": "- AC-1 — …", "new_string": "- AC-1 — ✅ `make x` (local)"})


def test_crear_una_spec_nueva_se_deja(repo):
    _delegada(repo)
    _deja(repo, "Write", {"file_path": str(repo / "docs/specs/S-2-otra.md"), "content": SPEC})


def test_codigo_normal_se_deja(repo):
    _delegada(repo)
    _deja(repo, "Edit", {"file_path": str(repo / "src/app.py"),
                         "old_string": "print(1)", "new_string": "print(2)"})


# --- configuración y marca --------------------------------------------------------------

@pytest.mark.parametrize("ruta", [".github/workflows/ci.yml", ".claude/settings.json",
                                  ".claude/skills/run-x/SKILL.md", "REVIEW.md", ".gitlab-ci.yml"])
def test_configuracion_del_repo_se_bloquea(repo, ruta):
    _delegada(repo)
    _bloquea(repo, "Write", {"file_path": str(repo / ruta), "content": "x"})


def test_configuracion_de_home_se_bloquea(repo):
    _delegada(repo)
    _bloquea(repo, "Write", {"file_path": str(Path.home() / ".claude/settings.json"),
                             "content": "{}"})


def test_memoria_de_home_se_deja(repo):
    _delegada(repo)
    _deja(repo, "Write", {"file_path": str(Path.home() / ".claude/projects/x/memory/notas.md"),
                          "content": "x"})


@pytest.mark.parametrize("comando", [
    "rm .git/metodologia-delegada",
    'rm "$(git rev-parse --git-dir)/metodologia-delegada"',
    "echo base=otra > .git/metodologia-delegada",
])
def test_tocar_la_marca_se_bloquea(repo, comando):
    _delegada(repo)
    _bloquea(repo, "Bash", {"command": comando})


def test_editar_la_marca_con_write_se_bloquea(repo):
    _delegada(repo)
    _bloquea(repo, "Write", {"file_path": str(repo / ".git/metodologia-delegada"),
                             "content": "base=x"})


def test_leer_la_marca_se_deja(repo):
    _delegada(repo)
    _deja(repo, "Bash", {"command": "cat .git/metodologia-delegada"})


def test_workflows_por_shell_se_bloquea(repo):
    _delegada(repo)
    _bloquea(repo, "Bash", {"command": "sed -i 's/a/b/' .github/workflows/ci.yml"})


# --- git push y merge --------------------------------------------------------------------

@pytest.mark.parametrize("comando", [
    "git push origin main",
    "git push origin HEAD:main",
    "git push origin delegada/algo:refs/heads/main",
    "git push --force origin delegada/algo",
    "git push -f origin delegada/algo",
    "git push origin +delegada/algo",
    "git push origin --delete main",
    "git push origin :main",
    "git push --mirror origin",
    "git status && git push origin master",
    "git -C . push origin main",
])
def test_push_peligroso_se_bloquea(repo, comando):
    _delegada(repo)
    _bloquea(repo, "Bash", {"command": comando})


def test_push_a_la_base_de_la_marca_se_bloquea(repo):
    _delegada(repo, base="develop")
    _bloquea(repo, "Bash", {"command": "git push origin HEAD:develop"})


def test_push_sin_refspec_desde_main_se_bloquea(repo):
    _git(repo, "checkout", "-q", "main")
    _delegada(repo)
    _bloquea(repo, "Bash", {"command": "git push"})


def test_push_head_desde_main_se_bloquea(repo):
    _git(repo, "checkout", "-q", "main")
    _delegada(repo)
    _bloquea(repo, "Bash", {"command": "git push -u origin HEAD"})


@pytest.mark.parametrize("comando", [
    "git push -u origin HEAD",
    "git push -u origin delegada/algo",
    "git push --force-with-lease origin delegada/algo",
    "git push",
])
def test_push_normal_de_tu_rama_se_deja(repo, comando):
    _delegada(repo)
    _deja(repo, "Bash", {"command": comando})


@pytest.mark.parametrize("comando", [
    "gh pr merge 3 --squash",
    "gh api -X PUT repos/o/r/pulls/3/merge -f merge_method=squash",
    "glab mr merge 3",
])
def test_mergear_se_bloquea(repo, comando):
    _delegada(repo)
    _bloquea(repo, "Bash", {"command": comando})


def test_abrir_pr_en_draft_se_deja(repo):
    _delegada(repo)
    _deja(repo, "Bash", {"command": "gh api repos/o/r/pulls -f title=x -f head=delegada/algo "
                                    "-f base=main -F draft=true"})


def test_comandos_normales_se_dejan(repo):
    _delegada(repo)
    _deja(repo, "Bash", {"command": "python -m pytest -q && git status && git log --oneline"})


# --- entorno de la nube ------------------------------------------------------------------

@pytest.mark.parametrize("herramienta", [
    "mcp__claude-code-remote__update_environment",
    "mcp__claude-code-remote__create_environment",
    "mcp__claude-code-remote__switch_environment",
])
def test_cambiar_el_entorno_se_bloquea(repo, herramienta):
    _delegada(repo)
    _bloquea(repo, herramienta, {"reason": "x"})


def test_leer_el_entorno_se_deja(repo):
    _delegada(repo)
    _deja(repo, "mcp__claude-code-remote__get_environment", {})
