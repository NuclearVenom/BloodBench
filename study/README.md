# An Empirical Evaluation of Blood 0.0.25

Ranasurya Ghosh  
Research materials for the 58-page Linux and Windows study.

This attachment accompanies the two-host manuscript. It contains the original Linux study materials, the native Windows runner 3 sources, both sets of raw observations and the combined report analysis. The recorded date is 28 December 2026 UTC.

## Inspect the analysis without running benchmarks

Work in the extracted blood-two-host directory. Use Python 3.12 with NumPy 2.3.5 and Pillow. The offline checks were tested with Pillow 13.0.0. The Windows benchmark used 12.1.1. Run the following in a terminal.

    python3 audit_pair.py

The script checks both original data manifests, the distributed source files, the original timing sequence, CPU arithmetic, values, image hashes, serial controls and medians. It also reproduces the reported paired bootstrap intervals. Each parallel case and its serial control use the same four shards. The timing driver shuffles the generator's case sequence with paired serial cases interleaved. The CSV places the serial controls at the end for readability.

The raw evidence is in linux/data and win/data. Both contain runs.jsonl and development.jsonl. The shared draft markers are in linux/data/marks.jsonl. The Windows launch-level CSV is win/data/raw.csv. The host-specific summaries are in data/summary.csv under each host. The retained Windows files are the extracted contents of the author’s result ZIP. Its original container SHA-256 is 3a5f514832d39e6f434958758bb780ebd37f4da3d47a48c2264c96c083ed8957. win/SHA256SUMS covers its contents. SHA256SUMS in this directory covers every included file except itself.

The top-level case_intervals.csv provides the 136 Blood/C intervals printed in Appendix A. They cover two clocks for 34 tasks on two hosts. Run python3 intervals.py to reproduce and check these task-specific intervals. Run python3 intervals.py --write to regenerate the CSV in a working copy. The study uses 5,000 draws of whole blocks, 11 blocks per draw, NumPy default_rng seed 82761 and linear interpolation of the percentile limits. These are pointwise 95% intervals conditional on each session. Serial controls are excluded from the 31-task means.

## Rebuild the article from the archived observations

On a Debian-compatible machine with Python 3.12, install the dependencies below. The stated versions describe the environment used to assemble the paper.

- NumPy 2.3.5 and Pillow 13.0.0 for the audit and summary calculations
- ReportLab 4.4.9 and PyMuPDF 1.26.6 for layout, links, figures and the embedded archive
- Open Sans, Noto Serif and DejaVu Sans Mono in the Debian font paths listed in layout.py
- pdfLaTeX with standalone, amsmath, lmodern and xcolor for the equations

Run the following in the extracted root folder.

    python3 paper.py
    python3 qa.py manuscript.pdf
    python3 package.py

The first command generates base.pdf and manuscript.pdf. The latter contains the equations. The second checks page bounds, navigation and appendix labels. The final command creates a new archive with a manifest and embeds it in a PDF in this folder. These commands replace local build outputs with the same names. Creation dates and other file metadata may change. The marks directory contains the rendered platform and language symbols, source credits and license texts. The images used in the study come directly from the check directories.

Fixed prose and numerical examples refer to the archived sessions and must be reviewed for other datasets. The linux directory contains the historical 34-page Linux-only analysis scripts and historical instructions. The top-level paper.py and audit_pair.py supersede them for the paired study.

## Repeat the experiments

Review all source and scripts before running them. Use separate working copies to preserve the original records. The analysis excludes initial builds, setup, verification, image replays and serial controls from the primary geometric means. See the manuscript for the clocks and differences in resource accounting. Use within-host ratios. These sessions cannot identify isolated operating system or CPU effects.

- Linux. Follow linux/README.md and run sh reproduce.sh in the linux folder with the documented compilers, SDL2 and Python dependencies.
- Windows. The complete source is in windows-kit. For a lightweight PDF, the binary distribution of the embedded Python runtime was excluded. Run python3 restore_runtime.py here on a computer with Python and internet access before transferring the folder to Windows. Alternatively download https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip to windows-kit/runtime/python-3.12.10-embed-amd64.zip. The launcher checks the original SHA-256 digest. Follow windows-kit/START-HERE.txt and double-click Run-Benchmarks.cmd. The native Windows runner retrieves the other verified dependencies and offers to install missing system build tools. WinGet may require user approval.
- The Windows kit is unchanged from runner 3 except for the omitted ZIP. Its hash remains in both the source manifest and the restore script. The standalone runner 3 distribution included the embedded runtime.

The comparison uses program outputs and timing records from the two described runs. It does not measure human programming time. Windows CPU accounting is coarse and 551 timed launches reported zero. Use the original logs to investigate outliers. The files contain hardware model, build information, UTC times and launch settings.
