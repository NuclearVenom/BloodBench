"""Linux orchestration. Invoke only from Run-Benchmarks.sh, inside a fresh work directory."""
from datetime import datetime, timezone
import hashlib
import os
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

from report import report


def stamp():
    return datetime.now(timezone.utc)


def run(script, total=0):
    if not total:
        subprocess.run([sys.executable, "-u", script], check=True)
        return
    step = 0
    with subprocess.Popen([sys.executable, "-u", script], text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT) as p:
        for line in p.stdout:
            if script == "develop.py" and " build " in line or (
                    script == "trials.py" and line.split(" ",1)[0].isdigit()):
                step += 1
                n = min(25, step*25//total)
                print(f"\r[{'#'*n}{'.'*(25-n)}] {step:>3}/{total}   {line.strip()[:46]:46}", end="", flush=True)
            else:
                print("\n"+line.rstrip(), flush=True)
        print()
        if p.wait():
            raise RuntimeError(script+" failed, see the preceding output")


def session(root):
    subprocess.run([sys.executable,"-B","customize.py",str(root)],check=True)
    suite = json.loads(Path("data/suite.json").read_text())
    programs = suite["programs"]
    name = "Blood-Linux-full-"+stamp().strftime("%Y%m%d-%H%M%SZ")
    dest = root/"results"/name
    dest.mkdir()
    status = dict(mode="full", kit="BloodBench-1.1.0", status="incomplete",
                  profile=suite["profile"],programs=programs,suite_sha256=suite["sha256"],
                  started_utc=stamp().isoformat(), blocks=11, workers=4)
    def checkpoint():
        (dest/"status.json").write_text(json.dumps(status,indent=2)+"\n")
    checkpoint()
    print("New results:", dest)
    try:
        run("inventory.py")
        print("[4/6] Building and smoke-testing all workloads")
        run("develop.py",programs)
        if len(Path("data/development.jsonl").read_text().splitlines()) != programs:
            raise RuntimeError("Build failed. Inspect data/diagnostics.jsonl before rerunning.")
        for src in Path("src").glob("*/main.*"):
            custom = Path("reference")/src.parent.name/src.name
            ref = custom if custom.exists() else root/"engine"/src
            if ref.read_bytes() != src.read_bytes():
                raise RuntimeError("Source mismatch: "+str(src))
        subprocess.run([sys.executable,"audit.py"],env={**os.environ,"OPENBLAS_NUM_THREADS":"1"},check=True)
        print("[5/6] One validation block and eleven timing blocks (six launches per task)")
        run("trials.py",12*len(suite["keys"]))
        print("[6/6] Checking pixels and records, computing intervals and writing PDF")
        run("pixels.py")
        run("analysis.py")
        run("verify_data.py")
        report(Path.cwd(), dest/"BloodBench-results.pdf")
    finally:
        for sub in ("data", "checks"):
            if Path(sub).is_dir():
                shutil.copytree(sub,dest/sub)
        shutil.copyfile(root/"SHA256SUMS", dest/"source-checksums.txt")
    status.update(status="complete",finished_utc=stamp().isoformat())
    checkpoint()
    def files():
        return sorted(p for p in dest.rglob("*") if p.is_file())
    lines = [hashlib.sha256(f.read_bytes()).hexdigest()+"  "+f.relative_to(dest).as_posix() for f in files()]
    (dest/"SHA256SUMS").write_text("\n".join(lines)+"\n")
    tmp = dest.with_suffix(".partial")
    with zipfile.ZipFile(tmp,"w",zipfile.ZIP_DEFLATED) as z:
        for f in files():
            z.write(f,f.relative_to(dest.parent))
    with zipfile.ZipFile(tmp) as z:
        if z.testzip() is not None:
            raise ValueError("Result ZIP failed validation")
    tmp.replace(dest.with_suffix(".zip"))
    print("\nCOMPLETE\nRead:", dest/"BloodBench-results.pdf", "\nArchive:", dest.with_suffix(".zip"))


if __name__ == "__main__":
    session(Path(sys.argv[1]))
