# Customize a BloodBench run

Edit **`tasks.json` beside the launcher** in the extracted v1.1.0 kit. The same file works on Windows and Linux. The launcher creates all six implementations, checks the answers, measures the selected tasks and writes **`results/<run>/BloodBench-results.pdf`**. It also saves a ZIP containing the report, configuration, raw records and checksums.

Keep the original `engine/` files and the example files intact. The launcher verifies their integrity. Copy the examples before editing. **Review every configuration you use.** A kernel becomes executable code in six languages and runs with your account's permissions. Only run trusted code.

## Try a working example

1. Extract the entire release ZIP. Back up your existing `tasks.json` if you have already customized it.
2. Copy [examples/short.json](examples/short.json) over the top-level `tasks.json`. Leave the original example in place.
3. Double-click `Run-Benchmarks.cmd` on Windows or run `bash Run-Benchmarks.sh` on Linux. On the first run, follow the dependency prompts.
4. Open the PDF. Look for **CUSTOM RUN**, **Short recurrence**, **Sum of shifted squares**, two images and six task tables. Check that `status.json` reports `"status": "complete"`.

You can also run steps 2 and 3 from the extracted folder.

**Windows PowerShell**

```powershell
Copy-Item .\examples\short.json .\tasks.json -Force
.\Run-Benchmarks.cmd
```

**Linux**

```bash
cp examples/short.json tasks.json
bash Run-Benchmarks.sh
```

| Starting file | Primary tasks | Serial controls | Programs | Timed launches | PDF pages |
|---|---:|---:|---:|---:|---:|
| Default `tasks.json` or `{}` | 31 | 3 | 204 | 2,244 | 21 |
| [short.json](examples/short.json) | 5 | 1 | 36 | 396 | 7 |
| [expanded.json](examples/expanded.json) | 32 | 3 | 210 | 2,310 | 23 |

Both examples shorten the recurrence and add a new task family. The expanded example retains all original keys. To restore the standard benchmark, replace the entire contents of `tasks.json` with **`{}`**, save and start a new run. Previous result folders are independent.

## Select tasks

Save a single UTF-8 JSON object. Use double quotes and omit comments and trailing commas. This complete file runs just the dense matrix product, graph traversal and torus renderer.

```json
{"include": ["gemm", "bfs", "torus"]}
```

- `include` defaults to `null` for all original primary tasks. Use `[]` when you want only new tasks.
- `exclude` removes original tasks from that selection. For example, `{"exclude": ["p_paths", "grid"]}` omits the random walks, their serial control and the toggle grid.
- `changes` is an array of edits and additions. New tasks are included automatically. An edit requires a selected original key. Change a given key only once.
- Use the keys below, in lowercase. The runner keeps the original order and appends new tasks. It includes the matched `s_` control for each selected `p_` task. Leave at least one primary task.

| Family | Primary keys |
|---|---|
| Matrix | `gemm`, `transpose`, `lu` |
| Control | `lcg`, `fib`, `queens` |
| Algorithms | `heap`, `bfs`, `edit`, `union` |
| Objects | `ledger`, `lift`, `bucket` |
| Rendering | `spheres`, `torus`, `terrain` |
| Threads | `p_escape`, `p_paths`, `p_primes` |
| GUI | `panel`, `grid`, `scroll` |
| Physics | `gravity`, `reaction`, `wave` |
| Networks | `xorfit`, `conv`, `rnn` |
| Learning | `means`, `ridge`, `svm` |

## Edit a task

Find its shared definition in `engine/workloads.py` on Linux or `engine/suite/workloads.py` on Windows. This complete plan changes only the size of the recurrence, running it on its own.

```json
{
  "include": ["lcg"],
  "changes": [{
    "edit": "lcg",
    "title": "Short recurrence",
    "description": "50,000 Park-Miller steps. Sum each state modulo 101.",
    "replace": {"2000000": "50000"},
    "expected": [2502974, 2494535, 2506412, 2500957, 2492529]
  }]
}
```

Each search string in `replace` must occur exactly once in the task's shared function text. For a larger rewrite, supply a complete `kernel` array in place of `replace`. An edit inherits the family and title unless you specify them. Always supply an accurate description and five independently calculated answers. Omitting the `include` field applies this edit to the full suite.

## Add a task

This example introduces the **Sequences** family. It runs just the new task in all six languages. To include the whole standard suite as well, remove the `"include": [],` line.

```json
{
  "include": [],
  "changes": [{
    "add": "square_sum",
    "family": "Sequences",
    "title": "Sum of shifted squares",
    "description": "Sum 100,000 consecutive squares, reducing each square modulo 1009 before addition.",
    "kernel": [
      "def kernel(seed):",
      "    total=I(0)",
      "    for i in range(100000):",
      "        total=total+((i+seed)*(i+seed))%1009",
      "    return float(total)"
    ],
    "expected": [50397450, 50397740, 50398248, 50398974, 50398909]
  }]
}
```

Use a unique key of 1–31 lowercase letters, digits or underscores, starting with a letter. Avoid Windows device names. Use short, printable ASCII labels, with no leading or trailing spaces or initial `=`, `+`, `-` or `@`. The limits are 22 characters for the family, 50 for the title and 122 for the description.

### Writing portable kernels

The generator translates a small Python-like language. Each quoted line is one source line. Use four spaces for indentation and start with `def kernel(seed):`. Return a finite number that depends on the work and the seed.

- Declare an integer with `x=I(0)` or a double with `x=F(0.0)`. Reassign with `x=x+1`. Use `float(x)` and `int(x)` for conversions. `Z(n)` and `D(n)` allocate zero-filled integer and double arrays. Keep arrays at function scope and check every index.
- Use `if`, `else`, `while`, `break`, `range(stop)` or `range(start, stop)`. Use simple comparisons. Write one assignment per line. Integer helpers precede the kernel. Imports, general Python libraries, comprehensions and arbitrary language-specific programs are outside this format.
- Avoid overflow, out-of-bounds access, division by zero and negative operands for integer division or remainder. Keep integer intermediates within JavaScript's safe range (±9,007,199,254,740,991). JavaScript bitwise operators work on 32-bit values. Use enough iterations for a measurable duration on the fastest implementation.
- For parallel work use family `Threads`, a key such as `p_square` and `def kernel(seed, shard):`. The workers evaluate shards 0–3. Return one contribution per shard. Supply the **sum** for each seed. The runner also generates the corresponding `s_square` serial control. Reserve `Serial`, `s_` and the helper name `part` for this mechanism.
- For object and GUI tasks follow the existing `State`/`step` and `ui` examples. Built-in image replays depend on specific buffers and checksums. The report includes images only for selected, unchanged original graphics tasks. Edited and new tasks still receive numerical checks, charts and tables. Adding a new frame capture requires extending the engine's replay and validation code.

## Verify the answers

Compute the result independently for seeds **7, 8, 9, 10 and 11**, in that order. This optional standalone Python check reproduces the two arrays above.

```python
def recurrence(seed):
    state = seed
    total = 0
    for _ in range(50_000):
        state = (state * 48271) % 2147483647
        total += state % 101
    return total

print([recurrence(seed) for seed in range(7, 12)])
print([sum(k*k % 1009 for k in range(seed, seed + 100_000)) for seed in range(7, 12)])
```

The validation block checks all five inputs. The 11 timed blocks use seed 7. The Matrix, Physics, Networks and Learning families allow relative error `1e-8` or absolute error `1e-7`. Other families require exact equality. Independent reference values matter because a mistake in a shared kernel can appear in all six languages. For a new algorithm, also check its domain-specific properties. The study's extra algorithm audits apply only to unchanged original tasks.

## Read, troubleshoot and reproduce a custom report

- **Check the run.** The first page shows the actual counts and a short suite identifier. The PDF recalculates ratios, intervals, resources, family charts and pagination. Each task has six program rows. Serial controls contribute to speedup and stay out of the overall ratios.
- **Find the source.** The result folder includes `data/tasks.json`, `data/expected.json`, `data/suite.json`, `data/workloads.csv` and, for edits or additions, generated sources in `data/custom/src/`. The fingerprint in `suite.json` covers the resolved definitions and answers. Use the workload keys to match different runs because W and S numbers are assigned locally.
- **Fix a failed run.** Check the first error, isolate the changed case with `include` and verify the key, indentation, replacement text, numeric types and answers. A compiler error can indicate unsupported syntax. An answer mismatch names the task, language and seed. Fix the cause and rerun. The launcher requires a complete verified session before generating a finished PDF.
- **Compare like with like.** Use the same kit version and copy a trusted result's `data/tasks.json` beside the other machine's launcher. Compare fingerprints, tool versions, hardware and power conditions. Share the result ZIP after reviewing it for private details. Label custom results separately from the [original study](https://doi.org/10.5281/zenodo.25756460).
