"""Las cabeceras (frontmatter YAML) de skills y agentes se pueden leer.

Claude Code lee la cabecera de cada SKILL.md y de cada agente para saber cómo se llama y
cuándo activarlo. Si el YAML está roto, la skill no se carga o se queda sin descripción, y no
da ningún error visible (pasó con spec-plan: una `description` con `: ` sin comillas).

Ejecutar: python -m pytest -q tests   (necesita pytest y pyyaml)
"""

import json
import re
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
# Plantillas que se copian a otros repos: no son skills de este.
EXCLUIDAS = ("tracking/plantilla/",)
# Claude Code recorta la descripción (con when_to_use) en el listado de skills.
MAX_DESCRIPCION = 1536
NOMBRE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def _rel(p: Path) -> str:
    return p.relative_to(RAIZ).as_posix()


def _plugin() -> dict:
    return json.loads((RAIZ / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))


def _skills() -> list[Path]:
    return sorted(
        p for p in RAIZ.rglob("SKILL.md")
        if ".git" not in p.parts and not _rel(p).startswith(EXCLUIDAS)
    )


def _agentes() -> list[Path]:
    rutas = {RAIZ / a for a in _plugin().get("agents", [])}
    rutas |= {p for p in RAIZ.glob("*/agents/*.md")}
    return sorted(rutas)


def _cabecera(p: Path) -> dict:
    texto = p.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", texto, re.DOTALL)
    assert m, f"{_rel(p)}: no empieza con una cabecera entre líneas '---'"
    try:
        datos = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        pytest.fail(
            f"{_rel(p)}: la cabecera no es YAML válido; Claude Code no la leerá.\n"
            f"Pista: si un valor lleva ': ', ponlo entre comillas.\n{e}"
        )
    assert isinstance(datos, dict), f"{_rel(p)}: la cabecera no es un mapa clave: valor"
    return datos


def _comprueba_comunes(p: Path, datos: dict) -> None:
    nombre = datos.get("name")
    assert isinstance(nombre, str) and NOMBRE.match(nombre), (
        f"{_rel(p)}: 'name' debe ser minúsculas con guiones, y es {nombre!r}"
    )
    desc = datos.get("description")
    assert isinstance(desc, str) and desc.strip(), f"{_rel(p)}: falta 'description'"
    largo = len(desc) + len(str(datos.get("when_to_use", "")))
    assert largo <= MAX_DESCRIPCION, (
        f"{_rel(p)}: description + when_to_use suman {largo} caracteres "
        f"(máximo {MAX_DESCRIPCION}); Claude Code la recortaría"
    )


def test_hay_skills_y_agentes():
    assert _skills(), "no se ha encontrado ningún SKILL.md"
    assert _agentes(), "no se ha encontrado ningún agente"


@pytest.mark.parametrize("p", _skills(), ids=_rel)
def test_cabecera_de_skill(p):
    datos = _cabecera(p)
    _comprueba_comunes(p, datos)
    assert datos["name"] == p.parent.name, (
        f"{_rel(p)}: 'name' ({datos['name']}) no coincide con su carpeta ({p.parent.name})"
    )


@pytest.mark.parametrize("p", _agentes(), ids=_rel)
def test_cabecera_de_agente(p):
    assert p.is_file(), f"{_rel(p)}: el agente no existe"
    datos = _cabecera(p)
    _comprueba_comunes(p, datos)
    assert datos["name"] == p.stem, f"{_rel(p)}: 'name' no coincide con el fichero"


def test_plugin_apunta_a_ficheros_que_existen():
    plugin = _plugin()
    for s in plugin.get("skills", []):
        assert (RAIZ / s / "SKILL.md").is_file(), f"plugin.json: {s} no tiene SKILL.md"
    for a in plugin.get("agents", []):
        assert (RAIZ / a).is_file(), f"plugin.json: el agente {a} no existe"
    mercado = json.loads((RAIZ / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    nombres = {p["name"] for p in mercado["plugins"]}
    assert plugin["name"] in nombres, "marketplace.json no publica el plugin de plugin.json"
    for p in mercado["plugins"]:
        assert (RAIZ / p["source"]).exists(), f"marketplace.json: {p['source']} no existe"


def _skills_del_plugin() -> list[Path]:
    return [RAIZ / s / "SKILL.md" for s in _plugin().get("skills", [])]


@pytest.mark.parametrize("p", _skills_del_plugin(), ids=_rel)
def test_skill_del_plugin_sin_rutas_de_la_maquina(p):
    """El plugin también corre en la nube: nada de la carpeta del Mac."""
    texto = p.read_text(encoding="utf-8")
    assert "Metodologia_Trabajo" not in texto, (
        f"{_rel(p)}: cita la carpeta del Mac; usa ${{CLAUDE_PLUGIN_ROOT}}/…"
    )


@pytest.mark.parametrize("p", _skills_del_plugin(), ids=_rel)
def test_rutas_del_plugin_existen(p):
    """Cada ${CLAUDE_PLUGIN_ROOT}/<ruta> que cita una skill existe en el plugin."""
    texto = p.read_text(encoding="utf-8")
    for ruta in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", texto):
        assert (RAIZ / ruta.rstrip("/.")).exists(), f"{_rel(p)}: no existe {ruta}"
