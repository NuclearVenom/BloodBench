"""Only invoked in an isolated working copy after dependency checks."""
from develop import records
from bench import tasks,langs,commands,runonce,close,build,log,root,Path,env
from trials import measure,syslog,now,pin
import hashlib, json, os, sys, subprocess, csv, random, shutil

expected=json.loads(Path("expected.json").read_text())
def verify(name,lang,values):
    for offset,value in enumerate(values):
        ref=expected[name][offset]
        if not close(name,value,ref):
            raise RuntimeError(f"{name} {lang} seed {7+offset}: got {value}, expected {ref}")

def prepare(smoke):
    chosen=['gemm','p_paths','panel','spheres'] if smoke else list(tasks)
    for i,n in enumerate(chosen,1):
        order=langs.copy()
        random.Random('build'+n).shuffle(order)
        for j,l in enumerate(order):
            print(f'@@BAR Build {(i-1)*6+j} {len(chosen)*6} {n} {l}',flush=True)
            stats=build(n,l,'development')
            verify(n,l,stats['smoke']['values'])
            command,cwd,run,_=commands(n,l)
            log("commands",dict(name=n,lang=l,cwd=str(Path(cwd).resolve().relative_to(root)),
                build=[s.replace(str(root),'$WORK').replace(sys.executable,'$PYTHON') for s in command],
                run=[s.replace(str(root),'$WORK').replace(sys.executable,'$PYTHON') for s in run]))
    print(f'@@BAR Build {len(chosen)*6} {len(chosen)*6} Programs checked',flush=True)
    for r in records('development'):
        n,l=r['name'],r['lang']
        assert r['sha256']==hashlib.sha256((root/'reference'/n/('main.'+['blood','c','cpp','rs','py','js'][langs.index(l)])).read_bytes()).hexdigest()
        if l=='Blood':
            assert (root/'reference'/n/'package.blood').read_bytes()==(root/'src'/n/'package.blood').read_bytes()
    assert len(records('development'))==len(chosen)*6
    with open('data/builds.csv','w',newline='') as f:
        wr=csv.writer(f)
        wr.writerow('task language generation_ms build_or_check_ms build_user_ms build_system_ms build_CPU_pct build_peak_job_commit_KiB build_processes build_page_faults smoke_ms cycle_ms source_bytes nonblank_lines executable_or_script_bytes source_sha256'.split())
        for d in records('development'):
            b=d['build']
            wr.writerow([d['name'],d['lang'],d['gen'],b['wall'],b['user'],b['sys'],b['cpu'],b['commit'],b['processes'],b['faults'],d['smoke']['wall'],d['cycle'],d['src'],d['sloc'],d['bytes'],d['sha256']])

def quicktest():
    pin()
    syslog('quick start')
    for i,r in enumerate(records('development')):
        n,l=r['name'],r['lang']
        print(f'@@BAR Quick {i} 24 {n} {l}',flush=True)
        row=dict(block=0,name=n,lang=l,position=i,start=now(),**runonce(commands(n,l)[2],7,1))
        log('runs',row)
        verify(n,l,row['values'])
    assert len(records('runs'))==24
    print('@@BAR Quick 24 24 Cases passed',flush=True)
    syslog('quick end')
    print('Passed 24 programs covering matrices, threads, SDL and rendering.')

def flatten():
    rows=records('runs')
    with open('data/raw.csv','w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('block position task language start_utc seed calls wall_ms user_ms system_ms cpu_percent peak_job_commit_KiB peak_process_WS_KiB page_faults processes read_bytes write_bytes body_times_ms_json outputs_json'.split())
        for row in rows:
            writer.writerow([row[k] for k in ('block','position','name','lang','start','seed')]+[len(row['kernel'])]+
                [row[k] for k in ('wall','user','sys','cpu','commit','ws','faults','processes','read_bytes','write_bytes')]+
                [json.dumps(row['kernel']),json.dumps(row['values'])])
            verify(row['name'],row['lang'],row['values'])
    print('All recorded values matched the paper reference within tolerance.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError("Do not use Python -O")
    phase=sys.argv[1]
    if phase=='probe':
        # Untimed, disposable probe. Discard the probe records before the study.
        for i,l in enumerate(langs):
            print(f'@@BAR Probe {i} 6 {l}',flush=True)
            record=build('panel',l,'probe')
            verify('panel',l,record['smoke']['values'])
        print('@@BAR Probe 6 6 SDL ready',flush=True)
        (root/'data'/'probe.jsonl').unlink()
        shutil.rmtree(root/'src'/'panel')
    elif phase=='build':prepare(False)
    elif phase=='build-test':prepare(True)
    elif phase=='quick':quicktest();flatten()
    elif phase=='measure':measure();flatten()
    elif phase=='analyze':
        from analysis import load_data,export
        load_data()
        export()
    else:raise ValueError(phase)
