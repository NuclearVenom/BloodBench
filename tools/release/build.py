"""Build both source kits without modifying the checksummed study materials."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DIST = ROOT/"dist"
STUDY = ROOT/"study"
VERSION = "1.1.0"
REPORT = "BloodBench-results.pdf"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files(folder):
    return sorted(p for p in folder.rglob("*") if p.is_file())


def verify(root, name):
    for line in (root/name).read_text(encoding="utf-8").splitlines():
        sha, path = line.split("  ",1)
        if digest(root/path) != sha:
            raise ValueError("File does not match its manifest: "+path)


def manifest(root, name):
    lines = [digest(p)+"  "+p.relative_to(root).as_posix() for p in files(root)]
    (root/name).write_bytes(("\n".join(lines)+"\n").encode())
    verify(root,name)


def patch(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Archived runner changed at "+old)
    return text.replace(old,new)


def dynamic_suite(suite):
    """Adapt only packaged copies of the archived analysis and validation drivers."""
    shutil.copyfile(HERE/"customize.py",suite/"customize.py")
    if not (suite/"expected.json").is_file():
        shutil.copyfile(STUDY/"windows-kit"/"suite"/"expected.json",suite/"expected.json")
    for name in ("analysis.py","verify_data.py"):
        path = suite/name
        text = path.read_text()
        text = text.replace("204","(len(tasks)*len(langs))").replace("2448","(12*len(tasks)*len(langs))")
        text = text.replace("==34","==len(tasks)")
        if name=="verify_data.py":
            text = text.replace("==18","==len(suite_info['renders'])*6")
            text = text.replace("for case in ['spheres','torus','terrain']", "for case in suite_info['renders']")
            text = patch(text, "xx=records('runs')", """suite_info=json.loads(Path('data/suite.json').read_text())
answers=json.loads(Path('expected.json').read_text())
assert set(answers)==set(tasks)
xx=records('runs')
for row in xx:
    for i,v in enumerate(row['values']):
        ref=answers[row['name']][i]
        if not close(row['name'],v,ref):
            raise ValueError(f"{row['name']} {row['lang']} seed {7+i}: got {v}, expected {ref}")""")
        path.write_bytes(text.encode())
    path = suite/"trials.py"
    text = patch(path.read_text(), "for key in ('escape','paths','primes'):",
                 "for key in (n[2:] for n in tasks if n.startswith('s_')):")
    text = patch(text, "    expected={}", """    expected={}
    answers=json.loads(Path('expected.json').read_text())""")
    text = patch(text, "                log('runs',d)", """                for offset,v in enumerate(d['values']):
                    target=answers[name][offset]
                    if not close(name,v,target):
                        raise ValueError(f'{name} {l} seed {7+offset}: got {v}, expected {target}')
                log('runs',d)""")
    path.write_bytes(text.encode())
    path = suite/"audit.py"
    text = patch(path.read_text(), "def check(n,v):", """plan=json.loads(Path('data/suite.json').read_text())
originals=set(tasks)-set(plan['added'])-set(plan['edited'])
def check(n,v):
    if n not in originals:return""")
    for loop in ("for n in ['spheres','torus','terrain']:", "for n in ('panel','grid','scroll'):",
                 "for n,count in [('xorfit',4000),('means',24),('ridge',48),('svm',20)]:",
                 "for n in ['gravity','reaction','wave']:"):
        text = patch(text,loop,loop+"\n        if n not in originals:continue")
    path.write_bytes(text.encode())
    path = suite/"pixels.py"
    text = patch(path.read_text(), "renders=['spheres','torus','terrain']",
                 "renders=json.loads(Path('data/suite.json').read_text())['renders']")
    path.write_bytes(text.replace("Pixels {len(hashes)} 18 ", "Pixels {len(hashes)} {len(renders)*6} ").encode())


def windows(root):
    src, engine = STUDY/"windows-kit", root/"engine"
    verify(src, "SOURCE_SHA256.txt")
    for row in (src/"SOURCE_SHA256.txt").read_text().splitlines():
        name = row.split("  ",1)[1]
        if name.startswith("tests/") or name.endswith(".cmd") and not name.startswith("runtime/"):
            continue
        if name in ("README.md", "START-HERE.txt"):
            continue
        (engine/name).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src/name,engine/name)
    # Use .NET directly so verification does not depend on Get-FileHash autoload.
    startup = engine/"runtime"/"start.cmd"
    cmd = patch(startup.read_text(), "(Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash",
                "[BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash("
                "[IO.File]::ReadAllBytes($file))).Replace('-','')")
    startup.write_bytes(cmd.replace("\n","\r\n").encode("ascii"))
    shutil.copyfile(HERE/"report.py",engine/"suite"/"report.py")
    # A current MSVC STL may reject an otherwise working older Clang.
    wt = engine/"windows_tools.py"
    detection = patch(wt.read_text(encoding="utf8"), "            clang=d", r"""            if env:
                cmd=[str(d/'clang.exe'),'--driver-mode=g++','--target=x86_64-pc-windows-msvc',
                     '-std=c++20','-fsyntax-only','-x','c++','-']
                test=sp.run(cmd,input=b'#include <vector>\n',env=env,capture_output=True,timeout=40)
                if test.returncode:
                    lines=test.stderr.decode('utf-8','replace').splitlines()
                    reason=next((s for s in lines if 'error:' in s),'C++ headers incompatible')
                    print('  Skipping',d,reason)
                    continue
            clang=d""")
    wt.write_bytes(detection.encode())
    runner = engine/"runner.py"
    text = runner.read_text(encoding="utf-8")
    text = patch(text, "output=here/'results'", "output=here.parent/'results'")
    text = patch(text, "kit='native-windows-3'", "kit='BloodBench-1.1.0'")
    text = patch(text, "                py('verify_data.py')", """                py('verify_data.py')
                checkpoint()
                echo('Writing the PDF from this session...')
                py('report.py',str(work),str(dest/'BloodBench-results.pdf'),str(dest/'environment.json'))""")
    text = patch(text, "FULL RUN COMPLETE. Send this ZIP back in the chat.",
                 "FULL RUN COMPLETE. Results and PDF saved locally.")
    text = patch(text, "        echo(str(package))",
                 "        if ok and not quick:echo(str(dest/'BloodBench-results.pdf'))\n        echo(str(package))")
    text = patch(text, "    try:os.startfile(str(output))",
                 "    try:\n        if os.environ.get('BBNOPAUSE')!='1':os.startfile(str(dest))")
    text = patch(text, "            py('execute.py','probe')", """            py('execute.py','probe')
            py('customize.py',str(here.parent))
            plan=json.loads((work/'data/suite.json').read_text())
            status.update(profile=plan['profile'],programs=plan['programs'],suite_sha256=plan['sha256'])
            info.update(reference_sha256=sha(work/'expected.json'),workloads_sha256=sha(work/'workloads.py'))""")
    text = patch(text, "else '204'", "else str(plan['programs'])")
    text = patch(text, "including all 204 programs.", "including the 204 original programs.")
    text = patch(text, "    verify_source(bar)", """    verify_source(bar)
    sp.run([sys.executable,'-B','-X','utf8','customize.py',str(here.parent),'--check'],
           cwd=here/'suite',check=True)""")
    runner.write_bytes(text.encode("utf-8"))
    notes = engine/"RESULTS.md"
    body = notes.read_text(encoding="utf-8").replace("A full study has","The standard suite has")
    body = body.replace("## Data files", """## Task selection

The counts below describe the standard suite. Check data/suite.json for the active tasks and suite fingerprint. Custom runs save the input in data/tasks.json, reference answers in data/expected.json and regenerated sources for edits and additions under data/custom/src. Each task or serial control contributes six programs, six validation launches and 66 timed launches. Only unchanged original graphics tasks have image checks.

## Data files""").replace(" The quick test logs 24 single-input runs.", "")
    notes.write_bytes(body.encode("utf-8"))
    dynamic_suite(engine/"suite")
    execute = engine/"suite"/"execute.py"
    execute.write_bytes(execute.read_bytes().replace(b"paper reference", b"active task reference"))
    cmd = (HERE/"Run-Benchmarks.cmd").read_text().replace("\n","\r\n")
    (root/"Run-Benchmarks.cmd").write_bytes(cmd.encode("ascii"))
    manifest(engine,"SOURCE_SHA256.txt")


def linux(root):
    src, engine = STUDY/"linux", root/"engine"
    verify(src, "SHA256SUMS")
    engine.mkdir()
    names = ("bench.py develop.py emit.py workloads.py inventory.py trials.py pixels.py audit.py "
             "verify_data.py screen.c measure.c package.json package-lock.json setup.sh").split()
    for name in names:
        shutil.copyfile(src/name,engine/name)
    shutil.copytree(src/"src",engine/"src",ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
    # Historical drafting markers are not measurements taken on the new machine.
    text = (src/"analysis.py").read_text()
    text = text[:text.index("    times=records('marks')")] + text[text.index("    seq=records('runs')"):]
    text = patch(text, ",shared=writing[n]", "")
    text = patch(text, ",'shared_interval_s'", "")
    (engine/"analysis.py").write_bytes(text.encode())
    for name in ("session.py","report.py"):
        shutil.copyfile(HERE/name,engine/name)
    (root/"Run-Benchmarks.sh").write_bytes((HERE/"Run-Benchmarks.sh").read_text().encode())
    dynamic_suite(engine)
    manifest(root,"SHA256SUMS")


def package(osname):
    name = f"BloodBench-{VERSION}-{osname}-x64"
    path = DIST/(name+".zip")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)/name
        root.mkdir()
        shutil.copyfile(ROOT/"CITATION.cff",root/"CITATION.cff")
        shutil.copyfile(HERE/"START-HERE.txt",root/"START-HERE.txt")
        shutil.copyfile(HERE/"CUSTOMIZING.md",root/"CUSTOMIZING.md")
        shutil.copytree(HERE/"examples",root/"examples")
        (windows if osname == "Windows" else linux)(root)
        # This is the user's editable input, outside the engine integrity manifest.
        shutil.copyfile(HERE/"tasks.json",root/"tasks.json")
        if len(list((root/"engine"/"src").glob("*/main.*"))) != 204:
            raise ValueError("Missing programs")
        with zipfile.ZipFile(path,"w") as archive:
            for f in files(root):
                if f.suffix == ".py":
                    compile(f.read_bytes(),str(f),"exec")
                entry = zipfile.ZipInfo(f.relative_to(root.parent).as_posix(), (2026,12,30,0,0,0))
                entry.create_system = 3
                entry.external_attr = (0o100755 if f.suffix == ".sh" else 0o100644) << 16
                archive.writestr(entry, f.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        with zipfile.ZipFile(path) as z:
            if z.testzip() is not None:
                raise ValueError("Archive integrity failure")
    print(path.name, digest(path), flush=True)
    return path


def test_archives(archives):
    """Check extracted files and run the offline tests against the packaged runner."""
    with tempfile.TemporaryDirectory(prefix="BloodBench packaging ") as tmp:
        for platform, archive in archives.items():
            with zipfile.ZipFile(archive) as z:
                z.extractall(tmp)
            root = Path(tmp)/archive.stem
            engine = root/"engine"
            verify(root if platform=="Linux" else engine,
                   "SHA256SUMS" if platform=="Linux" else "SOURCE_SHA256.txt")
            assert len(list(engine.glob("src/*/main.*"))) == 204
            assert not (root/"results").exists()
            assert not list(engine.rglob("runs.jsonl"))
            assert not list(engine.rglob("*.pdf"))
            assert len(list(root.glob("Run-Benchmarks.*"))) == 1
            suite = engine/"suite" if platform=="Windows" else engine
            for example in ("short","expanded"):
                shutil.copyfile(root/"examples"/(example+".json"),root/"tasks.json")
                subprocess.run([sys.executable,"-B","customize.py",str(root),"--check"],cwd=suite,check=True)
            shutil.copyfile(HERE/"tasks.json",root/"tasks.json")
            if platform=="Windows":
                shutil.copytree(STUDY/"windows-kit"/"tests",engine/"tests")
                subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-v"],
                               cwd=engine,check=True)
            else:
                assert (root/"Run-Benchmarks.sh").read_bytes().startswith(b"#!/usr/bin/env bash\n")


def native(archive, example="standard"):
    from validate import inspect
    # Test an extracted kit, including a path containing spaces.
    with tempfile.TemporaryDirectory(prefix="BloodBench test ") as tmp:
        with zipfile.ZipFile(archive) as z:
            z.extractall(tmp)
        folder = Path(tmp)/archive.stem
        if example != "standard":
            shutil.copyfile(folder/"examples"/(example+".json"),folder/"tasks.json")
        print("Testing",example,"from",archive.name, flush=True)
        cmd = (["cmd.exe","/d","/c","Run-Benchmarks.cmd","--no-pause"] if sys.platform == "win32"
               else ["bash","Run-Benchmarks.sh"])
        subprocess.run(cmd,cwd=folder,stdin=subprocess.DEVNULL,check=True)
        result, = (folder/"results").glob("*.zip")
        with zipfile.ZipFile(result) as z:
            assert z.testzip() is None and not any(n.endswith(".local.log") for n in z.namelist())
            extracted = Path(tmp)/"check"
            z.extractall(extracted)
        out = extracted/result.stem
        state = json.loads((out/"status.json").read_text())
        assert state["status"]=="complete" and state["mode"]=="full"
        verify(out,"SHA256SUMS")
        plan = json.loads((out/"data/suite.json").read_text())
        programs = {"standard":204,"short":36,"expanded":210}[example]
        profile = "standard" if example=="standard" else "custom"
        assert plan["programs"]==state["programs"]==programs
        assert plan["profile"]==state["profile"]==profile
        assert plan["sha256"]==state["suite_sha256"]
        assert json.loads((out/"data/tasks.json").read_text())==json.loads((folder/"tasks.json").read_text())
        assert len((out/"data/runs.jsonl").read_bytes().splitlines())==12*programs
        if profile=="custom":
            assert plan["added"]==["square_sum"] and plan["edited"]==["lcg"]
            assert len(list((out/"data/custom/src").glob("*/main.*")))==12
        inspect(out/REPORT)
        print("Full run verified, including result folder, ZIP and PDF.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", help="Check both kits and replay archived data")
    parser.add_argument("--native", action="store_true", help="Run a fresh full benchmark from this platform's kit")
    parser.add_argument("--example", choices=("standard","short","expanded"),default="standard",
                        help="Choose a task plan for the native test")
    args = parser.parse_args()
    DIST.mkdir(exist_ok=True)
    archives = {platform:package(platform) for platform in ("Linux","Windows")}
    (DIST/"SHA256SUMS").write_bytes("".join(digest(a)+"  "+a.name+"\n" for a in archives.values()).encode())
    if args.test:
        from validate import fixtures
        from test_plans import check_plans
        test_archives(archives)
        check_plans()
        fixtures()
        if sys.platform != "win32":
            subprocess.run(["bash","-n",HERE/"Run-Benchmarks.sh"],check=True)
    if args.native:
        native(archives["Windows" if sys.platform=="win32" else "Linux"],args.example)
