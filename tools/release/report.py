"""Generate one self-contained vector PDF from a validated BloodBench session.

Only Pillow (already used for pixel verification) is needed in addition to
Python. No browser, network, LaTeX, desktop or external fonts are required.
"""
import csv
from datetime import datetime
import json
import math
from pathlib import Path
from statistics import geometric_mean, median
import sys
import zlib

from PIL import Image

LANGS = ("Blood", "C", "C++", "Rust", "Python", "JS")
NAMES = dict(zip(LANGS, (*LANGS[:-1], "JavaScript")))
INK, MUTED, RULE, TINT = "152E43", "496479", "CFDDE3", "EFF5F7"
RED, TEAL, BLUE, WHITE = "AE2645", "00756D", "315C97", "FFFFFF"
W, H = 612, 840
REPOSITORY = "https://github.com/NuclearVenom/BloodBench"
ORCID = "https://orcid.org/0009-0002-3733-9545"
DOI = "https://doi.org/10.5281/zenodo.25756460"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def color(value):
    return " ".join(f"{v/255:.4f}" for v in bytes.fromhex(value))


def fmt(v):
    if v >= 10000 or (v and v < .001):
        return f"{v:.2e}"
    return f"{v:.{3 if v < 10 else 2 if v < 100 else 1}f}"


class Page:
    """Small PDF drawing vocabulary in points, with a top-left origin."""
    def __init__(self, pdf, section, custom=False):
        self.ops = []
        self.images = []
        self.links = []
        pdf.append(self)
        self.rect(34, 26, 4, 15, RED)
        self.text(45, 38, "BLOODBENCH   /   1.1.0", 10, INK, True)
        if custom:
            self.text(205, 38, "CUSTOM RUN", 9, RED, True)
        self.text(331, 38, section.upper(), 9, TEAL, True)
        self.text(547, 38, f"{len(pdf):02d}", 10, MUTED, True)
        self.rect(34, 52, 544, .8, RULE)
        self.footer()

    def footer(self):
        """Credit the study author while keeping the current run's origin clear."""
        self.rect(34, 790, 544, .8, RULE)
        self.text(34, 805, "STUDY AUTHOR", 7.5, MUTED, True)
        self.text(34, 820, "Ranasurya Ghosh", 10, INK, True, 103)
        for x, width, label, uri, value in (
            (143, 173, "GITHUB", REPOSITORY, REPOSITORY.removeprefix("https://")),
            (326, 107, "ORCID", ORCID, ORCID.removeprefix("https://orcid.org/")),
            (443, 135, "ZENODO DOI", DOI, DOI.removeprefix("https://doi.org/")),
        ):
            self.text(x, 805, label, 7.5, MUTED, True)
            self.text(x, 820, value, 9, TEAL, True, width)
            # PDF annotations start at the lower left. Include both lines.
            self.links.append((x-2, H-825, x+width+2, H-795, uri))

    def rect(self, x, y, w, h, fill):
        self.ops.append(f"{color(fill)} rg {x:.3f} {H-y-h:.3f} {w:.3f} {h:.3f} re f")

    def text(self, x, y, s, size=10, fill=INK, bold=False, width=None):
        # Use a conservative upper bound when placing values in table columns.
        s = " ".join(str(s).split())
        units = sum(.28 if c in " .,:;il'|" else .39 if c in "rtf-/()" else
                    .56 if c.isdigit() else .96 if c in "MW@%mw" else
                    .78 if c.isupper() else .62 for c in s)
        limit = width if width is not None else 578 - x
        scale = min(100, 98 * limit / max(.01, units*size))
        encoded = s.encode("cp1252", "replace").hex()
        self.ops.append(f"BT /F{int(bold)} {size} Tf {color(fill)} rg {scale:.1f} Tz "
                        f"1 0 0 1 {x:.3f} {H-y:.3f} Tm <{encoded}> Tj ET")

    def title(self, title, sub):
        self.text(34, 90, title, 24, INK, True)
        self.text(34, 112, sub, 10, MUTED)

    def heading(self, y, s):
        self.text(34, y, s.upper(), 10, TEAL, True)

    def note(self, y, *lines):
        for line in lines:
            self.text(34, y, line, 9.5, MUTED)
            y += 15

    def image(self, path, x, y, width):
        with Image.open(path) as src:
            im = src.convert("RGB")
            w, h = im.size
            self.images.append((w, h, zlib.compress(im.tobytes())))
            height = width*h/w
            self.ops.append(f"q {width} 0 0 {height:.3f} {x} {H-y-height:.3f} cm /I{len(self.images)} Do Q")


def save(pages, dest):
    objects = [b"", b""]
    def add(data):
        objects.append(data if isinstance(data, bytes) else data.encode("ascii"))
        return len(objects)

    def stream(params, data):
        return add(f"<< {params} /Length {len(data)} /Filter /FlateDecode >>\nstream\n".encode()
                   + data + b"\nendstream")

    for font in ("Helvetica", "Helvetica-Bold"):
        add(f"<< /Type /Font /Subtype /Type1 /BaseFont /{font} /Encoding /WinAnsiEncoding >>")
    kids = []
    for page in pages:
        images = []
        for i, (w, h, data) in enumerate(page.images, 1):
            ref = stream(f"/Type /XObject /Subtype /Image /Width {w} /Height {h} "
                         "/ColorSpace /DeviceRGB /BitsPerComponent 8", data)
            images.append(f"/I{i} {ref} 0 R")
        body = stream("", zlib.compress("\n".join(page.ops).encode("ascii")))
        links = []
        for x0, y0, x1, y1, uri in page.links:
            # Hex strings preserve the literal URI without PDF delimiter escaping.
            link = add(f"<< /Type /Annot /Subtype /Link /Rect [{x0} {y0} {x1} {y1}] "
                       f"/Border [0 0 0] /A << /S /URI /URI <{uri.encode('ascii').hex()}> >> >>")
            links.append(f"{link} 0 R")
        ref = add(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W} {H}] /Contents {body} 0 R "
                  f"/Annots [{' '.join(links)}] "
                  "/Resources << /Font << /F0 3 0 R /F1 4 0 R >> "
                  f"/XObject << {' '.join(images)} >> >> >>")
        kids.append(f"{ref} 0 R")
    objects[0] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objects[1] = f"<< /Type /Pages /Count {len(kids)} /Kids [{' '.join(kids)}] >>".encode()
    info = add("<< /Title (BloodBench | Local benchmark results) /Creator (BloodBench 1.1.0) >>")
    tmp = dest.with_suffix(".pdf.tmp")
    with tmp.open("wb") as f:
        f.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = []
        for i, obj in enumerate(objects, 1):
            offsets.append(f.tell())
            f.write(f"{i} 0 obj\n".encode() + obj + b"\nendobj\n")
        pos = f.tell()
        f.write(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode())
        for off in offsets:
            f.write(f"{off:010d} 00000 n \n".encode())
        f.write((f"trailer\n<< /Root 1 0 R /Size {len(objects)+1} /Info {info} 0 R >>\n"
                 f"startxref\n{pos}\n%%EOF\n").encode())
    tmp.replace(dest)


def report(folder, dest, environment=None):
    folder, dest = Path(folder), Path(dest)
    data = folder/"data"
    def rows(name):
        with (data/name).open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    def load(path):
        return json.loads(path.read_text(encoding="utf-8-sig"))
    stats = rows("summary.csv")
    records = {(r["id"], r["language"]): r for r in stats}
    catalog = rows("workloads.csv")
    workloads = {r["id"]:r for r in catalog}
    by_key = {r["key"]:r["id"] for r in catalog}
    plan = load(data/"suite.json") if (data/"suite.json").exists() else None
    custom = plan is not None and plan["profile"]=="custom"
    if plan:
        check(len(plan["keys"]) == len(catalog) and set(by_key)==set(plan["keys"]),
              "Task selection disagrees with workload catalogue")
    else:
        check(len(catalog)==34, "Missing run configuration for a nonstandard suite")
    all_ids = list(workloads)
    primary = [k for k in all_ids if k.startswith("W")]
    controls = [k for k in all_ids if k.startswith("S")]
    check(primary and len(by_key)==len(catalog)==len(all_ids)==len(controls)+len(primary),
          "Invalid workload catalogue")
    for k in controls:
        key = workloads[k]["key"]
        check(key.startswith("s_") and by_key.get("p_"+key[2:]) in primary,
              "Unmatched serial control "+key)
    programs = len(all_ids)*len(LANGS)
    families = list(dict.fromkeys(workloads[k]["family"] for k in primary))
    family_pages = math.ceil(len(families)/10)
    control_pages = max(1, math.ceil(len(controls)/3))
    first_detail = 3 + control_pages + family_pages
    total_pages = first_detail - 1 + math.ceil(len(all_ids)/2)
    ratios = {(r["comparison"], r["field"]): r for r in rows("ratios.csv")}
    check(len(stats) == programs and set(records) == {(k,l) for k in all_ids for l in LANGS},
          "Missing or duplicate program summaries")
    with (data/"runs.jsonl").open(encoding="utf-8") as f:
        runs = [json.loads(line) for line in f]
    check(len(runs) == 12*programs and
          {(r["block"],r["name"],r["lang"]) for r in runs} ==
          {(b,workloads[k]["key"],l) for b in range(12) for k in all_ids for l in LANGS},
          "Missing, duplicate or unexpected launches")
    run_time = min(r["start"] for r in runs if r["block"] > 0)
    stamp = datetime.fromisoformat(run_time).strftime("%d %b %Y   /   %H:%M UTC")
    windows = "peak_job_commit_MiB" in stats[0]
    mem = "peak_job_commit_MiB" if windows else "RSS_MiB"
    mem_name = "Peak job commit" if windows else "Peak RSS"
    if windows:
        info = load(Path(environment) if environment else folder/"environment.json")
        system = "Windows x64   /   build " + str(info["host"]["build"])
        cpu = info["host"]["cpu"]
        versions = info["versions"]
        toolchain = [versions[x] for x in ("blood","clang","rustc")]
        toolchain += ["Node.js " + versions["node"] + "    /    CPython " + versions["python"]]
    else:
        info = load(data/"host.json")
        system = "Linux x86-64   /   " + info["uname -srvmo"].split()[1]
        cpu = next((line.split(":",1)[1].strip() for line in info["lscpu"].splitlines()
                    if line.startswith("Model name:")), "x86-64-v3")
        toolchain = [info[x].splitlines()[0] for x in
                     ("blood --version","gcc --version","clang --version","rustc -Vv")]
        toolchain += ["Node.js " + info["node --version"].strip() + "    /    " + info["python3 -VV"]]
    def value(k, lang, field):
        v = float(records[k,lang][field])
        check(math.isfinite(v) and v >= 0, "Invalid " + field)
        return v
    def ratio(lang, clock):
        r = ratios[lang+"/C",clock]
        v, low, high = [float(r[c]) for c in ("geometric_ratio","low","high")]
        field = clock + "_ms"
        computed = geometric_mean(value(k,lang,field)/value(k,"C",field) for k in primary)
        check(math.isclose(computed,v,rel_tol=1e-7) and 0 < low <= high < math.inf,
              "Aggregate ratio disagrees with program results")
        return v, low, high
    def middle(lang, field):
        return median(value(k,lang,field) for k in primary)
    pages = []
    def new_page(section):
        return Page(pages,section,custom)
    p = new_page("01    /    Timing")
    p.title("How long did the programs take?", f"{system}     /     {stamp}")
    p.text(34, 134, cpu, 11, INK, True)
    p.rect(34, 153, 544, 81, INK)
    for j,(label,clock) in enumerate((("BLOOD / C    ·    COMPUTATION","body"),
                                      ("BLOOD / C    ·    WHOLE COMMAND","wall"))):
        x = 49 + j*270
        v, lo, hi = ratio("Blood",clock)
        p.text(x,175,label,9,"ABDBD7",True,243)
        p.text(x,213,f"{v:.3f}×",24,WHITE,True,100)
        p.text(x+107,210,f"95%   {lo:.3f} – {hi:.3f}",10,WHITE,False,132)
    p.heading(265, "Elapsed time relative to C")
    p.note(284, "Lower is faster. A ratio of 1.20 means 20% more time. Equal distances represent equal factors.")
    p.rect(34,304,9,9,TEAL)
    p.text(49,312,"Computation",9,INK,True)
    p.rect(135,304,9,9,BLUE)
    p.text(150,312,"Whole command",9,INK,True)
    p.text(415,312,"Ratio     [95% interval]",9,MUTED,True)
    ratios_all = [v for l in LANGS for clock in ("wall","body") for v in ratio(l,clock)]
    left = min(-1,math.floor(math.log2(min(ratios_all))))
    right = max(1,math.ceil(math.log2(max(ratios_all))))
    def pos(x):
        return 131 + 258*(math.log2(x)-left)/(right-left)
    for i in range(left,right+1):
        if i % math.ceil((right-left)/7) and i != 0:
            continue
        x = pos(2**i)
        p.rect(x,342,1.2 if i==0 else .5,264,MUTED if i==0 else RULE)
        p.text(x-6,335,f"{2**i:g}×",8,MUTED,False,29)
    for i,l in enumerate(LANGS):
        y = 357 + 44*i
        p.text(34,y+9,NAMES[l],11,RED if i==0 else INK,True,88)
        for j,(clock,c) in enumerate((("body",TEAL),("wall",BLUE))):
            v,lo,hi = ratio(l,clock)
            h = y + j*15
            p.rect(pos(lo),h-1,pos(hi)-pos(lo),2,c)
            p.rect(pos(v)-3.6,h-3.6,7.2,7.2,c)
            p.text(415,h+3,f"{v:.3f}     [{lo:.3f}, {hi:.3f}]",9,c,True,160)
        p.rect(34,y+29,544,.5,RULE)
    p.heading(641, "Reading this run")
    p.note(661, f"Primary workloads: {len(primary)}   /   Serial controls: {len(controls)}   /   Languages: 6   /   Families: {len(families)}",
           f"Each of the 11 randomized blocks timed {programs:,} fresh commands, for {11*programs:,} timed launches.",
           "The ratios are geometric means of task-level ratios of medians. Serial controls are excluded.",
           "Intervals use 5,000 paired resamples of entire blocks. They reflect variation within this session.",
           "Computation measures the workload call. Whole-command time also includes process startup and exit.")
    if custom:
        p.text(34,745, "Custom suite "+plan["sha256"][:12]+"  /  See data/tasks.json for this run's configuration.",9,RED,True)
    details = f"{first_detail:02d}" if first_detail==total_pages else f"{first_detail:02d}–{total_pages:02d}"
    p.text(34,766,f"Resources   02     |     Families   {control_pages+2:02d}     |     Verification   {first_detail-1:02d}     |     Program data   {details}",9,TEAL,True)

    p = new_page("02    /    Resources")
    p.title("Memory, CPU and build cost", "Each bar summarizes the primary workloads using the median. Each chart has its own scale.")
    for i,(field,label) in enumerate(((mem,mem_name+"  /  MiB"),("CPU_pct","Process CPU  /  %"),
                                      ("build_or_check_ms","Build or check  /  ms"),("cycle_ms","First success  /  ms"))):
        x = 34 + i%2*279
        y = 151 + i//2*184
        p.text(x,y,label,11,TEAL,True,262)
        vals = [middle(l,field) for l in LANGS]
        for j,(l,v) in enumerate(zip(LANGS,vals)):
            t = y+25+21*j
            p.text(x,t,NAMES[l],9,INK,True,65)
            p.rect(x+70,t-7,135,7,TINT)
            p.rect(x+70,t-7,135*v/max(.000001,max(vals)),7,RED if not j else BLUE)
            p.text(x+212,t,fmt(v),9,INK,False,49)
    for start in range(0,len(controls),3):
        group = controls[start:start+3]
        if start:
            p = new_page("02    /    Resources")
            p.title("Additional worker comparisons", "Speedups relative to the same four shards evaluated sequentially.")
            p.note(177,*[f'{k}   /   {workloads[k]["name"]}   /   {workloads[k]["description"]}' for k in group])
        p.heading(513, "Parallel speedup    /    serial time divided by four-worker time")
        labels = [workloads[k]["name"] for k in group]
        for j,label in enumerate(labels):
            x = 144+j*144
            p.text(x,536,label,10,INK,True,136)
            p.text(x,551,"Call       /       Command",8,MUTED,False,136)
        for i,l in enumerate(LANGS):
            y = 574+i*20
            if i%2==0:
                p.rect(34,y-13,544,19,TINT)
            p.text(40,y,NAMES[l],9,INK,True)
            for j,k in enumerate(group):
                for col,field in enumerate(("body_ms","wall_ms")):
                    v = value(k,l,field)/value(by_key["p_"+workloads[k]["key"][2:]],l,field)
                    p.text(144+144*j+col*55,y,f"{v:.2f}×",9,TEAL if v>1 else MUTED,True,54)
    if not controls:
        p.heading(521,"Single-worker comparisons")
        p.note(547,"This selection contains no serial controls. Add a Threads task to measure parallel speedup.",
               "The program tables list elapsed time, CPU time and memory for each language separately.")
    p.note(708,"A speedup above 1 means the four-worker program finished sooner than its matched serial control." if controls
           else "Speedups require a matched four-worker and serial pair.",
           "CPU uses one logical processor as 100%. Concurrent work can exceed 100%.",
           "Linux peak resident memory and Windows peak committed job memory measure different resources.",
           "Build includes a syntax check for Python and JavaScript. First success includes generation, build and",
           "one smoke run. These automated durations do not measure human programming time.")

    for start in range(0,len(families),10):
        p = new_page("03    /    Workloads")
        p.title("Which tasks changed the picture?", "Each cell shows a geometric mean of median times divided by C on the same tasks.")
        for j,field in enumerate(("body_ms","wall_ms")):
            top = 146+j*310
            p.heading(top,"Computation" if j==0 else "Whole command")
            for a,l in enumerate(LANGS):
                p.text(144+73*a,top+22,NAMES[l],9,INK,True,67)
            for i,family in enumerate(families[start:start+10]):
                ks = [k for k in primary if workloads[k]["family"] == family]
                y = top+46+23*i
                p.text(34,y,family+"  ("+str(len(ks))+")",9,INK,True,101)
                for a,l in enumerate(LANGS):
                    x = 139+73*a
                    r = geometric_mean(value(k,l,field)/value(k,"C",field) for k in ks)
                    bg,fg = (("DBF0EB",TEAL) if r < .95 else ("FBE4E8",RED) if r > 1.05 else (TINT,INK))
                    p.rect(x,y-14,70,21,bg)
                    p.text(x+5,y,f"{r:.2f}×",9,fg,True,61)
        p.note(746, "Green means over 5% less time than C. Rose means over 5% more time. Brackets give task counts.",
               "The 5% band is a visual guide, not a statistical test. Serial controls are excluded.")


    p = new_page("04    /    Verification")
    renders = plan["renders"] if plan else ["spheres","torus","terrain"]
    screens = plan["screens"] if plan else ["panel","grid","scroll"]
    frames = [(k,k+"_blood") for k in renders]+[(k,k) for k in screens]
    p.title("Images and toolchain" if frames else "Verification and toolchain",
            "Checks are performed outside timed trials. The validation block uses seeds 7 through 11.")
    for i,(key,filename) in enumerate(frames):
        x, y = 34+185*(i%3),148+175*(i//3)
        p.image(folder/"checks"/(filename+".png"),x,y,174)
        p.text(x,y+133,workloads[by_key[key]]["name"],10,INK,True,173)
    if not frames:
        p.heading(171,"Numerical verification")
        p.note(196,"No original image checks apply to this selection.",
               "Generated programs are checked against their task answers and across languages.",
               "The result archive records the selected tasks, source checksums and input-specific answers.")
    if custom:
        p.heading(472, "Custom suite    /    "+plan["sha256"][:12])
        p.note(492, f'Edited: {len(plan["edited"])}   /   Added: {len(plan["added"])}   /   Omitted originals: {len(plan["excluded"])}',
               "Only selected, unchanged graphics tasks supply images. Task IDs are local to this run.")
    else:
        p.note(471,"The upper frames come from Blood. The suite compares every pixel across all six languages.",
               "The lower row shows offscreen SDL interface tests with synthetic events. Display latency is excluded.")
    p.heading(523, "Machine and tools")
    for i,line in enumerate([system+"    /    "+cpu]+toolchain):
        p.text(34,546+20*i,str(line).strip()[:104],9.5,INK)
    p.heading(689, "Scope")
    p.note(711, "Results apply to these implementations, compiler settings and machine conditions. Background work,",
           "thermal limits and power settings can affect timings. These synthetic tasks do not represent all uses",
           "of a language. Compare operating systems separately. See data/ for launch records and quartiles.",
           "The study DOI identifies the benchmark methodology. This PDF describes a separate local run.")

    for start in range(0,len(all_ids),2):
        p = new_page("05    /    Program data")
        for slot,k in enumerate(all_ids[start:start+2]):
            top = 84 + slot*337
            w = workloads[k]
            key = w["key"]
            origin = "p_"+key[2:] if key.startswith("s_") else key
            tag = ""
            if custom:
                kind = "ADDED" if origin in plan["added"] else "EDITED" if origin in plan["edited"] else "ORIGINAL"
                tag = "   /   "+key+"   /   "+kind
            p.text(34,top,k+"    /    "+w["family"].upper()+tag,10,TEAL,True)
            p.text(34,top+28,w["name"],18,INK,True)
            p.text(34,top+48,w["description"],9.5,MUTED)
            cols = [(113,"Call","body_ms"),(175,"Wall","wall_ms"),(239,"MiB",mem),
                    (296,"CPU %","CPU_pct"),(353,"CPU ms","CPU_ms"),
                    (414,"Build","build_or_check_ms"),(474,"Cycle","cycle_ms"),
                    (536,"Lines","nonblank_lines")]
            p.rect(34,top+66,544,23,INK)
            p.text(40,top+81,"Language",9,WHITE,True)
            for x,title,_ in cols:
                p.text(x,top+81,title,8.5,WHITE,True)
            for i,l in enumerate(LANGS):
                y = top+106+i*23
                if i%2==0:
                    p.rect(34,y-15,544,22,TINT)
                p.text(40,y,NAMES[l],9,RED if not i else INK,True,70)
                for x,_,field in cols:
                    v = value(k,l,field)
                    p.text(x,y,str(int(v)) if field=="nonblank_lines" else fmt(v),9,INK,False,52)
            for i,field in enumerate(("body_ms","wall_ms")):
                y = top+264+22*i
                q = value(k,"Blood",field)/value(k,"C",field)
                p.text(34,y,"Blood / C    " + ("call" if not i else "wall"),9,MUTED,True,110)
                p.rect(152,y-6,290,4,RULE)
                p.rect(296,y-12,1,16,INK)
                p.rect(293+144*(q-1)/(q+1),y-8,8,8,TEAL if q<1 else RED)
                p.text(462,y,f"{q:.3f}×",10,INK,True,110)
        p.note(735, "Call and wall are median elapsed milliseconds. CPU ms is user plus system time. MiB shows "+mem_name.lower()+".",
               "Build and cycle are single measurements in milliseconds. Lines counts nonblank source lines.",
               "The marker is left of center when Blood takes less time than C. Position uses (ratio - 1) / (ratio + 1).")
    check(len(pages)==total_pages,"Report pagination error")
    save(pages, dest)
    print(f"Report generated: {dest.name} ({len(pages)} pages)", flush=True)


if __name__ == "__main__":
    report(*sys.argv[1:])
