# Copilot / AI Agent Instructions for this repository

Purpose: Give immediate, actionable context so an AI coding agent can be productive here quickly.

1) Big picture
- This repo mainly contains small Python OpenGL demos and a single-file 3D game: `CSE423 Final Project - Tank Terror.py`.
- The game is a GLUT-based immediate-mode OpenGL program (glBegin/glEnd). It is not a packaged app — it's a set of scripts intended to be run directly with `python`.
- The `OpenGL/` directory is a local PyOpenGL package (module code included); imports like `from OpenGL.GL import *` and `from OpenGL.GLUT import *` rely on this package or an installed `PyOpenGL`.

2) Entry points and how to run (Windows)
- Primary entrypoint: `CSE423 Final Project - Tank Terror.py` (calls `main()` and runs `glutMainLoop()`).
- Run locally from the repository root to ensure the local `OpenGL` package is discoverable:

  python "CSE423 Final Project - Tank Terror.py"

- Dependencies (discoverable from imports): `PyOpenGL` (or local `OpenGL/`), a GLUT implementation (e.g. `freeglut` on Windows). No packaging or tests are present.

3) Project-specific conventions & patterns
- Input handling:
  - On Windows the project polls keyboard state using Win32 `GetAsyncKeyState` via `ctypes` for "smooth simultaneous input". See the top of `CSE423 Final Project - Tank Terror.py` for `_vk_down` and the `VK_*` mappings.
  - On non-Windows platforms it falls back to timestamp/key-repeat helpers and GLUT special keys.
  - Mouse handling and some actions are wired through GLUT callbacks (`glutMouseFunc`, `glutKeyboardFunc`, `glutSpecialFunc`).
- Rendering style:
  - Immediate-mode OpenGL (lots of `glBegin`/`glEnd` and manual geometry helpers like `draw_manual_cube`, `draw_manual_sphere`).
  - Simple camera: an orbit-style camera stored in `tank_camera` and updated each frame in `idle_tank` / `setup_tank_camera()`.
- Single-file game logic: game state, physics, HUD, and rendering are implemented inside `CSE423 Final Project - Tank Terror.py`. Avoid large, invasive refactors unless asked.

4) Useful files to inspect as examples
- `CSE423 Final Project - Tank Terror.py` — full game, input handling, GLUT lifecycle, camera and game modes (menu, character select, 1v1).
- `Hello_openGL.py` and `Lets_draw_sth.py` — small demos showing minimal GLUT/OpenGL use and useful references for simple rendering and window setup.
- `OpenGL/` — local PyOpenGL module code; modifications here can affect imports across scripts.

5) Debugging and development tips for AI agents
- When testing graphics code, run the target script directly; the GLUT main loop blocks, so use separate terminal runs or VS Code "Run Python File".
- If behavior differs between environments, confirm whether the system GLUT (freeglut) is present and whether the local `OpenGL/` package is shadowing a system `PyOpenGL` installation.
- For Windows-specific input quirks, look at `_vk_down` and the code paths guarded by `IS_WINDOWS` — do not remove this without verifying multi-key input still works.

6) Guidelines for changes an AI agent might make
- Preserve the single-file behavioral semantics (entry point, GLUT callbacks, and Win32 polling) unless user requests refactor into modules.
- If adding external dependencies, first ask the user; there is no requirements.txt or packaging in the repo.
- Prefer minimal, focused edits: change functions or small helpers rather than global structural rewrites.

7) Missing information / when to ask the user
- Confirm preferred run command and whether the user wants a `requirements.txt` or to rely on the local `OpenGL/` package.
- Ask whether adding automated tests, a VS Code launch configuration, or packaging is desired before implementing them.

If anything here is unclear or you want more details (examples of common refactor targets, a `requirements.txt`, or a VS Code launch.json), tell me which part to expand and I will update this file.