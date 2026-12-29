# BloodBench on native Windows x64, runner 3

This is the Windows port of the Blood 0.0.25 benchmark. Start with START-HERE.txt. Blood describes its Windows x64 support as experimental. This kit builds real Windows executables and uses Windows process accounting. The original Linux data should stay in its own group.

## Updating from an earlier release

Extract this ZIP into a new folder and launch Run-Benchmarks.cmd. Existing verified downloads and installed system tools are reused. The measurement helper uses the Windows 10/11 Kernel32 memory API (PSAPI version 2). Clang forwards the system library request to the linker. The SDL and screen import libraries are passed by their actual locations. All workloads and recorded metrics remain the same.

## Resuming after a network interruption

Extract this release into a fresh folder. The earlier version and this one share %LOCALAPPDATA%\BloodBench\cache-v1. The runner verifies existing files and skips those that match. There is no need to copy your old incomplete results. Files that the first version deleted have to be fetched again.

An interrupted download, a DNS failure such as Windows error 11001, or a timeout displays SETUP PAUSED. Reconnect and press Enter to retry. If the retry fails, the prompt returns. To leave, type S and press Enter. Open the same launcher later. Setup will run its checks and reuse saved packages. A saved setup records its status as paused without producing a results ZIP. A noninteractive input stream that reaches EOF at this prompt also saves setup.

The progress bar for portable dependencies includes verified cached bytes and the active transfer. The nine archives total about 276.4 MiB. Each incomplete file is kept under its own digest-specific .part name. On retry the downloader requests the remaining bytes over HTTPS and validates the returned range. If the server cannot serve that range, only the affected file is restarted. Its full size and pinned checksum must match before installation. Hash failures discard the damaged file. The operating system releases the download lock if the window closes.

WinGet manages its own downloads and progress display. If it fails, the runner pauses, rechecks installed tools on Enter and retries missing tools. Administrator and license prompts still apply. Save and exit before a requested reboot.

After package verification, the benchmark works offline. Separate bars report file checks, package bytes, extraction, build counts, launch counts and validation. These measure work completed in each phase. They are not estimates of time remaining. Launch counts update between workloads, outside the measured code. To keep different timing sessions separate, a closed benchmark cannot append to an earlier run. Relaunching creates a new run and reuses the setup cache.

## Running

Extract all files. Double-click Run-Benchmarks.cmd. First launch checks the kit and system, offers setup of missing Windows development tools, downloads verified portable packages, builds a shared SDL bridge and a measurement utility, then compiles and runs a GUI probe for each language. The full run proceeds automatically after successful setup.

For the terminal, use any of the commands below in a regular PowerShell window in the extracted directory. The optional argument suppresses the final pause. Operating system installer prompts still apply.

    .\Check-Dependencies.cmd --no-pause
    .\Quick-Test.cmd --no-pause
    .\Run-Benchmarks.cmd --no-pause

The offline check returns 0 for a ready cache and detected system tools, 2 for missing prerequisites, or 1 for a failed check. The test and full launchers return 0 on success, 3 on a saved setup, and 1 on failure. The test builds the matrix product, threaded random walks, SDL panel and sphere renderer in all six languages. Its 24 launch records are kept separate. You can go directly to the full launcher.

## Setup details

The launcher verifies the included official CPython 3.12.10 embedded x64 ZIP before expanding it to a private temporary directory. Its license is included. The installed Python environment is left alone.

System requirements include 64-bit Intel or AMD Windows 10/11 with x86-64-v3 support, four available logical processors, Windows PowerShell 5.1 and the following development tools.

- Visual Studio 2022 or newer with the Desktop development with C++ workload, x64 MSVC tools and a Windows 10 or 11 SDK. The launcher finds a matching installation with Microsoft's vswhere and initializes the x64 Native Tools environment.
- LLVM x64 with Clang 16 or newer and lld-link. The standard LLVM installation, Visual Studio LLVM x64 directory, Scoop and PATH are checked.

If required, the runner offers WinGet installation of Microsoft.VisualStudio.2022.BuildTools and LLVM.LLVM. Administrative prompts and license decisions remain with you. An existing partial installation may require the Modify option in Visual Studio Installer. If automatic installation is unavailable, use these official sources and relaunch. Installation size and duration depend on existing components.

- [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
- [LLVM releases](https://github.com/llvm/llvm-project/releases)
- [Windows Package Manager](https://learn.microsoft.com/windows/package-manager/winget/)

The runner retrieves Blood 0.0.25 for x86_64-pc-windows-msvc, Rust 1.101.0 and its MSVC standard library, Node 24.22.3, Koffi 3.5.1 plus its Windows binding, SDL 2.32.4, NumPy 2.3.5 and Pillow 12.1.1. downloads.json pins URLs and SHA-256 digests or npm SHA-512 integrity values. Files are checked before unpacking. No global npm, pip or Rust install is used. Portable downloads are cached in %LOCALAPPDATA%\BloodBench\cache-v1. You may prefill that directory using the local filenames in downloads.json. The runtime extracts fresh copies for each run. To reclaim space afterward, remove the cache when all runs have ended. Blood may also maintain its own per-user compiler cache.

## Scope

The 34 cases each have Blood, C, C++, Rust, Python and JavaScript programs. They include matrix arithmetic, loops and recursion, algorithms and data structures, object-oriented models, CPU 3D rendering, shared SDL software rendering, threaded work and paired serial controls, physics, neural networks and machine learning. The same workload definitions, reference values, five validation seeds and eleven randomized blocks are retained. The source generator replaces the C timer with QueryPerformanceCounter, implements C threads using _beginthreadex and selects the Windows SDL import path. C++ retains std::thread. Blood, Rust and the algorithm definitions are unchanged.

- src contains 204 readable programs and Blood manifests. suite/emit.py generates the programs from suite/workloads.py. The runner checks regenerated files against the shipped sources before timing.
- suite/bench.py contains the compiler invocations, measurement protocol and tolerances. suite/trials.py contains the shuffle and block design. suite/measure.c implements process accounting. suite/screen.c contains the shared SDL adapter.
- suite/audit.py checks selected reference algorithms, numerical and training properties and complete GUI frames. suite/pixels.py performs a separate, untimed replay and checks all rendering pixels between languages. PNGs are written to checks.
- suite/analysis.py produces medians, quartiles and ratios. suite/verify_data.py checks a full run. See RESULTS.md for units and interpretation.
- runner.py, portable.py, console_ui.py and windows_tools.py handle setup, preflight, logging, cleanup and return archives. SOURCE_SHA256.txt identifies the distributed sources. If intentionally changing a workload, keep a separate version and update the reference and checksum manifest before testing it.

## Study design

The benchmark uses four logical processors for the timed trials so the worker count matches the original study. It selects the last four allowed CPU indices and records them. Building and separate audit steps use normal process affinity. This is a controlled four-worker test on a 12-core laptop. The selected logical processors can include efficiency cores or hardware threads on hybrid Intel systems. Keep power mode, background load and laptop cooling consistent across repetitions. Save the Windows power mode separately if it changes.

C and C++ use native Clang with the MSVC ABI, C17 or C++20, O3, x86-64-v3 and disabled floating-point contraction. Rust uses optimization level 3 and x86-64-v3. Blood uses release optimization level 3. The earlier Linux run used GCC for C and C++. Treat OS, hardware, compiler, process creation and runtime changes as joint differences. Within-host ratios and per-program body timings are the best starting points for the comparison. Do not pool raw times across hosts or equate Windows job commit with Linux RSS.

## Troubleshooting

A partial record has status incomplete. The detailed local log can contain user-specific paths. It is excluded from return archives. No data is uploaded. To diagnose failures, share the failing phase and relevant redacted error lines.

For a missing SDK, check both MSVC x64/x86 and the Windows SDK in Visual Studio Installer. For a missing job counter or an affinity failure, use an ordinary local Windows desktop terminal with access to at least four processors. A restricted sandbox may prevent nested jobs. For a download error, check the HTTPS connection or prefill the cache. The runner rejects corrupt archives. A binary blocked by device policy requires your administrator's guidance.

## Testing setup and recovery

The standard-library regression tests do not download anything. On a development machine with a full installation of Python 3.12, run the following from the extracted folder.

    python -B -m unittest discover -s tests -v

## Upstream documentation

- [Blood 0.0.25 release](https://github.com/anomalyco/blood/releases/tag/v0.0.25)
- [Blood Windows support](https://github.com/anomalyco/blood/blob/v0.0.25/docs/windows-bootstrap.md)
- [Python 3.12.10 release](https://www.python.org/downloads/release/python-31210/)
- [Windows job accounting](https://learn.microsoft.com/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information)
