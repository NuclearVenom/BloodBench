import subprocess as sp,json,time,os,sys,platform,shutil,hashlib
from pathlib import Path
cmds=['uname -srvmo','cat /etc/debian_version','lscpu','cat /sys/fs/cgroup/cpu.max /sys/fs/cgroup/memory.max','blood --version','clang --version','gcc --version','g++ --version','rustc -Vv','python3 -VV','node --version','node -p process.versions.v8','dpkg-query -W libsdl2-2.0-0','ldd --version','npm list --depth=0']
res={}
for cmd in cmds:
    r=sp.run(cmd.split(),text=True,capture_output=True)
    res[cmd]=r.stdout+r.stderr
res['clock']=str(time.get_clock_info('perf_counter'))
res['blood_binary']=hashlib.sha256(Path(shutil.which('blood')).read_bytes()).hexdigest()
Path('data/host.json').write_text(json.dumps(res,indent=2))
