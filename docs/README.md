# Documentation

Start with the repository [README](../README.md). All documents are in English.

## Guides (current)

| Document | Read it to |
|---|---|
| [building.md](building.md) | set up the toolchain, build every piece, package and release |
| [testing.md](testing.md) | run the automated tests, test the patch in the game, automate play, avoid known pitfalls |
| [decomp-fork.md](decomp-fork.md) | understand the game source in `decomp\`: what is ours, where each screen's code is |
| [loader.md](loader.md) | know what `version.dll` does besides loading the hybrid: crash and exit diagnostics (`Wiz8Logs\`), the report file for bug reports, game file names on UTF-8 Windows, the start under Wine and Proton (Linux) |
| [experimental.md](experimental.md) | understand, change or remove the experimental features: the Options category "Experimental" and its six switches (Animated Main Menu, Map Mouse Controls, Original Bug Fixes, Alternative Game Tick, Restore Missing Skies, Skip Exit Advertisement) |
| [the render driver's README](../drivers/srdd_d3d11/README.md) | know the render driver `Dll\srDD_D3D11.dll`, a project of its own in the `drivers\srdd_d3d11` submodule: what it does, its settings and its log. Building and testing it: [its testing.md](../drivers/srdd_d3d11/docs/testing.md); what its checks prove: [its verification.md](../drivers/srdd_d3d11/docs/verification.md) |

## Releases

| Release | Notes |
|---|---|
| 1.0.5 (2026-12-28) | [releases/1.0.5.md](releases/1.0.5.md): any screen shape from 4:3 to 32:9 without stretching and without a restart, 22 bugs of the original fixed, an installer that far fewer antivirus programs take for malware |
| 1.0.4 (2026-12-25) | [releases/1.0.4.md](releases/1.0.4.md): canvases for 21:9, 32:9 and 3:2 screens, no more popping far scenery, "Unlimited" view distance, a sky for five levels, the start crash with a long PATH |
| 1.0.3 (2026-11-14) | [releases/1.0.3.md](releases/1.0.3.md): the patch's own Direct3D 11 render driver instead of dgVoodoo, the start under Wine and Proton, the "Report a problem..." button of the installer |
| 1.0.2 (2026-10-24) | [releases/1.0.2.md](releases/1.0.2.md): frame rate limit page, experimental switches, memory leak and party death fixes, one installer with a diagnostics checkbox |
| 1.0.1 (2026-10-18) | [releases/1.0.1.md](releases/1.0.1.md): fixes after 1.0.0, installer updates in place |
| 1.0.0 (2026-10-17) | [releases/1.0.0.md](releases/1.0.0.md): package contents, hashes, source tags, tests |

## Design reference (current)

| Document | Covers |
|---|---|
| [hybrid.md](hybrid.md) | how `wiz8hy.dll` is built from the decompiled source and patched into the original exe |
| [wide-canvas.md](wide-canvas.md) | the wide 2D canvas and everything drawn on it: HUD layout, panels, backgrounds, seams, wings, automap, option/journal windows, frame cap, view distance. Written for the port; the hybrid ships the same code |
| [decomp-port.md](decomp-port.md) | how the decompilation was made to build with MSVC 2022 as `Wiz8Runtime.exe`: flags, ABI glue with the original `sr.dll`, fixes, `wiz8wide.ini`, Russian text support |
| [functions.md](functions.md) | addresses in the original `Wiz8.exe` / `sr.dll` with byte signatures and how each was verified |
| [w8diff.md](w8diff.md) | the internal harness that compares original and port functions call by call |

## History (superseded, kept for context)

The project started as a classic hook DLL (`version.dll` only), then moved to rebuilding
the game from its decompilation, and shipped as the hybrid. These documents describe the
earlier stages; statements in them may no longer be true.

| Document | Stage |
|---|---|
| [history/spec.md](history/spec.md) | the original plan (hook DLL, phases 0-5) |
| [history/recon.md](history/recon.md) | phase 0: versions, hashes, how the renderer loads, why `version.dll` |
| [history/phase2-findings.md](history/phase2-findings.md), [history/phase2-static-raw.json](history/phase2-static-raw.json) | phase 2: static analysis of drawing, window, mouse, 3D, video |
| [history/phase3-borderless.md](history/phase3-borderless.md) | phase 3: borderless window in the hook DLL |
| [history/phase4-hud.md](history/phase4-hud.md) | phase 4: centred 4:3 HUD + Hor+ 3D in the hook DLL |
| [history/widescreen-source-research.md](history/widescreen-source-research.md) | research that led to rebuilding from the decompilation |
| [history/responsive-ui-plan.md](history/responsive-ui-plan.md) | plan for wide windows (which screens go wide, which stay 4:3) |
| [history/assets-catalog.txt](history/assets-catalog.txt) | generated list of every image in the game's `DATA.SLF` |

`screens/` holds screenshots referenced by these documents.
