"""Resolve a task plan in a new work directory, never in the frozen study."""
import ast
import hashlib
import json
import math
import os
from pathlib import Path
import re
import runpy
import shutil
import sys

RENDERS = ("spheres", "torus", "terrain")
SCREENS = ("panel", "grid", "scroll")


def need(ok, message):
    if not ok:
        raise ValueError("tasks.json: " + message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate field " + key)
        result[key] = value
    return result


def read_plan(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def label(value, limit, key):
    need(isinstance(value, str) and value.isascii() and value.isprintable() and
         value.strip() == value and 0 < len(value) <= limit and value[0] not in "=+-@",
         f"{key} must have 1 to {limit} printable ASCII characters, without spaces at either end")
    return value


def validate_kernel(body, threaded):
    try:
        nodes = ast.parse(body).body
    except SyntaxError as error:
        raise ValueError(f"tasks.json: kernel line {error.lineno}: {error.msg}") from error
    need(nodes and all(isinstance(n,ast.FunctionDef) and not n.decorator_list for n in nodes),
         "supply function definitions in the shared workload language")
    names = {n.name for n in nodes}
    need(len(names)==len(nodes) and "part" not in names, "use unique function names and reserve part for serial controls")
    kernels = [n for n in nodes if n.name == "kernel"]
    args = ["seed","shard"] if threaded else ["seed"]
    need(len(kernels)==1 and [a.arg for a in kernels[0].args.args] == args,
         "expected def kernel("+", ".join(args)+")")
    for fn in nodes:
        need(not (fn.args.defaults or fn.args.kwonlyargs or fn.args.vararg or fn.args.kwarg or
                  fn.args.posonlyargs), "use positional parameters without defaults")
        for n in ast.walk(fn):
            if isinstance(n,ast.While):
                need(not n.orelse, "while with else is unsupported")
            if isinstance(n,ast.For):
                need(isinstance(n.iter,ast.Call) and isinstance(n.iter.func,ast.Name)
                     and n.iter.func.id=="range" and len(n.iter.args) in (1,2) and not n.orelse,
                     "use range(stop) or range(start, stop)")
            if isinstance(n,ast.UnaryOp):
                need(isinstance(n.op,ast.USub), "only unary minus is supported")
            if isinstance(n,ast.Compare):
                need(len(n.ops)==1, "split chained comparisons")
            if isinstance(n,ast.Assign):
                need(len(n.targets)==1, "assign one target at a time")
            if isinstance(n,ast.Call):
                need(not n.keywords, "use positional arguments")
            if isinstance(n,ast.Constant):
                need(type(n.value) in (float,int) and math.isfinite(n.value),
                     "use finite numeric literals only")


def resolve(plan, stock, expected):
    need(isinstance(plan,dict) and not (plan.keys()-{"include","exclude","changes"}),
         "use only include, exclude and changes")
    primary = [k for k in stock if not k.startswith("s_")]
    include, exclude = plan.get("include"), plan.get("exclude", [])
    if include is None:
        include = primary
    for values in (include, exclude):
        need(isinstance(values,list) and all(k in primary for k in values) and
             len(set(values))==len(values), "select unique, existing primary keys only")
    selected = set(include)-set(exclude)
    tasks = {k:v for k,v in stock.items() if k in selected or
             (k.startswith("s_") and "p_"+k[2:] in selected)}
    refs = {k:expected[k] for k in tasks}
    changes = plan.get("changes",[])
    need(isinstance(changes,list), "changes must be a list")
    edited, added = [], []
    for row in changes:
        need(isinstance(row,dict) and not (row.keys()-{"add","edit","title","description","family",
             "kernel","replace","expected"}) and (("edit" in row) != ("add" in row)),
             "each change must have either edit or add and only documented fields")
        edit = "edit" in row
        key = row["edit" if edit else "add"]
        need(isinstance(key,str) and re.fullmatch("[a-z][a-z0-9_]{0,30}",key)
             and not key.startswith("s_") and not re.fullmatch("con|prn|aux|nul|com[1-9]|lpt[1-9]",key),
             "invalid primary key "+str(key))
        need(key not in edited+added, "duplicate change for "+key)
        need(key in selected if edit else key not in stock, "unknown, excluded or duplicate key "+key)
        old = stock.get(key,(None,None,None,None))
        family = label(row.get("family",old[0]),22,"family")
        title = label(row.get("title",old[1]),50,"title")
        detail = label(row.get("description"),122,"description")
        need(family!="Serial" and (family=="Threads")==key.startswith("p_"),
             "reserve Serial for automatic controls and p_ for Threads")
        if "replace" in row:
            repl = row["replace"]
            need(edit and "kernel" not in row and isinstance(repl,dict) and repl,
                 "replace needs an existing kernel and a nonempty mapping")
            body = old[3]
            for search, replacement in repl.items():
                need(search and body.count(search)==1 and isinstance(replacement,str),
                     "each replacement must match exactly once in "+key)
                body = body.replace(search,replacement)
        else:
            lines = row.get("kernel")
            need(isinstance(lines,list) and all(isinstance(s,str) for s in lines),
                 "kernel must be a list of indented source lines")
            body = "\n".join(lines)+"\n"
        validate_kernel(body, family=="Threads")
        values = row.get("expected")
        need(isinstance(values,list) and len(values)==5 and all(type(v) in (int,float)
             and math.isfinite(v) for v in values), key+" needs five numeric answers for seeds 7 through 11")
        tasks[key] = (family,title,detail,body)
        refs[key] = values
        (edited if edit else added).append(key)
        if family == "Threads":
            control = "s_"+key[2:]
            need(body.count("def kernel(")==1, "use def kernel(seed, shard) for Threads")
            serial = body.replace("def kernel(","def part(") + (
                "\ndef kernel(seed):\n    return part(seed,0)+part(seed,1)+part(seed,2)+part(seed,3)\n")
            tasks[control] = ("Serial",title,detail,serial)
            refs[control] = values
    need(tasks, "select or add at least one primary workload")
    originals = [k for k in selected if k not in edited]
    profile = "custom" if added or edited or selected!=set(primary) else "standard"
    info = dict(profile=profile, keys=list(tasks), added=added, edited=edited,
                excluded=[k for k in primary if k not in selected],
                renders=[k for k in RENDERS if k in originals],
                screens=[k for k in SCREENS if k in originals],
                programs=len(tasks)*6, blocks=11)
    signature = json.dumps([list(tasks.items()),refs],sort_keys=True,separators=(",",":"))
    info["sha256"] = hashlib.sha256(signature.encode()).hexdigest()
    return tasks, refs, info


def write(path, value):
    Path(path).write_text(json.dumps(value,indent=2)+"\n", encoding="utf8", newline="\n")


def main(root):
    plan = read_plan(root/"tasks.json")
    stock = runpy.run_path("workloads.py")["tasks"]
    tasks, refs, info = resolve(plan,stock,read_plan(Path("expected.json")))
    if "--check" in sys.argv:
        # Test translation before downloading tools. Never write into the source kit.
        sys.path.insert(0,str(Path.cwd()))
        import emit
        emit.tasks = tasks
        for key in tasks:
            if key not in stock or tasks[key]!=stock[key]:
                for lang in emit.langs:
                    try:
                        emit.generate(key,lang)
                    except Exception as error:
                        raise ValueError(f"tasks.json: cannot translate {key} to {lang}: {error}") from error
        print("Task plan verified:",info["profile"],info["programs"],"programs")
        return
    Path("workloads.py").write_text("tasks = "+repr(tasks)+"\n",encoding="utf8")
    write("expected.json",refs)
    write("data/tasks.json",plan)
    write("data/suite.json",info)
    write("data/expected.json",refs)
    from emit import langs, output
    changed = info["added"]+info["edited"]
    changed += ["s_"+k[2:] for k in changed if k.startswith("p_")]
    if changed:
        # Recreate reference sources separately before any measured generation.
        work = Path.cwd()
        reference = work/"data"/"custom"
        reference.mkdir()
        try:
            os.chdir(reference)
            for key in changed:
                for lang in langs:
                    output(key,lang)
        finally:
            os.chdir(work)
        shutil.copytree(reference/"src",work/"reference",dirs_exist_ok=True)
    print(f'{info["profile"].upper()} suite {info["sha256"][:12]}: {info["programs"]} programs')


if __name__ == "__main__":
    main(Path(sys.argv[1]))
