# scripts

Run from the repository root. PowerShell scripts: `powershell -File` or `pwsh -File`
(PowerShell 7 must be installed: several scripts call `pwsh`); Python scripts:
`python -I <script>` (standard library only).
Most scripts print usage in their header comment.

## build/ — building and packaging

| Script | What |
|---|---|
| `build-decomp.ps1 [-Clean]` | builds the internal port `build\vc2022\Wiz8Runtime.exe` (+ `.lib`s the hybrid links against) from `decomp\` with portable MSVC |
| `make-hybrid-package.ps1` | builds the installer and assembles `build\package\Wiz8Widescreen\` + `.zip` |
| `import-release.ps1 -Zip <zip> [-Force] [-Binaries]` | fills `assets\` (not in git) from a released zip; `-Binaries` also takes its prebuilt DLLs |
| `toolchain\env.ps1`, `toolchain\msvcenv.ps1` | copies of `Tools\env.ps1` / `Tools\msvcenv.ps1` (session PATH for the portable tools) |
| `toolchain\portable-msvc.py` | downloads portable MSVC + Windows SDK into `Tools\msvc` (public-domain script by Mārtiņš Možeiko) |

`version.dll` is built by `build.ps1` in the root; the installer by `tools_src\setup\build.ps1`.

## hybrid/ — wiz8hy.dll

| Script | What |
|---|---|
| `build_hybrid.ps1 [-Install] [-NoCompile] [-Config file]` | entry point; builds `build\hybrid\wiz8hy.dll` + `wiz8hy_hooks.txt` |
| `build_hybrid.py`, `coff.py` | the build itself: compile, rewrite COFF objects to bind to original addresses, link |
| `transplant_wide.json` | **the release config**: units to compile and the 296 original functions to replace |
| `try_hybrid.ps1` | start the original exe in `games\work` with the hybrid, optionally load a save, print logs |
| `hy_screens.ps1`, `hy_play.ps1` | screenshots / mouse helpers for the hybrid driven through the in-game test stand |
| `stack_retail.ps1`, `symbolize.py` | dump and symbolize the main-thread stack of a hung game (original + `wiz8hy.map`) |
| `find_users.py` | which original functions touch a given global address range |

## play/ — running the game for tests

`hybrid_session.ps1` (start here: retail exe + wide-canvas mouse mapping + safe screenshots),
`game.ps1` (start/quit, clicks in 640x480 coordinates, `Shot`), `play.ps1` (held keys,
`Snap`, in-game `GShot`, memory reads of the port), `play_create.ps1` (quick new party),
`shot.ps1`, `win_shot.ps1` (screenshots), `boost_shot.ps1` (brighten to see seams),
`modewatch.ps1` (prints display-mode changes), `frame_delta.ps1` (frame time from memory).
See [docs/testing.md](../docs/testing.md).

## linux/ — Linux / Proton bench (Docker)

An isolated bench that runs the game under Ubuntu's Wine 9.0 or GE-Proton10-25 in a throw-away
container (with `-Show`, a throw-away WSL2 distro with the game in a window): fresh prefix and
game copy every run, game and package mounted read-only, no network.
See [docs/testing.md](../docs/testing.md), "Linux / Proton bench".

| File | What |
|---|---|
| `linux_bench.ps1 [-Runner proton\|wine] [-Overrides '...'\|none] [-Install files\|setup\|none] [-Desktop WxH\|none[:WxH]] [-Then '...'] [-Uninstall] [-GlobalOverride NAME=ORDER] [-SetupPrefix same\|other] [-Launcher none\|shortcut\|heroic\|lutris] [-Ini Section.Key=Value] [-Actions file] [-Zip file] [-Gpu] [-Show [-Hold]] [-Rebuild]` | entry point on Windows (Docker Desktop): builds the image when needed, runs one bench in a new `build\tmp\linux-bench\<time>-...\` folder, prints `summary.txt`; `-Then` adds one more start of the game in the same prefix (each with its own `WINEDLLOVERRIDES`), `-Uninstall` runs the installer's uninstall at the end and compares the game copy, `-SetupPrefix other` runs the installer in a second prefix, `-Launcher` lays out a Steam shortcut, Heroic or Lutris home for the installer to find, `-Ini` sets keys in the game copy's ini files (testing.md, "Options for the Linux features of 1.0.3"); `-Gpu` draws on the Windows GPU (Proton, WoW64); `-Show` runs it in a throw-away WSL2 distro instead, with the game in a window on the desktop |
| `bench.sh` | the container's entry point: copies the game (into a launcher's fake home with `--launcher`), installs the patch (files or the installer, in the game's prefix or a second one), starts the game once or more in a Wine virtual desktop or on the bare X screen (on Xvfb, or in an Xephyr window with `-Show`), screenshots, actions, collects logs, the patch's registry keys and `summary.txt`, and with `--uninstall` uninstalls and compares the game copy |
| `sandbox.sh`, `wsl.conf` | the WSL sandbox of `-Show`: mounts only the three folders, then runs `bench.sh` without network as the bench user; `wsl.conf` turns off the Windows drives and Windows programs in the distro |
| `Dockerfile` | the image: Ubuntu 24.04, Wine, GE-Proton (fixed SHA-256), Xvfb, Xephyr, xdotool, Mesa (software drivers, d3d12 for `-Gpu`, glxinfo) |
| `bake.sh` | makes the clean Wine and Proton prefixes inside the image (run once by the Dockerfile) |

## art/ — wide art (`.STI` files in `assets\`)

| Script | Makes |
|---|---|
| `stretch_config.py` → `stretch_quilt.py` | seamless stretched-panel strips `assets\Data\WIDE\STRETCH\S*_<W>.sti`, W = 720, 768, 856 (config from the original UI STIs extracted into `build\stretch\en` with `scripts\tools\slf_extract.py`) |
| `niche_quilt.py --marble` (+ `make_lock_niche.py`) | `assets\Data\WIDE\LOCKPICKGAPS_*.STI` |
| `make_wings.py`, `neutralize_wings.py` | `assets\Data\WIDE\WIDEFRAME_*.STI` of 1.0.0-1.0.1 (the AI-painted marble side wings of 4:3 windows) |
| `native_wings.py` | `assets\Data\WIDE\WIDEFRAME_720/768/856.STI` since 1.0.2 (side wings stitched from the game's own marble; 1.0.2 and 1.0.3 with `--edge makewings`); with `--wide` the ultrawide `WIDEFRAME_1144/1704/1708.STI` and `WIDEFRAME856_1144/1704/1708.STI`, and `BAREWALL_1708.STI`, the undressed marble for `hud_gaps.py` (not shipped); output in `build\tmp\native-wings\` |
| `wing_reliefs.py` | used by `native_wings.py`: the dressing of every wing (shade, the gap beside the window and its shadow, the moulding round the slab) and the game's stone dragon in the 21:9 and 32:9 wings (the 1144 and 1704 files) |
| `hud_gaps.py` | `assets\Data\WIDE\HUDGAPS_1144/1704/1708.STI`: the niches (on 32:9 with a dragon) and the stone between the middle of the main screen's HUD and its edge parts on canvases wider than 16:9; its stone is `BAREWALL_1708.STI` of `native_wings.py --wide` (`--marble`) |
| `hud_frame.py` | `assets\Data\WIDE\HUDFRAME_1704.STI`: the moulding round the 3D view beside a HUD narrower than the screen |
| `find_slice.py` | finds a self-tiling slice of an image |
| `artkit.py`, `sti8.py` | libraries: PNG and 16-bit STI read/write, 8-bit STI decode |

The wide loading screens, menu and credits backgrounds of 1.0.0 were redrawn with an
external image service and approved by eye; those one-off scripts were removed after the
release (they are in git history at tag `1.0.0`). The same goes for the art of the
experimental Options category and the animated menu video of 1.0.2 (made with generative AI, fitted
into the game's `.STI` files by one-off scripts; see [docs/experimental.md](../docs/experimental.md)).

## tools/ — analysis and game-format utilities

`retail_asm.py` (disassemble an original function by address), `audit_chunks.py` (split
decompiled functions for side-by-side audits), `pe_read.py`, `map_lookup.py`,
`port_symbolize.py`, `sample_eip.ps1` (port-only symbolization), `slf_list.py`,
`slf_extract.py`, `slf_images.py` (the game's `.SLF` archives), `stringdata.py`
(`StringData.DAT` texts).

## w8diff/ — differential test harness (internal)

Runs the same functions in the original exe and in the port and compares results.
Entry points `run.ps1`, `run_all.ps1`, `build_dll.ps1`; specs in `specs\`; library in
`w8diff\` (its `symbols.py` is also used by the hybrid build). See
[docs/w8diff.md](../docs/w8diff.md).
