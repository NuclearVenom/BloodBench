"""Untimed frame dump. Recompile temporary copies only, changing no raster calculations."""
from develop import *
import struct
from PIL import Image
renders=['spheres','torus','terrain']
dir=Path('frame-replay').resolve();dir.mkdir(exist_ok=True)
out=Path('checks');out.mkdir(exist_ok=True)
hashes={}
for n in renders:
    width,height=(192,128) if n=='torus' else (256,168)
    count=width*height
    original=[]
    for l in langs:
        src=Path('src')/n/('main.'+ext[langs.index(l)])
        s=src.read_text()
        marker,extra={
          'Blood':('    let s: i64 =',r'''    let data: str = ""
    for px in pixels {
        data.push("$px ")
    }
    std.sys.Stdio.write_out("$data\n")?
'''),
          'C':('    int64_t s =',r'''    for(int z=0;z<COUNT;z++) printf("%lld ",(long long)pixels[z]);
    printf("\n");
'''),
          'C++':('    int64_t s =',r'''    for(int z=0;z<COUNT;z++) printf("%lld ",(long long)pixels[z]);
    printf("\n");
'''),
          'Rust':('    let mut s: i64 =','    for z in &pixels { print!("{} ",z); }\n    println!();\n'),
          'Python':('    s = 0\n','    print(*pixels)\n'),
          'JS':('    let s = 0;','    console.log(pixels.join(" "));\n')
        }[l]
        assert s.count(marker)==1
        s=s.replace(marker,extra.replace('COUNT',str(count))+marker)
        if l=='Blood':
            s=s.replace('-> f64 {','-> f64 needs { std.sys.Stdio } fails { std.sys.IoError } {').replace('= kernel(seed)','= kernel(seed)?')
            shutil.copyfile(src.parent/'package.blood',dir/'package.blood')
        (dir/src.name).write_text(s,newline='\n')
        cmd,_,run,_=commands(n,l)
        binary=str(dir/'dump.exe')
        cmd=[src.name if x==str(src) else x for x in cmd]
        if l not in ('JS','Python'):
            cmd[cmd.index('-o')+1]=binary
            sp.run(cmd,cwd=dir,env=env,check=True)
            run=[binary]
        else:run=[run[0],src.name]
        lines=sp.check_output(run+['7','1'],env=env,cwd=dir,text=True).splitlines()
        px=list(map(int,lines[0].split()))
        assert len(px)==count
        check=sum(v*(i%127+1) for i,v in enumerate(px))
        assert check==float(lines[-1].split()[1])==next(r['smoke']['values'][0] for r in records('development') if r['lang']==l and r['name']==n)
        if original:assert px==original
        else:original=px
        assert min(px)>=0 and max(px)<=255
        hashes[n+'_'+l]=hashlib.sha256(bytes(px)).hexdigest()
        if l=='Blood':Image.frombytes('L',(width,height),bytes(px)).save(out/(n+'_blood.png'))
        print('@@LOG',n,l,check,min(px),max(px),flush=True)
        print(f'@@BAR Pixels {len(hashes)} 18 {n} {l}',flush=True)
(out/'pixels.json').write_text(json.dumps(hashes,indent=2))
