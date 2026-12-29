"""Small source generator for the matched scalar benchmark subset."""
import ast as a
from pathlib import Path
from textwrap import indent
from workloads import tasks
langs=['Blood','C','C++','Rust','Python','JS']
ext=['blood','c','cpp','rs','py','js']
def generate(name,lang):
    spec=tasks[name]; kind,body=spec[0],spec[-1]
    mt=kind=='Threads'; gui=kind=='GUI'; oop=kind=='Objects'
    L=langs.index(lang); B,C,P,R,Y,J=[i==L for i in range(6)]
    cp=C or P
    def pick(*vals): return vals[L]
    semi='' if B or Y else ';'
    T=pick('i64','int64_t','int64_t','i64','int','Number')
    D=pick('f64','double','double','f64','float','Number')
    code=''
    def w(s='',d=0):
        nonlocal code
        code+='    '*d+s+'\n'
    def idx(v):return pick(f'({v}).to_u64()',v,v,f'({v}) as usize',v,v)
    def exp(n):
        if isinstance(n,a.Name):return n.id
        if isinstance(n,a.Constant):return repr(n.value)+('i64' if B and type(n.value)==int else '')
        if isinstance(n,a.Subscript):return f'{exp(n.value)}[{idx(exp(n.slice))}]'
        if isinstance(n,a.Attribute):return exp(n.value)+('->' if C and exp(n.value)=='self' else '.')+n.attr
        if isinstance(n,a.UnaryOp):return '(-'+exp(n.operand)+')'
        if isinstance(n,a.BoolOp):
            op=(' and ' if Y else ' && ') if isinstance(n.op,a.And) else (' or ' if Y else ' || ')
            return '('+op.join(map(exp,n.values))+')'
        if isinstance(n,a.Compare):
            op={a.Eq:'==',a.NotEq:'!=',a.Gt:'>',a.Lt:'<',a.GtE:'>=',a.LtE:'<='}[type(n.ops[0])]
            return f'({exp(n.left)} {op} {exp(n.comparators[0])})'
        if isinstance(n,a.BinOp):
            op={a.Add:'+',a.Sub:'-',a.Mult:'*',a.Div:'/',a.FloorDiv:'//' if Y else '/',a.Mod:'%',a.BitOr:'|',a.BitXor:'^',a.BitAnd:'&',a.RShift:'>>',a.LShift:'<<'}[type(n.op)]
            v=f'({exp(n.left)} {op} {exp(n.right)})'
            return 'Math.trunc('+v+')' if J and isinstance(n.op,a.FloorDiv) else v
        if isinstance(n,a.Call):
            f=exp(n.func); args=list(map(exp,n.args)); v=', '.join(args)
            if f in ['I','F']:return v
            if f=='float':return pick(f'({v}).to_f64()',f'(double)({v})',f'(double)({v})',f'(({v}) as f64)',f'float({v})',f'Number({v})')
            if f=='int':return pick(f'({v}).to_i64()',f'(int64_t)({v})',f'(int64_t)({v})',f'(({v}) as i64)',f'int({v})',f'Math.trunc({v})')
            if f=='sqrt':return pick(f'std.f64.sqrt({v})',f'sqrt({v})',f'sqrt({v})',f'({v}).sqrt()',f'math.sqrt({v})',f'Math.sqrt({v})')
            if f=='ui': return pick('Screen.ui','ui','ui','call_ui','ui','ui')+'('+v+')'
            if C and f.endswith('.step'):return 'step(&'+f.split('.')[0]+', '+v+')'
            return f+'('+v+')'
        raise ValueError(a.dump(n))
    def openblock(h,d):
        w(h+(':' if Y else ' {'),d)
    def close(d):
        if not Y:w('}',d)
    def lines(ns,d):
        for n in ns:
            if isinstance(n,a.Assign):
                k=exp(n.targets[0]); t=n.value
                f=exp(t.func) if isinstance(t,a.Call) else ''
                if f in ('Z','D'):
                    num=exp(t.args[0]); it=f=='Z'
                    ty=T if it else D; zero='0' if it else '0.0'
                    w(pick(f'let {k} = Vec.filled<{ty}>({idx(num)}, {zero})',f'{ty} *{k} = calloc({num}, sizeof({ty}))',f'std::vector<{ty}> {k}({num}, {zero})',f'let mut {k} = vec![{zero}{"i64" if it else "f64"}; {idx(num)}]',f'{k} = [{zero}] * ({num})',f'let {k} = new Float64Array({num})')+semi,d)
                    arrays.append(k)
                elif f=='State':
                    v=', '.join(map(exp,t.args))
                    fields=', '.join(t+': '+exp(u) for t,u in zip(['x','y','z'],t.args))
                    w(pick('let '+k+' = State { '+fields+' }','State '+k+' = { '+v+' }','State '+k+' { '+v+' }','let mut '+k+' = State { '+fields+' }',k+' = State('+v+')','let '+k+' = new State('+v+')')+semi,d)
                else:
                    ty=T if f=='I' else D
                    left=pick('let '+k+': '+ty,ty+' '+k,ty+' '+k,'let mut '+k+': '+ty,k,'let '+k) if f in ('I','F') else k
                    w(left+' = '+exp(t)+semi,d)
            elif isinstance(n,(a.If,a.While,a.For)):
                if isinstance(n,a.For):
                    l=exp(n.target); args=list(map(exp,n.iter.args)); lo,hi=(args if len(args)==2 else ('0',args[0]))
                    if B or R:head=f'for {l} in ({lo})i64..{hi}' if False else f'for {l} in {lo}i64..{hi}' if lo.isnumeric() else f'for {l} in {lo}..{hi}'
                    elif Y:head=f'for {l} in range({lo}, {hi})'
                    else:head=f'for ({"let" if J else T} {l} = {lo}; {l} < {hi}; ++{l})'
                else:head=('if ' if isinstance(n,a.If) else 'while ')+exp(n.test)
                openblock(head,d); lines(n.body,d+1); close(d)
                if n.orelse:openblock('else',d); lines(n.orelse,d+1);close(d)
            elif isinstance(n,a.Return):
                v=exp(n.value)
                if C and arrays:
                    w('double result_value = '+v+';',d)
                    for x in arrays:w('free('+x+');',d)
                    v='result_value'
                w('return '+v+semi,d)
            elif isinstance(n,a.Expr):w(exp(n.value)+semi,d)
            elif isinstance(n,a.Break):w('break'+semi,d)
            else:raise ValueError(a.dump(n))
    if B:w('namespace bench\n')
    if cp:
        w('#include <stdint.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <math.h>\n#define WIN32_LEAN_AND_MEAN\n#define NOMINMAX\n#include <windows.h>')
        if P:w('#include <vector>')
        if mt:w('#include <thread>' if P else '#include <process.h>')
    if R:w('#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]\nuse std::time::Instant;')
    if Y:
        w('import sys, time, math')
        if mt:w('from concurrent.futures import ThreadPoolExecutor')
    if J:
        w('"use strict";')
        if mt:w("const {Worker, isMainThread, parentPort, workerData}=require('node:worker_threads');")
    if gui:
        w(pick('extern service Screen { fn ui(opcode:i64, x:i64, y:i64, width:i64, height:i64, color:i64) -> i64 = "screen_ui"; }',
        'extern int64_t screen_ui(int64_t,int64_t,int64_t,int64_t,int64_t,int64_t);\n#define ui screen_ui',
        'extern "C" int64_t screen_ui(int64_t,int64_t,int64_t,int64_t,int64_t,int64_t);\n#define ui screen_ui',
        'extern "C" { fn screen_ui(o:i64,x:i64,y:i64,w:i64,h:i64,c:i64)->i64; }\nfn call_ui(o:i64,x:i64,y:i64,w:i64,h:i64,c:i64)->i64 { unsafe { screen_ui(o,x,y,w,h,c) } }',
        'import ctypes, os\nui=ctypes.CDLL(os.path.abspath("screen.dll")).screen_ui\nui.argtypes=[ctypes.c_int64]*6\nui.restype=ctypes.c_int64',
        "const ui=require('koffi').load('./screen.dll').func('int64_t screen_ui(int64_t,int64_t,int64_t,int64_t,int64_t,int64_t)');"))
    w()
    for fn in a.parse(body).body:
        arrays=[]; method=fn.name=='step'
        if method:
            w(pick('struct State { x:i64, y:i64, z:i64 }',
             'typedef struct { int64_t x,y,z; } State;',
             'struct State {\n    int64_t x,y,z;',
             'struct State { x:i64, y:i64, z:i64 }\nimpl State {',
             'class State:\n    def __init__(self,x,y,z):\n        self.x,self.y,self.z=x,y,z',
             'class State {\n    constructor(x,y,z){this.x=x;this.y=y;this.z=z;}'))
        d=1 if method and not (B or C) else 0
        args=[x.arg for x in fn.args.args]
        def arg(x):
            if x=='self': return pick('mut self: State','State *self','','&mut self','self','')
            return pick(x+': i64',T+' '+x,T+' '+x,x+': i64',x,x)
        params=', '.join(filter(None,map(arg,args)))
        ty=D if fn.name in ('kernel','part') else T
        h=pick('fn '+('State.' if method else ''),ty+' ',ty+' ','fn ','def ','' if method else 'function ')+fn.name+'('+params+')'
        if B or R:h+=' -> '+ty
        if B and gui:h+=' needs { Screen }'
        openblock(h,d); lines(fn.body,d+1);close(d)
        if method and d and not Y:w('};' if P else '}')
        w()
    if B:code=code.replace('self','obj')
    if P:code=code.replace('self->','this->').replace('self.','this->')
    if J:code=code.replace('self.','this.')
    code+=suffixes(L,mt,gui)
    return code

def suffixes(L,mt,gui):
    B,C,P,R,Y,J=[i==L for i in range(6)]
    call='run(seed)' if mt else 'kernel(seed)'
    s=''
    if mt:
        s=[
'''fn run(seed:i64) -> f64 needs { std.tasks.Tasks } {
    scope {
        let t0 = fork { kernel(seed,0) }
        let t1 = fork { kernel(seed,1) }
        let t2 = fork { kernel(seed,2) }
        let t3 = fork { kernel(seed,3) }
        let x = std.tasks.Task.join_ok(move t0) + std.tasks.Task.join_ok(move t1)
        x + std.tasks.Task.join_ok(move t2) + std.tasks.Task.join_ok(move t3)
    }
}
''',
'''typedef struct { int64_t seed,k; double val; } Job;
unsigned __stdcall execute(void *addr) {
    Job *j = addr;
    j->val = kernel(j->seed,j->k);
    return 0;
}
double run(int64_t seed) {
    HANDLE t[4]; Job jobs[4]; double total=0;
    for(int k=0;k<4;k++) {
        jobs[k]=(Job){seed,k,0};
        t[k]=(HANDLE)_beginthreadex(NULL,0,execute,&jobs[k],0,NULL);
        if(!t[k])abort();
    }
    for(int k=0;k<4;k++){if(WaitForSingleObject(t[k],INFINITE)!=WAIT_OBJECT_0)abort();CloseHandle(t[k]);total+=jobs[k].val;}
    return total;
}
''',
'''double run(int64_t seed) {
    std::thread t[4]; double vals[4],total=0;
    for(int k=0;k<4;k++)t[k]=std::thread([&,k]{vals[k]=kernel(seed,k);});
    for(int k=0;k<4;k++){t[k].join();total+=vals[k];}
    return total;
}
''',
'''fn run(seed:i64) -> f64 {
    let jobs:Vec<_>=(0..4).map(|k|std::thread::spawn(move||kernel(seed,k))).collect();
    jobs.into_iter().map(|t|t.join().unwrap()).sum()
}
''',
'''def run(seed):
    with ThreadPoolExecutor(max_workers=4) as pool:
        return sum(pool.map(lambda k:kernel(seed,k),range(4)))
''',
'''function shard(seed,k) {
    return new Promise((ok,fail)=>{
        const worker=new Worker(__filename,{workerData:[seed,k]});
        let n;
        worker.on("message",value=>n=value);
        worker.on("error",fail);
        worker.on("exit",status=>status?fail(status):ok(n));
    });
}
async function run(seed){
    return (await Promise.all([0,1,2,3].map(k=>shard(seed,k)))).reduce((a,b)=>a+b,0);
}
if(!isMainThread)parentPort.postMessage(kernel(...workerData));
else '''
        ][L]
    if B:
        s+='''pub fn main() needs { std.sys.Stdio, std.sys.Env } fails { std.sys.IoError } {
    let base = std.num.parse_i64(std.sys.Env.arg(0) ?? "7") ?? 7
    let rounds = std.num.parse_i64(std.sys.Env.arg(1) ?? "1") ?? 1
'''
        if mt or gui:s+='    provide { '+('std.tasks.PoolTasks' if mt else 'Screen')+' } {\n'
        part=r'''    for trial in 0i64..rounds {
        let seed = base + trial
        let t = std.perf.now_ns()
        let answer = CALL
        let elapsed = std.perf.now_ns() - t
        std.sys.Stdio.write_out("$seed $answer $elapsed\n")?
    }
'''
        s+=(indent(part,'    ')+'    }\n' if mt or gui else part)+'}\n'
    if C or P:
        s+=r'''static int64_t now_ns(void) {
    LARGE_INTEGER q,f;
    QueryPerformanceFrequency(&f);
    QueryPerformanceCounter(&q);
    return (q.QuadPart/f.QuadPart)*1000000000LL+(q.QuadPart%f.QuadPart)*1000000000LL/f.QuadPart;
}
int main(int argc,char**argv){
    int64_t base=atoll(argv[1]), rounds=atoll(argv[2]);
    for(int64_t trial=0;trial<rounds;trial++){
        int64_t seed=base+trial;
        int64_t t=now_ns();
        double answer=CALL;
        int64_t elapsed=now_ns()-t;
        printf("%lld %.17g %lld\n",(long long)seed,answer,(long long)elapsed);
    }
    return 0;
}
'''
    if R:
        s+='''fn main(){
    let a:Vec<String>=std::env::args().collect();
    let base:i64=a[1].parse().unwrap();
    let rounds:i64=a[2].parse().unwrap();
    for trial in 0..rounds {
        let seed=base+trial;
        let t=Instant::now();
        let answer=CALL;
        let elapsed=t.elapsed().as_nanos();
        println!("{} {} {}",seed,answer,elapsed);
    }
}
'''
    if Y:
        s+='''if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=CALL
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
'''
    if J:
        s+='''(async()=>{
    const base=Number(process.argv[2]), rounds=Number(process.argv[3]);
    for(let trial=0;trial<rounds;trial++){
        const seed=base+trial;
        const t=process.hrtime.bigint();
        const answer='''+('await ' if mt else '')+'''CALL;
        const elapsed=process.hrtime.bigint()-t;
        console.log(seed,answer,Number(elapsed));
    }
})();
'''
    return s.replace('CALL',call)
def output(name,lang):
    path=Path('src')/name
    path.mkdir(exist_ok=True,parents=True)
    if lang=='Blood':
        ffi='    ffi: Ffi { symbols: ["screen_ui"], common: Link { lib_dirs: ["lib"], libs: ["screen"] } }\n' if tasks[name][0]=='GUI' else ''
        (path/'package.blood').write_text('Package {\n    name: "bench"\n    version: "0.1.0"\n    entry: "bench.main"\n'+ffi+'}\n',newline='\n')
    src=path/('main.'+ext[langs.index(lang)])
    src.write_text(generate(name,lang),newline='\n')
    return src
if __name__=='__main__':
    for n in tasks:
        for l in langs:output(n,l)
