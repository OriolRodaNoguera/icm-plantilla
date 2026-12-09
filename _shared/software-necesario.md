# Software del que dependen los pipelines

Qué hace falta tener instalado o configurado en la máquina que ejecuta un pipeline, por herramienta. Qué necesita cada pipeline lo dice su fila en [incorporacion.md](incorporacion.md).

## Herramientas

| Herramienta | Para qué | Cómo se instala o comprueba |
|---|---|---|
| Homebrew | Instala lo demás en un Mac | [brew.sh](https://brew.sh); comprobar con `brew --version` |
| Python 3.11 o superior | Todos los scripts | `python3 --version`. El Python que trae el Mac es más viejo: `brew install python` |
| Entorno virtual en la raíz del repo | Paquetes de `requirements.txt` | `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`. Los contratos invocan `.venv/bin/python3`. |
| Claude Code (`claude`) con sesión iniciada | Toda sesión de este espacio | Se instala desde [claude.com/claude-code](https://claude.com/claude-code); comprobar con `claude --version` |
| git y la CLI de GitHub (`gh`) con sesión iniciada | Todo trabajo llega a `main` por una rama y una pull request; la sesión las abre con `gh`. | `xcode-select --install`; `brew install gh`; comprobar con `gh auth status` |

Cada herramienta nueva que un pipeline necesite añade una fila aquí al construirlo.

## Credenciales

Ver [credentials/README.md](credentials/README.md).
