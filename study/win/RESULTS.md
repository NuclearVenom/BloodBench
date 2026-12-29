# BloodBench Windows results

A paused setup has no benchmark measurements. The status file counts setup pauses and records the most recent pause and resumption when applicable. A relaunch starts a new status file.

Use only a folder with mode full and status complete in status.json for analysis. The ZIP contains the same files as the corresponding folder. Verify the included SHA256SUMS if needed. The top-level source-checksums.txt and downloads.json identify code and portable dependencies. The separate local log is excluded.

## Data files

- environment.json records CPU model, Windows build, visible memory, available processor IDs, selected affinity, tool versions and run settings. data/host.jsonl records UTC time, CPU affinity, available memory, AC and battery state at block boundaries. The runner does not request device serial numbers or network identifiers.
- data/development.jsonl and data/builds.csv contain one entry per program. Source generation, build or syntax check, smoke run and full cycle use milliseconds. The cycle includes orchestration. The first run checks seed 7. Generation time measures automatic source generation. It cannot establish human development effort. Source size is in bytes. The last file size is the native executable or the Python/JS source. Build resource fields cover the process job. data/commands.jsonl records compiler and launch arguments with local work and Python paths replaced.
- data/runs.jsonl is the primary record. data/raw.csv contains the same launch results in tabular form. A full study has 204 block-zero launches with seeds 7 through 11, then 2,244 fresh launches on seed 7 over 11 blocks. This yields 2,448 launch records and 3,264 timed body calls. Setup probes, build checks, independent audits and image replays are outside these counts. The quick test logs 24 single-input runs.
- data/summary.csv has 204 rows. Medians and linearly interpolated quartiles use blocks 1 through 11. data/workloads.csv maps workload keys to names, family and description. data/ratios.csv gives equal-weight geometric means of 31 paired median ratios, excluding the three serial controls. The numerator is listed first. A ratio above one indicates a longer time. The 95 percent percentile intervals use 5,000 paired resamples of the 11 blocks with seed 82761. They describe run-to-run variation for this fixed suite and machine.
- checks includes selected numerical and training audits, the three GUI captures, 3D renderer PNGs and cross-language pixel hashes for seed 7. Rendering uses the CPU. GUI cases use the SDL dummy video driver and software renderer, with a 480 by 320 surface. The full validator requires agreement within the reference tolerances. Matrix, physics, networks and learning allow relative error 1e-8 or absolute error 1e-7. All other results require exact equality.

## Counters

Wall is elapsed time in milliseconds from immediately before CreateProcessW until the primary process exits. It includes suspended creation, job assignment, resumption, runtime startup and teardown. The measurement launcher itself starts outside this interval. Body times come from the program clock around each workload. They exclude process startup. Seed and output arrays are ordered by invocation.

User and sys are total user and kernel CPU time in milliseconds for the job, including compiler children. CPU percent is 100 times their sum divided by wall time. One fully busy logical processor corresponds to about 100 percent. Windows CPU accounting can be coarse enough to return zero or a high percentage for very short runs. The data is preserved as reported.

commit is peak job memory charged in KiB from PeakJobMemoryUsed. Summary values use MiB. ws is the optional peak working set of the primary process in KiB when available on the completed process handle. A blank or null value means unavailable. Windows commit and Linux peak resident memory are different measurements. Job page faults are combined. Read and write transfer bytes cover job I/O, including pipes, and may be unavailable. These counters do not measure physical disk traffic alone.

Quick and incomplete runs must be kept separate from full runs. Review the return ZIP before sharing if you consider CPU or software metadata private.
