"""Dual-host report. Run from the archive root. Typesets this verified dataset only."""
from audit_pair import *
from layout import *
import layout as D
from datetime import datetime
from math import log2
from statistics import median as med
iv=boot()
B='Blood'
long={'linux':'Linux','win':'Windows'}
colors={'linux':blue,'win':accent}
ids={n:tasks[n]['id'] for n in names}
marks=rec('linux/data/marks.jsonl')
draft={n:(marks[i+1][2]-marks[i][2])/1e9 for i,n in enumerate(pri)}
for n in ctrl:draft[n]=draft['p_'+n[2:]]
def description(n):
    desc=tasks[n]['description']
    if n=='ledger':return 'Two stateful accounts execute 450,000 cycles of debits and credits, counting rejected transfers.'
    return desc.replace(' x ', ' × ')
def title(n):return tasks[n]['name']+(' (serial)' if n in ctrl else '')
def capright(y,t):text(R,y,t.upper(),8.55,'B',muted,'r')
def jump(x,y,w,h,no):
    D.pdf.linkRect('',f'p{no}',(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def num3(v):return f'{v:.3f}' if v<10 else f'{v:.2f}'
def times(v):return num3(v)+'×'
def span(x):return num3(x[1])+' to '+num3(x[2])
def side(y,title,body,end):
    text(L,y,title,10.55,'B',teal,mw=115)
    para(L+129,y-11,S-129,body,10.05,14.2,lim=end)
def narrative(y,heading,body,limit):
    sec(y,heading)
    return para(L,y+10,S,body,10.35,15,'S',ink,limit)
def square(x,y,s,c):rect(x-s/2,y-s/2,s,s,c)
def key(x,y,h):
    (dot if h=='linux' else square)(x,y-3,3.2 if h=='linux' else 6.5,colors[h])
    text(x+9,y,long[h],9.15,'B',colors[h])
def cover():
    page('',PAPER_TITLE)
    rect(L,30,4,11,accent)
    text(L+12,39,'EMPIRICAL SOFTWARE STUDY',9.2,'B',accent)
    text(R,39,'LINUX  /  WINDOWS      •      x86-64',8.7,'B',muted,'r')
    line(L,51,R,51)
    text(L,89,PAPER_TITLE,25.65,'T',ink,mw=S)
    text(L,114,'Performance and resource use across six languages on Linux and Windows',12.9,'M',muted,mw=S)
    text(L,143,AUTHOR,11.3,'B',ink)
    line(L,157,R,157)
    cap(179,'Abstract')
    para(L,189,S,'This study compares Blood 0.0.25 with C, C++, Rust, Python and JavaScript on 31 workloads and three serial controls. A Linux virtual machine and a Windows laptop each ran 204 programs in 11 randomized timing blocks. Across 4,488 timed launches, the geometric mean of Blood’s workload times relative to C was 1.100 on Linux (95% interval 1.028 to 1.276) and 1.012 on Windows (0.999 to 1.029). Only the Windows interval included parity. Measuring the whole process widened the gap on both systems. Hardware and compilers differed, so the comparison describes two configurations and cannot isolate operating-system effects.',10.15,14.55,'A',ink,308)
    line(L,313,R,313)
    cap(333,'Key findings')
    for y,head,desc,clr in [
          (355,'Lower medians','Blood took 13% to 14% less time than C for breadth-first search and 31% to 41% less for parallel Mandelbrot. Both Linux intervals included parity.',teal),
          (400,'Higher costs','Whole commands took 15.9% longer than C on Linux and 6.3% longer on Windows. Median release builds took 11.8× and 3.56× as long, respectively.',accent),
          (445,'Parallel execution','Four workers sped up Blood’s random walks by 2.68× on Windows. Including process launch and exit reduced the speedup to 1.41×.',ink)]:
        dot(L+3,y-3,2.55,clr)
        text(L+13,y,head,10.05,'B',clr)
        para(L+135,y-10,S-135,desc,9.6,13.65,'S',ink,y+31)
    line(L,484,R,484)
    cap(505,'Figure 1    /    Computation time relative to C')
    key(R-123,505,'linux');key(R-66,505,'win')
    panels=[(L,245,['Blood','C','C++','Rust'],.82,1.32,[.9,1,1.1,1.2,1.3],'A    Native programs',False),
            (L+266,249,['Blood','C','C++','Rust','JS','Python'],.65,100,[1,2,4,8,16,32,64],'B    All six languages',True)]
    for xx,w,ls,lo,hi,ticks,heading,log in panels:
        text(xx,532,heading,10.35,'B',ink)
        text(xx+w,532,'Log scale' if log else 'Linear scale',8.1,'M',muted,'r')
        x0=xx+44;x1=xx+w-6
        def x(v):
            return x0+(x1-x0)*((math.log(v/lo)/math.log(hi/lo)) if log else (v-lo)/(hi-lo))
        for tick in ticks:
            tx=x(tick)
            line(tx,556,tx,680,muted if tick==1 else rule,.95 if tick==1 else .5)
            text(tx,550,f'{tick:g}',8.1,'M',ink if tick==1 else muted,'m')
        for i,l in enumerate(ls):
            y=556+124*(i+.5)/len(ls)
            text(xx,y+3,l,9.05,'B' if not i else 'M',ink)
            for j,h in enumerate(hosts):
                center,a,b=iv[h,l,'body','C'];yr=y+(j-.5)*8
                assert lo<a<=center<=b<hi
                line(x(a),yr,x(b),yr,colors[h],1.1)
                for u in [a,b]:line(x(u),yr-2,x(u),yr+2,colors[h],.85)
                (dot if not j else square)(x(center),yr,2.65 if not j else 5.2,colors[h])
    line(L+255,526,L+255,681,rule,.55)
    small(691,'Each point is a geometric mean across 31 workloads. Lower values are faster. The vertical line at 1 marks C on each host. Whiskers show 95% bootstrap intervals. JS denotes JavaScript on Node.js. Python uses scalar loops.',lim=744)
    line(L,747,R,747)
    for x,txt,no,w in [(L,'Systems    2',2,70),(L+85,'Methods    3-6',3,80),(L+185,'Results    7-18',7,84),(L+282,'Discussion    19-22',19,103),(L+403,'Program data    25-58',25,111)]:
        text(x,771,txt,8.9,'B',teal,mw=w);jump(x,757,w,20,no)
def systems():
    page('Test environments','Hardware and software configurations','Both machines ran the suite on 28 December 2026 UTC. Each comparison uses a baseline from the same machine. Windows ran the native x64 executables directly.')
    cap(166,'Table 1    /    Hardware and operating systems')
    table(178,['Component','Linux virtual machine','Windows laptop'],[
        ['Processor','AMD EPYC 7763 exposed by KVM','13th Gen Intel Core i5-13500H'],
        ['Operating system','Debian 13.7, Linux 6.18.64','Windows x64, reported build 26320'],
        ['Memory','16 GiB control group limit','13.75 GiB visible to Windows'],
        ['Logical processors','5 virtual CPUs visible','16 logical processors visible'],
        ['Timed CPU affinity','Virtual CPUs 1 to 4','Logical processors 12 to 15'],
        ['Execution context','Shared VM, four CPU equivalents','AC power, battery saver off']
        ],[115,198,202],rh=21.45,fs=9.3,first=3,guide='systems',headsize=9.0)
    cap(355,'Table 2    /    Languages, compilers and runtimes')
    table(367,['Tool','Linux','Windows'],[
        ['0.0.25','Clang 19.1.7, store e480e909','Clang 23.1.7, store e480e909'],
        ['C','GCC 14.2.0, GNU C17','Clang 23.1.7, C17'],
        ['C++','G++ 14.2.0, C++20','Clang 23.1.7, C++20'],
        ['Rust','rustc 1.101.0, edition 2021','rustc 1.101.0, edition 2021'],
        ['Python','CPython 3.12.14','Embedded CPython 3.12.10'],
        ['JavaScript','Node.js 24.22.3','Node.js 24.22.3'],
        ['System tools','glibc 2.41','LLD 23.1.7, SDK 10.0.26100.0'],
        ['Graphics and FFI','SDL 2.32.4, Koffi 3.5.1','SDL 2.32.4, Koffi 3.5.1']
        ],[115,198,202],rh=21.15,fs=9.3,first=3,guide='languages',headsize=9.0)
    narrative(591,'Build settings','Blood used release mode at optimization level 3 with four runtime threads. The C and C++ builds used -O3, x86-64-v3 and disabled floating-point contraction. Rust used opt-level=3 and target-cpu=x86-64-v3. Python and Node used their default execution modes. The SDL clients used software rendering with a dummy video driver.',688)
    note(705,78,'Why the comparison stays within each machine','The processor, compiler, scheduler and operating system all changed. Windows also used a different process launcher. Any of these factors could affect the measured ratios. The two sessions do not measure the performance effect of the operating system alone.')
def questions():
    page('Introduction and research questions','Evaluating an early native compiler','Anomaly released Blood 0.0.25 on 27 December 2026 [1]. The study examines this pre-alpha toolchain as it ran on the following day. Its Windows support was experimental [10].')
    narrative(177,'Why separate computation from a command?','Blood uses compile-time ownership checks, explicit services for effects and scoped parallel tasks [2]. Those features suggest concrete performance questions about stateful programs, memory use and concurrency. Starting a command also takes time for runtime initialization and process exit. Timing the workload and the full process separately reveals when these costs alter the comparison.',290)
    narrative(306,'Relation to prior work','Georges et al. distinguish startup from steady-state execution in virtual-machine benchmarking [3]. Kalibera and Jones emphasize variation across levels of repetition [4]. Mytkowicz et al. show how small environmental changes can bias results [5]. This study pairs observations by timing block and preserves every launch. It estimates variation within each session.',413)
    cap(437,'Research questions')
    entries=[
     ('01','Execution','How does Blood compare with the five alternatives for whole commands and timed computations?',7),
     ('02','Workload','Which algorithms favor Blood, and do the same patterns appear on both machines?',9),
     ('03','Resources','How much memory and CPU time did the programs use, and how precise are those counters?',16),
     ('04','Concurrency','How much time do four workers save against matched serial executions in the same language?',12),
     ('05','Development','How long does the automated workflow take to generate, build and run each program?',18),
     ('06','Consistency','How sensitive are the findings to the machine, timing block and mix of workloads?',19)]
    for i,(num,label,desc,pg) in enumerate(entries):
        y=451+i*53
        line(L,y,R,y)
        text(L,y+22,'RQ'+num,9.05,'B',accent);text(L+41,y+22,label,10.15,'B',ink)
        para(L+139,y+11,S-178,desc,9.45,13.4,lim=y+48)
        text(R,y+22,'p. '+str(pg),8.95,'B',teal,'r');jump(L,y,S,52,pg)
    line(L,769,R,769)
def map_page():
    page('02    /    experimental design','A map of the 31 workloads','Each primary workload has six standalone implementations. Three additional serial programs per language repeat the exact four shards of the parallel workloads.')
    rows=[]
    for f,ns in bucket.items():
        rows.append([ids[ns[0]]+' - '+ids[ns[-1]],f,'  /  '.join({
            'gemm':'Product','transpose':'Transpose','lu':'LU solve','lcg':'Recurrence','fib':'Fibonacci','queens':'Queens','heap':'Heap sort','bfs':'BFS','edit':'Edit distance','union':'Disjoint sets','ledger':'Ledger','lift':'Elevator','bucket':'Token buckets','spheres':'Ray casting','torus':'Sphere tracing','terrain':'Height field','p_escape':'Escape times','p_paths':'Walks','p_primes':'Primes','panel':'Dashboard','grid':'Toggle grid','scroll':'Virtual list','gravity':'Gravity','reaction':'Reaction-diffusion','wave':'Wave field','xorfit':'XOR fitting','conv':'Convolution','rnn':'Recurrent net','means':'K-means','ridge':'Ridge','svm':'Linear SVM'}[n] for n in ns)])
    rows.append(['S01 - S03','Serial controls','Escape times  /  Walks  /  Primes'])
    table(161,['IDs','Family','Tasks in ID order'],rows,[83,109,324],rh=23,fs=9.65,first=3)
    for i,n in enumerate([x[0] for x in bucket.values()]+['s_escape']):jump(L,184+i*23,S,23,25+names.index(n))
    small(446,'Table 3. Select a row to visit its first case in Appendix A. Every case uses a deterministic, synthetic input. The three controls are excluded from cross-workload aggregates to avoid double-counting.',lim=483)
    sec(504,'Design choices that affect interpretation')
    side(539,'Objects','These cases exercise encapsulated state and method calls. Blood uses struct methods, C uses structs and functions, Rust uses impl blocks, and the others use classes or structs. The study does not test inheritance or dynamic dispatch.',604)
    side(620,'Numerical tasks','Every solver and training loop runs on the CPU with scalar source code. Compilers may vectorize. No BLAS, NumPy, tensor framework or GPU performs the timed work. The Python results therefore describe Python-level loops.',690)
    side(704,'Interfaces','The clients implement event response, state, layout and draw commands. A shared C adapter calls SDL2. This holds the backend fixed while retaining language binding costs. The test excludes accessibility, text shaping and toolkit ergonomics.',785)

refs=[
    ('[1]  Anomaly. Blood v0.0.25. Release notes and pre-alpha caveats. 27 December 2026.','github.com/anomalyco/blood/releases/tag/v0.0.25','https://github.com/anomalyco/blood/releases/tag/v0.0.25'),
    ('[2]  Anomaly. Blood guides. Language, ownership, FFI, concurrency and performance. Version 0.0.25.','github.com/anomalyco/blood/tree/v0.0.25/docs/guide','https://github.com/anomalyco/blood/tree/v0.0.25/docs/guide'),
    ('[3]  Georges, A., Buytaert, D. and Eeckhout, L. Statistically rigorous Java performance evaluation. OOPSLA 2007, 57-76.','doi.org/10.1145/1297027.1297033','https://doi.org/10.1145/1297027.1297033'),
    ('[4]  Kalibera, T. and Jones, R. Rigorous benchmarking in reasonable time. ISMM 2013, 63-74.','doi.org/10.1145/2464157.2464160','https://doi.org/10.1145/2464157.2464160'),
    ('[5]  Mytkowicz, T. et al. Producing wrong data without doing anything obviously wrong! ASPLOS 2009, 265-276.','doi.org/10.1145/1508244.1508275','https://doi.org/10.1145/1508244.1508275'),
    ('[6]  Fleming, P. J. and Wallace, J. J. How not to lie with statistics. Communications of the ACM 29(3), 1986, 218-221.','doi.org/10.1145/5666.5673','https://doi.org/10.1145/5666.5673'),
    ('[7]  Linux man-pages project. getrusage(2), process CPU time, peak RSS and resource accounting.','man7.org/linux/man-pages/man2/getrusage.2.html','https://man7.org/linux/man-pages/man2/getrusage.2.html'),
    ('[8]  Python Software Foundation. Python 3.12 library reference. Threading and the global interpreter lock.','docs.python.org/3.12/library/threading.html','https://docs.python.org/3.12/library/threading.html'),
    ('[9]  Node.js project. Worker threads. Node.js 24 API documentation.','nodejs.org/docs/latest-v24.x/api/worker_threads.html','https://nodejs.org/docs/latest-v24.x/api/worker_threads.html')]
refs.extend([
('[10]  Anomaly. Blood on Windows. Experimental support, native x64 compiler and prerequisites.','github.com/anomalyco/blood/blob/v0.0.25/docs/windows-bootstrap.md','https://github.com/anomalyco/blood/blob/v0.0.25/docs/windows-bootstrap.md'),
('[11]  Microsoft. Job object accounting and extended limit information. Windows SDK.','learn.microsoft.com / JOBOBJECT_EXTENDED_LIMIT_INFORMATION','https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information'),
('[12]  Microsoft. Acquiring high-resolution time stamps. Windows performance counters.','learn.microsoft.com / Acquiring high-resolution time stamps','https://learn.microsoft.com/en-us/windows/win32/sysinfo/acquiring-high-resolution-time-stamps')])
def protocol():
    page('04    /    measurement protocol','What the two clocks measure','A fresh process models a short command. The body timer brackets the workload call and includes allocations and initialization performed inside it.')
    cap(169,'Figure 2    /    One launch, two intervals')
    rect(L,187,S,36,light)
    segments=[(0,125,'Launch'),(125,263,'Workload body'),(388,S-388,'Output and exit')]
    for off,w,t in segments:
        rect(L+off,187,w,36,teal if off==125 else light)
        text(L+off+w/2,209,t,10,'B',white if off==125 else ink,'m')
    line(L,235,R,235,accent,1.3);line(L,230,L,240,accent,1.3);line(R,230,R,240,accent,1.3)
    text(W/2,252,'Wall time includes the whole process',9.3,'B',accent,'m')
    small(263,'The diagram is schematic. Linux measures from posix_spawnp through wait4 with CLOCK_MONOTONIC. Windows uses QueryPerformanceCounter around suspended process creation, job assignment, resume and exit [7, 11, 12]. The parent measurement utility starts outside this interval.',lim=318)
    narrative(339,'One verification block and eleven timing blocks','Each program first passed a build or syntax check and a smoke run at seed 7. Block 0 launched 204 processes, each running seeds 7 through 11 in sequence. Each of blocks 1 through 11 then ran every program once at seed 7. A seeded shuffle (59673) permuted workloads, then languages within each workload. Only one program ran at a time. Caches persisted. The analysis includes every timed launch.',461)
    cap(479,'Equation 1    /    Within-host time ratio')
    para(L,553,S,'For a fixed host and clock, <b>i</b> indexes primary workloads, <b>b</b> indexes the eleven timed blocks, and <b>A</b> and <b>B</b> are implementations. The geometric mean gives each workload equal weight [6]. A ratio below 1 favors the numerator. S01 to S03 are reserved for scaling estimates.',10.2,14.6,lim=630)
    narrative(650,'Uncertainty within a run','The analysis drew 5,000 samples of eleven complete timing blocks with replacement, using the same block draws across programs within a host (NumPy seed 82761). It recomputed medians and ratios for every draw. The interval endpoints are the 2.5th and 97.5th percentiles. Appendix A applies the same draws to each single task. These pointwise intervals describe the recorded session and workloads. They do not cover new hardware, independent builds or other programs.',786)
def validity():
    page('05    /    correctness and provenance','The outputs agreed across hosts','The 3,264 workload calls on each machine produced identical parsed numeric results in corresponding positions. This comparison includes verification and timing blocks, with smoke tests counted separately.')
    table(160,['Run stage','Programs','Repetitions','Launches per host','Calls per host'],[
        ['Build smoke checks','204','1','204','204'],['Input verification','204','1','204','1,020'],['Timed processes','204','11','2,244','2,244'],['Analysis log¹','204','12','2,448','3,264']],[138,80,90,108,103],rh=23,fs=9.45,emph=3)
    small(286,'Table 4. ¹The log combines verification and timed processes. Compilation, setup probes, smoke runs, numerical audits and image replays are outside the timing analysis. Both machines completed all blocks.',lim=334)
    narrative(355,'From raw records to results','The audit verified both SHA-256 manifests and the sources in version 3 of the Windows runner. It reconstructed the launch sequence, checked seeds and outputs, and recomputed CPU use, medians and bootstrap intervals from the logs. An automated workflow used these records to prepare the analysis, figures and manuscript.',460)
    narrative(483,'How the numerical checks work','Matrix, physics, neural and learning outputs used relative tolerance 1e-8 or absolute tolerance 1e-7. The remaining outputs required exact equality. Separate checks used a numerical library for matrix products and solves, a queue for graph traversal and a sieve for prime sums. Every serial control matched its threaded result at every input.',587)
    narrative(609,'Which files differed across platforms?','The Blood and Rust programs matched byte for byte across hosts. C and C++ needed Windows clocks and C needed a native thread API. Three Python and three JavaScript programs changed library paths for SDL. All three renderer outputs and all three final GUI frames matched pixel for pixel across machines.',706)
    note(716,69,'Limit of the checks','An output match can miss compensating errors. Shared generation can carry the same mistake into several languages. Full pixel comparisons and independent checks reduce that risk for selected tasks.')
def pairings():
    page('06    /    comparative results','How Blood compares with each language','Each row divides Blood time by the time of one comparison language. Ratios below 1 favor Blood. The 95% intervals use the block resampling method on page 5.')
    for h,y in zip(hosts,[170,377]):
        cap(y,long[h]+'    /    31 primary workloads')
        rs=[]
        for l in langs[1:]:
            a,b=[iv[h,B,k,l] for k in ['wall','body']]
            rs.append([l,times(a[0]),span(a),str(wins(h,l)),times(b[0]),span(b),str(wins(h,l,'body'))])
        table(y+12,['Peer','Wall','95% interval','Lower¹','Body','95% interval','Lower¹'],rs,[72,66,99,51,66,99,51],rh=24,fs=9.45,emph=0)
    small(548,'Table 5. ¹Number of workloads out of 31 where Blood had the lower median. A count gives equal weight to any difference, however small. Ratios and counts can point in different directions.',lim=596)
    narrative(613,'The C++ comparison changes direction','Blood commands took 9.8% less time than C++ on Linux and 5.1% more on Windows. The two body-time intervals against C++ both included 1. The full-process interval against Rust also included 1 on each machine, while both body intervals favored Rust.',707)
    note(716,69,'Interpreting the Python and JavaScript comparisons','Python executes these loops directly. Node starts a new runtime for every measured command. These ratios do not predict performance with optimized libraries or a long-lived service.')
def clocks():
    page('09    /    elapsed time','When a faster computation takes longer overall','The difference between wall and body time includes process setup, runtime initialization outside the body, output, exit and measurement overhead. It also includes delays from scheduling.')
    cap(171,'Figure 3    /    Time outside the body, Blood')
    text(R,171,'Median of 11 paired differences, ms',9.2,'M',muted,'r')
    key(L+109,194,'linux');key(L+196,194,'win')
    ns=['gemm','p_escape','p_paths','grid','reaction','rnn']
    top=max(val(h,n,B,'gap') for n in ns for h in hosts)
    step=5 if top<30 else 10;mx=math.ceil(top/step)*step
    x0=L+113; x1=R-46
    for a in range(0,mx+1,step):
        x=x0+(x1-x0)*a/mx
        line(x,211,x,420)
        text(x,209,str(a),8.1,'S',muted,'m')
    for j,n in enumerate(ns):
        y=228+j*34
        text(L,y+4,title(n),9.3,'M',mw=105)
        for z,h in enumerate(hosts):
            v=val(h,n,B,'gap');yp=y-6+z*12;end=x0+(x1-x0)*v/mx
            rect(x0,yp-3.2,end-x0,6.4,colors[h])
            text(end+4,yp+2.9,f'{v:.2f}',8.1,'B',colors[h])
    small(432,'Six examples drawn from the suite. Across all 31 primary workloads, the median Blood gap was 2.83 ms on Linux and 16.25 ms on Windows. These gaps are observations on different hardware.',lim=486)
    narrative(503,'The matrix example','On Windows, the 128 by 128 product took 0.610 ms inside Blood and 0.631 ms in C. The corresponding commands took 18.062 and 16.070 ms. A 0.021 ms difference inside the loop was small compared with the rest of the process.',588)
    narrative(611,'The share of elapsed time','For each task, the share is the Blood body median divided by the wall median. The median of those 31 shares was 56.2% on Linux and 14.5% on Windows. Even a large speedup of a short body can leave most command latency untouched.',700)
    note(714,70,'Which clock to use','For command-line jobs, wall time captures what a caller waits for. To study a repeatedly invoked function, collect a separate steady-state trace. A first call can include allocation, JIT and initialization.')
def heat():
    page('07    /    workload results','Where the aggregate hides differences','Every cell is Blood time divided by C time. Teal indicates a shorter time for Blood and red a longer one. Color strength follows the absolute log ratio. Select a row for the full measurements.')
    start=157;rh=17.95
    widths=[40,161,79,79,78,78]
    xs=[L+sum(widths[:i]) for i in range(6)]
    rect(L,start,S,23,ink)
    for x,w,t in zip(xs,widths,['ID','Workload','Linux wall','Linux body','Win. wall','Win. body']):
        text(x+5 if x<xs[2] else x+w/2,start+15,t,8.7,'B',white,'l' if x<xs[2] else 'm')
    for j,n in enumerate(pri):
        y=start+23+j*rh
        if j%2:rect(L,y,201,rh,light)
        text(L+5,y+12.5,ids[n],8.5,'B',teal)
        text(xs[1]+5,y+12.5,title(n),9.2,'M',ink,mw=149)
        for x,w,q in zip(xs[2:],widths[2:],[rel(h,n,k=k) for h in hosts for k in ('wall','body')]):
            rect(x+.5,y+.3,w-1,rh-.6,mix(teal if q<1 else accent,min(.35,.38*abs(log2(q)))))
            text(x+w/2,y+12.5,num3(q),9,'B' if abs(log2(q))>.38 else 'S',ink,'m')
        if n in [x[0] for x in bucket.values()]:line(L,y,R,y,muted,.45)
        jump(L,y,S,rh,25+j)
    line(L,737,R,737)
    small(745,'Figure 4. Ratios are rounded to three decimals. Appendix A gives a 95% bootstrap interval for each cell. Even a large observed difference can have an interval that includes 1, particularly on the Linux VM.',lim=789)
def families_page():
    page('08    /    interpretation by workload','Which patterns appeared on both machines?','Family estimates give equal weight to each member. The Algorithms family has four programs per language. Every other family has three.')
    rs=[]
    for f,ns in bucket.items():
        rs.append([f,ids[ns[0]]+' - '+ids[ns[-1]],*[times(group(h,k=k,ns=ns)) for h in hosts for k in ['wall','body']]])
    table(164,['Family','Cases','Linux wall','Linux body','Win. wall','Win. body'],rs,[104,85,82,82,79,79],rh=23,fs=9.5,first=2)
    small(427,'Table 6. Geometric mean Blood/C ratios within each family. The Windows matrix body result of 1.005× combines a faster product and transpose with a slower LU solve.',lim=470)
    narrative(494,'Two computations had at least 10% lower medians on both hosts','Blood’s time relative to C for breadth-first search was 0.871 on Linux and 0.864 on Windows. For parallel Mandelbrot the ratios were 0.591 and 0.688. The Linux 95% intervals spanned 0.464 to 1.266 and 0.437 to 1.235, respectively. Both Windows intervals lay below 1, although C finished both Windows commands sooner.',597)
    narrative(616,'Five computations took longer on both hosts','Recursive Fibonacci, the elevator controller, rate limiting, random walks and ridge regression each took at least 10% longer in Blood than in C on both hosts. The sizes varied. The elevator comparison was unusually consistent at about 1.28× on each machine.',710)
    note(717,66,'The sign often changed','The language with the shorter body changed across hosts in 14 of 31 workloads. For whole commands it changed in 13. No full-command advantage for Blood reached 10% on both hosts.')
def core_examples():
    page('Algorithms and stateful objects','From matrix products to account transfers','These eight cases illustrate how much the result can vary even among short, single-threaded computations. The table reports time inside the workload, in milliseconds.')
    ns=['gemm','lu','lcg','fib','heap','bfs','ledger','lift']
    table(163,['Case','Workload','Linux Blood','Linux C','Win. Blood','Win. C'],
        [[ids[n],title(n),*[num3(val(h,n,l,'body')) for h in hosts for l in [B,'C']]] for n in ns],
        [46,153,84,74,83,75],rh=21,fs=9.5,first=2,emph=[5,6])
    small(363,'Table 7. Medians of 11 launches. W08 and W11 illustrate two different patterns. Blood completed the graph traversal sooner on both machines. The faster implementation of account transfers changed with the host.',lim=415)
    narrative(433,'A loop, a recursive call and a queue','The modular recurrence carries state across two million iterations. Fibonacci uses the same two recursive calls in each language and performs no memoization. Its Blood body took 1.77× the C time on Linux and 1.46× on Windows. Breadth-first search visits a graph of 150,000 vertices and computes five outgoing edges per vertex. Blood took 0.87× and 0.86× the C time in that case.',535)
    cap(550,'Listing 1    /    W11 account update in Blood')
    rect(L,562,S,130,light)
    listing=Path('linux/src/ledger/main.blood').read_text().splitlines()[3:13]
    for i,ln in enumerate(listing):
        text(L+29,578+11.6*i,str(i+4),8.25,'K',muted,'r')
        text(L+42,578+11.6*i,ln,9.0,'K',teal if i<2 else ink)
    para(L,707,S,'The method records a balance in x, accepted requests in y and rejections in z. C passes a pointer to an equivalent structure. Over 450,000 transfer cycles the Blood/C ratio was 1.103 on Linux and 0.509 on Windows. The Linux interval (0.767 to 1.816) included parity. The Windows interval (0.506 to 0.540) did not. These results cannot isolate the cost of a method call.',10.1,14.45,lim=788)

def memory():
    page('Peak memory','How much memory did each program use?','For each program, the analysis takes the median peak over 11 launches. Each column pair then summarizes those 31 medians by their middle and highest values. All figures are in MiB.')
    kinds=[('linux','mem'),('win','mem'),('win','ws')]
    rs=[[l,*[f'{v:.2f}' for h,k in kinds for v in (middle(h,l,k),max(val(h,n,l,k) for n in pri))]] for l in langs]
    table(164,['Program','RSS med.','RSS max.','Job med.','Job max.','WS med.','WS max.'],rs,[80]+[72.5]*6,rh=22.1,fs=9.6,emph=0)
    small(331,'Table 12. RSS denotes the peak resident set on Linux. Job denotes peak committed memory charged to the Windows job. WS is the Windows process peak working set. A maximum here is the largest task median, so one unusually high launch cannot determine it by itself [7, 11].',lim=389)
    cap(410,'Figure 7    /    W02 blocked transpose')
    capright(410,'Median peak, MiB')
    x0=L+71; x1=R-43
    for i,(h,k,label) in enumerate([('linux','mem','Linux RSS'),('win','mem','Windows job commit'),('win','ws','Windows working set')]):
        x=L+[0,126,310][i]
        rect(x,425,8,8,[blue,accent,teal][i]);text(x+14,433,label,9.35,'M')
    vals=[val(h,'transpose',l,k) for l in [B,'C'] for h,k in kinds]
    mx=math.ceil(max(vals)/5)*5
    for t in range(0,mx+1,5):
        x=x0+(x1-x0)*t/mx
        line(x,462,x,568)
        text(x,457,t,8.25,'S',muted,'m')
    for i,l in enumerate((B,'C')):
        y=487+55*i
        text(L,y+3,l,10.55,'B')
        for j,(h,k) in enumerate(kinds):
            v=vals[3*i+j];end=x0+(x1-x0)*v/mx; yy=y+(j-1)*14
            rect(x0,yy-4,end-x0,8,[blue,accent,teal][j])
            text(end+5,yy+3,f'{v:.2f}',8.6,'B')
    small(583,'The input and output arrays each contain 1,048,576 double-precision values. Together they occupy 16 MiB before allocator and runtime costs. Compare the same color across languages. The three counters have different definitions.',lim=640)
    narrative(658,'The largest case depends on the runtime','The transpose produced the largest median RSS and job commit for all languages except JavaScript. Node peaked on the four-worker escape-time calculation. Across the 31 tasks, Blood used more memory at the median than C on both systems. On Windows the gap between their working sets was just 0.40 MiB, while their job commit differed by 1.55 MiB. Neither counter measures the live heap alone.',789)

def cpu():
    page('Processor accounting','What a zero CPU reading means','CPU utilization divides accumulated user and kernel time by elapsed process time. One continuously busy logical processor corresponds to 100%. Parallel jobs can exceed that level.')
    def pooled(h,l):
        rr=[r for r in runs[h] if r['block'] and r['name'] in pri and r['lang']==l]
        return 100*sum(r['user']+r['sys'] for r in rr)/sum(r['wall'] for r in rr)
    def z(h,l):return sum(1 for r in runs[h] if r['block'] and r['lang']==l and not r['cpu'])
    small(207,'The index r covers the 341 timed primary launches per language and host. This calculation weights longer jobs more heavily. The appendix instead gives the median utilization for each individual program.',lim=250)
    rs=[]
    for l in langs:
        rs.append([l,*[f'{pooled(h,l):.1f}%' for h in hosts],str(z('linux',l)),str(z('win',l)),str(sum(val('win',n,l,'cpu')==0 for n in names))])
    table(263,['Program','Linux CPU','Win. CPU','Linux zeros','Win. zeros','Win. zero medians'],rs,[81,79,77,82,80,116],rh=22.3,fs=9.55,emph=0)
    small(433,'Table 13. Zero counts cover all 374 timed launches per language on each machine, including the serial controls. The final column counts programs with a median CPU time of zero among the 34 Windows programs per language.',lim=495)
    cap(517,'Figure 8    /    Windows CPU time per launch')
    capright(517,'Launch count')
    freq=collections.Counter(r['user']+r['sys'] for r in runs['win'] if r['block'])
    vals=[freq[0],freq[15.625],freq[31.25],2244-freq[0]-freq[15.625]-freq[31.25]]
    assert sum(vals)==2244 and min(vals)>0
    for i,(t,v) in enumerate(zip(['0 ms','15.625 ms','31.250 ms','More than 31.25 ms'],vals)):
        y=543+i*24
        text(L,y+5,t,9.2,'M')
        rect(L+121,y-4,(S-180)*v/max(vals),10,accent if not i else blue)
        text(R,y+5,f'{v:,}',9.65,'B',ink,'r')
    note(660,119,'551 of 2,244 Windows launches reported zero CPU time','Every Windows CPU total was a multiple of 15.625 ms. In 41 of 204 programs even the median was zero. These programs ran and returned the expected values. The counter was too coarse to resolve many of the shorter runs. Use the high-resolution wall and body timers to study their latency [12]. Longer repeated workloads would permit more precise CPU comparisons.')

def limitations():
    page('Threats to validity','Limits of the evidence','This experiment estimates the performance of specific implementations under two recorded configurations. Six features of the design limit broader conclusions.')
    entries=[
    ('01','Machine and compiler changed together','The Linux VM used GCC for C and C++, while Windows used Clang. The processors, runtime libraries and process launchers also differed. The design cannot isolate the effect of any one of these factors.'),
    ('02','Processor scheduling varied between machines','Linux exposed virtual CPUs. Its control group recorded 41 additional throttled periods between the first and last host snapshots. Windows used logical processors 12 to 15. All 13 snapshots showed AC power with battery saver off. Core type, frequency and thermal history were not recorded.'),
    ('03','Shared generation limits implementation diversity','A common workload specification helps match operations. It can also reproduce a design error across all six languages. One implementation per language leaves idiomatic alternatives, library choices and specialist tuning largely unexplored.'),
    ('04','A fresh process emphasizes initial costs','Each timed process used seed 7 once. Data sizes were fixed. Five seeds supported correctness checks. These trials cannot estimate warmed service throughput, scaling to larger inputs or the benefit of keeping a worker pool alive.'),
    ('05','Uncertainty covers one session per machine','The bootstrap samples timing blocks within a session. It cannot estimate variation across days, builds or new tasks. The 10% threshold is descriptive. No adjustment for multiple comparisons was applied, and small differences should be treated as exploratory.'),
    ('06','Metrics have different meanings','Windows CPU accounting was coarse and memory definitions differ by platform. A single build observation can be sensitive to caches. No measurement captures energy use, developer effort, long-term reliability or the safety of the compiler.') ]
    for i,(no,t,s) in enumerate(entries):
        y=164+103*i
        line(L,y,R,y)
        text(L,y+23,no,11.3,'B',accent)
        text(L+32,y+23,t,11.6,'B',ink)
        para(L+32,y+32,S-32,s,10,14.25,lim=y+100)
    line(L,782,R,782)

def discussion():
    page('Discussion and recommendations','Choosing a metric for the application','The same program can look promising on one measure and lose its advantage on another. Three decisions illustrate how to use the results.')
    narrative(174,'Will the program run as a short command?','On Windows, Blood traversed the graph in 3.36 ms and C in 3.89 ms. From launch through exit, Blood took 21.08 ms and C took 18.87 ms. A caller starting one process per request experiences that second pair of times. The Linux graph traversal favored Blood on both clocks. Measure the full command on the intended machine before relying on a smaller loop time.',290)
    narrative(313,'Will a service reuse the work?','For a persistent service, repeat the target computation inside the same process. Record the first call, the transition to steady state and sustained throughput separately. This is especially important for Node.js and its optimizing runtime [3, 9]. For Python workloads that normally call optimized libraries, a production comparison should include those libraries and data conversion time.',429)
    narrative(450,'Is parallel execution worth the overhead?','The Windows Mandelbrot body in Blood was 1.99× as fast with four workers as it was with one serial sequence. The whole command sped up by only 1.03×. The random-walk command gained more, reaching 1.41×. A useful follow-up would vary input size and worker count to find where concurrency pays for the actual application.',559)
    narrative(581,'How to separate the effects in a replication','Use the same physical machine for both operating systems. Match the compiler release for C and C++, pin equivalent cores and record frequency and power policy. Repeat independent builds and sessions on different days. Include larger inputs and an independently written implementation in each language.',695)
    note(709,74,'What this release establishes','Blood 0.0.25 completed all 34 cases on both systems and passed the specified checks. Its pre-alpha status makes these results a baseline for future releases [1].')

def answers():
    page('Conclusions','Answers to the six research questions','All comparisons below use within-machine measurements. The numbered links return to the corresponding analysis.')
    entries=[
    ('Execution','Blood commands took 15.9% longer than C on Linux and 6.3% longer on Windows. Compared with C++, Blood was faster on Linux and slower on Windows. The wall-time intervals against Rust included parity. Blood took less time than the Python and Node programs overall on both clocks.',7),
    ('Workloads','Breadth-first search and parallel Mandelbrot took at least 10% less time than C on both hosts. Recursive Fibonacci, elevator control, rate limiting, random walks and ridge regression each took at least 10% longer.',10),
    ('Resources','Blood’s median peak RSS was 1.07 MiB on Linux. Its median peak job commit on Windows was 2.36 MiB. Both exceeded the corresponding C measurements. Coarse CPU accounting limits comparisons for short Windows commands.',16),
    ('Concurrency','All three parallel Blood bodies beat their serial controls on both systems. Random walks showed the largest body speedup, 2.08× on Linux and 2.68× on Windows. Those gains fell to 1.90× and 1.41× for the whole command.',12),
    ('Development','Median Blood release builds took 2.89 s on Linux and 1.11 s on Windows, or 11.8× and 3.56× the corresponding C medians. These observations measure the automated build workflow. Human development time remains unknown.',18),
    ('Consistency','The faster implementation changed between Blood and C on 14 of 31 tasks when timing the workload alone. Removing gravity reduced the Linux Blood/C computation ratio from 1.100 to 1.051. On Windows the 95% interval for all 31 tasks included parity.',19)]
    for i,(t,body,n) in enumerate(entries):
        y=160+i*89
        line(L,y,R,y)
        text(L,y+20,'RQ0'+str(i+1),9.25,'B',accent)
        text(L+40,y+20,t,10.8,'B')
        text(R,y+20,'p. '+str(n),9,'B',teal,'r')
        jump(L,y,S,28,n)
        para(L,y+28,S,body,9.75,13.35,lim=y+86)
    note(707,76,'The central finding','Blood approached C’s aggregate computation time on the Windows laptop. That result coexisted with longer command times and slower builds on both systems. Individual algorithms often mattered more than the overall average.')

def availability():
    page('Authorship and reproducibility','Author contributions and data availability','The measurements, source code and analysis accompany this article as a single embedded archive. The data record covers both sessions on 28 December 2026.')
    narrative(173,'Author contribution','Ranasurya Ghosh conceived the comparison, selected the languages and workload domains, planned the study, conducted the Windows experiment and reviewed the results.',249)
    cap(258,'Codex disclosure')
    para(L,269,S,'OpenAI Codex assisted with writing the benchmark test programs and setting up and running the Linux benchmark environment.',10.35,15,lim=318)
    line(L,319,R,319)
    narrative(345,'Inspecting the evidence','Save blood-two-host.zip from the PDF attachments panel, or use the commands below with Poppler and unzip. The audit requires Python 3.12, NumPy and Pillow. The archive includes a SHA-256 manifest and a README with dependency versions.',427)
    rect(L,429,S,79,light)
    for i,t in enumerate(['pdfdetach -saveall Blood-0.0.25-Ranasurya-Ghosh.pdf','unzip blood-two-host.zip && cd blood-two-host','sha256sum -c --quiet SHA256SUMS','python3 audit_pair.py']):
        text(L+12,446+i*16.8,t,9.3,'K')
    rr=[['linux/data, win/data','Run logs, build measurements, host snapshots and summaries'],
        ['linux/checks, win/checks','Rendered images, interface captures and numerical checks'],
        ['linux/src, windows-kit/src','All 204 program sources for each system'],
        ['win/environment.json','Versions, affinity, memory and run settings'],
        ['audit_pair.py','Validation, descriptive statistics and paired bootstrap'],
        ['paper.py, layout.py, equations.py','Manuscript, charts, tables and LaTeX equations']]
    table(528,['Location','Evidence and tools'],rr,[179,336],rh=20.25,fs=9.18,first=2)
    narrative(700,'Repeating the experiments','Work in fresh copies to preserve the logs. Follow linux/README.md for Linux. For Windows, restore_runtime.py retrieves and verifies the omitted CPython archive. Follow windows-kit/START-HERE.txt to run the native suite. The audit of existing results works offline with its dependencies installed.',792)
def parallel():
    page('10    /    multithreading','Four workers and a matched serial control','A speedup above 1 means the same four parts of a workload finished sooner in parallel.')
    ns=bucket['Threads']
    for h,y in zip(hosts,[191,390]):
        cap(y,long[h]+'    /    serial time divided by parallel time')
        rs=[[l,*[mult(speed(h,n,l,k)) for k in ('wall','body') for n in ns]] for l in langs]
        table(y+11,['Language','Wall W17','Wall W18','Wall W19','Body W17','Body W18','Body W19'],rs,[88]+[71]*6,rh=22.2,fs=9.55,emph=0)
    small(577,'Table 8. W17 computes escape times, W18 simulates random walks and W19 tests primes. S01, S02 and S03 are the corresponding serial controls. All shard sums agreed.',lim=622)
    narrative(642,'Scaling and absolute speed answer different questions','Blood used four scoped tasks, each running one shard. On Windows its random-walk body fell from 19.76 ms to 7.38 ms, a 2.68× speedup. C sped up less, yet its parallel body still finished in 5.15 ms. Blood’s full-process speedup was 1.41×. Python’s global interpreter lock limits concurrent bytecode execution [8]. Node creates four worker threads per call [9]. The cost of starting those workers is part of the body.',782)
def render():
    page('11    /    software 3D rendering','Three scenes rendered by Blood','These are the actual seed 7 grayscale frames from the Windows Blood replay. All six implementations produced identical pixel arrays on both machines. Image export ran outside the timed trials.')
    for i,n in enumerate(bucket['Rendering']):
        y=163+194*i; x=L+220;w=R-x
        img('win/checks/'+n+'_blood.png',L,y,204,136)
        cap(y+9,ids[n]+'    /    '+title(n),x)
        small(y+17,description(n),x,w,y+59)
        rr=[[long[h],*[num(val(h,n,l,k)) for l in (B,'C') for k in ('body','wall')]] for h in hosts]
        table(y+63,['Host','B body','B wall','C body','C wall'],rr,[65,56,56,56,56],x=x,w=w,rh=22,fs=9.05,headsize=8.15)
        text(x,y+150,'Blood / C body',9,'M',muted)
        text(R,y+150,'Linux  '+times(rel('linux',n,k='body'))+'     Windows  '+times(rel('win',n,k='body')),9,'B',accent,'r')
        text(L,y+154,'HASH   '+read('win/checks/pixels.json')[n+'_Blood'][:17],8.1,'K',muted)
        line(L,y+173,R,y+173)
    small(746,'Figure 5. B denotes Blood. Times are medians in milliseconds. Each hash is the first 17 hexadecimal digits of SHA-256 over the pixel bytes. The attachment contains all 36 renderer digests.',lim=791)
def interface():
    page('12    /    graphical interfaces','What the GUI benchmark exercises','Each client handles synthetic events, updates its state, lays out rectangles and issues draw commands. A common C adapter renders to a 480 by 320 SDL software surface using the dummy video driver.')
    ns=bucket['GUI']
    for i,n in enumerate(ns):
        x=L+175*i
        img('win/checks/'+n+'.png',x,166,165,110)
        text(x,294,ids[n]+'   '+title(n),10,'B',ink)
        small(304,description(n),x,162,386)
    cap(398,'Table 9    /    Median GUI body time in milliseconds')
    rs=[]
    for h in hosts:
        for n in ns:rs.append([long[h],ids[n],*[num(val(h,n,l,'body')) for l in langs]])
    table(412,['Host','Case',*langs],rs,[78,49]+[64]*6,rh=22.7,fs=9.5,first=2)
    small(583,'Figure 6, above. The saved Windows frame for each interface matched the Linux image exactly. The harness also compared the final buffers across all six implementations within each run.',lim=633)
    narrative(652,'What the shared rendering backend means','The toggle grid repeatedly redraws 240 cells through the same backend. Blood took 86.460 ms and C took 86.452 ms for the full 100-event body. The experiment includes binding costs through ctypes and Koffi. It does not measure interactive display latency, framework ergonomics, accessibility, GPU compositing or the time a developer would take to build a desktop application.',788)
def modeling():
    page('13    /    numerical workloads','Simulation and model training','The physics tests integrate state over multiple steps. Four learning tests optimize model parameters. The convolution and recurrent tests measure inference only.')
    ns=bucket['Physics']+bucket['Networks']+bucket['Learning']
    table(161,['Case','Program','Linux ms','Win. ms','Linux B/C','Win. B/C'],
        [[ids[n],title(n),*[num(val(h,n,B,'body')) for h in hosts],*[times(rel(h,n,k='body')) for h in hosts]] for n in ns],
        [48,151,75,75,81,81],rh=21,fs=9.25,first=2)
    small(381,'Table 10. Milliseconds refer to the median Blood body. The right columns give Blood/C body ratios. The gravity result differs sharply between hosts. Neither run includes a profile that isolates the cause.',lim=432)
    cap(452,'Independent training checks    /    Seed 7')
    ml=read('win/checks/ml.json')
    rr=[]
    for n,count in [('xorfit',4000),('means',24),('ridge',48),('svm',20)]:
        a,b=ml[n+'_loss'];rr.append([title(n),f'{count:,}',f'{a:.5g}',('' if n=='xorfit' else f'{b:.5g}')])
    table(465,['Workload','Rounds','After one round','After final round'],rr,[165,93,128,129],rh=21.7,fs=9.3)
    small(584,'Table 11. Recorded loss from separate Python replays decreased in all four cases. Loss scales differ by task. These checks do not establish held-out accuracy or convergence to an optimal model.',lim=637)
    narrative(651,'Physical checks and limitations','The softened gravity test updates 96 planar bodies for 72 steps. The largest aggregate velocity residual in the replay was 2.22 × 10<super>−16</super>. The reaction and wave checks verified finite fields and fixed boundary values. Those checks cannot establish long-run numerical stability. No tested program uses GPU kernels or a tensor library.',787)
def dev_page():
    page('15    /    development workflow','From generated source to a first result','No human developers were timed. Generation, build or check, and the complete cycle were measured once for every program on each host. These numbers describe the automated implementation workflow.')
    for h,y in zip(hosts,[168,385]):
        cap(y,long[h]+'    /    medians across the 31 primary tasks')
        rr=[]
        for l in langs:
            rr.append([l,num(middle(h,l,'gen')),num(middle(h,l,'build')),num(med(dev[h][n,l]['smoke']['wall'] for n in pri)),num(middle(h,l,'cycle')),num(middle(h,l,'size')),str(middle(h,l,'sloc'))])
        table(y+10,['Program','Gen ms','Build ms','First ms','Cycle ms','File KiB','Lines'],rr,[82,65,86,72,86,71,52],rh=22.4,fs=9.55,emph=0)
    small(565,'Table 14. First is a smoke run on seed 7. Cycle includes orchestration and output parsing. Independently calculated medians need not add up. File size is the executable for compiled programs and the source script for Python and JS. Lines count nonblank lines in the main source.',lim=622)
    narrative(643,'Build cost was the most consistent trade-off','The ratio of median Blood build time to median C build time was 11.8 on Linux and 3.56 on Windows. Compiler caches and prior pilot builds can affect those results. Python bytecode compilation and Node syntax checks do less work than a native release build. The log excludes manual debugging and porting time. Six early serial builds in Blood and Rust failed type checks on Linux. The timings cover corrected versions. ',780)
def stability():
    page('16    /    sensitivity analysis','How much did the timings move?','Within-host variation matters when interpreting small differences. Here each point is a geometric mean of 31 paired Blood/C ratios using just one timed block.')
    cap(171,'Figure 9    /    Block-level ratios in run order')
    key(R-118,171,'linux');key(R-64,171,'win')
    for col,k in enumerate(['wall','body']):
        u=L+col*265; x0=u+26; x1=u+241
        text(u,200,'Process time' if not col else 'Workload body',10.5,'B')
        def y(v):return 359-(v-.9)*285
        for v in [.9,1,1.1,1.2,1.3,1.4]:
            text(u+20,y(v)+2.6,f'{v:.1f}',8.2,'S',muted,'r')
            line(x0,y(v),x1,y(v),muted if v==1 else rule,1 if v==1 else .45)
        for i in range(11):text(x0+i*(x1-x0)/10,375,str(i+1),8,'M',muted,'m')
        for h in hosts:
            vals=[gm(samples[h,n,B][k][i]/samples[h,n,'C'][k][i] for n in pri) for i in range(11)]
            for i,v in enumerate(vals):
                x=x0+i*(x1-x0)/10
                if i:line(x-(x1-x0)/10,y(vals[i-1]),x,y(v),colors[h],1.2)
                (dot if h=='linux' else square)(x,y(v),2.5 if h=='linux' else 4.8,colors[h])
    small(392,'The horizontal axis gives the timing block. The vertical axis gives the Blood/C ratio. The principal estimator instead takes each program’s median across the eleven blocks before forming workload ratios.',lim=434)
    rr=[]
    for h in hosts:
        for k in ['wall','body']:
            ratios=[group(h,k=k,ns=[a for a in pri if a!=n]) for n in pri]
            v=med((m[h,n,B][k[0]+'3']-m[h,n,B][k[0]+'1'])/val(h,n,B,k) for n in pri)
            rr.append([long[h],k.capitalize(),times(group(h,k=k)),times(min(ratios)),times(max(ratios)),f'{100*v:.1f}%'])
    table(448,['System','Clock','All 31','Omit one, low','Omit one, high','IQR / median'],rr,[80,62,74,93,101,95],first=2,rh=22,fs=9.4)
    small(568,'Table 15. The extremes come from dropping each primary workload once and recomputing the ratio over 30 cases. The last column is the median relative interquartile range for Blood programs.',lim=614)
    narrative(640,'Gravity has unusual leverage on the Linux body estimate','The gravity body took 4.356× as long as C on Linux, versus 1.004× on Windows. Omitting it moves the Linux body aggregate from 1.100× to 1.051×. On Windows, omitting ridge regression moves the body estimate just below parity. The primary analysis retains both workloads. Resampling blocks cannot remove systematic bias or prove that timings are independent over time.',783)
def references():
    page('19    /    sources','References and appendix guide','The references describe the toolchain, research methods and operating-system counters. The raw timings come from the two run logs bundled with the article.')
    y=163
    for a,b,c in refs:
        y=para(L,y,S,a,9.45,12.55,lim=658)
        link(L+13,y+11,b,c);y+=23
    print('Reference end',y)
    text(L,604,'MARKS ON PAGE 2',8.2,'B',accent)
    link(L+94,604,'Blood by Anomaly','https://github.com/anomalyco/blood/blob/v0.0.25/docs/assets/blood.svg')
    link(L+200,604,'Platform and language icons via Devicon 2.17.0','https://github.com/devicons/devicon/tree/v2.17.0/icons')
    small(611,'Tux by Larry Ewing, created with GIMP. The marks identify the projects and imply no endorsement.',lim=639)
    line(L,642,R,642)
    sec(668,'Appendix A    /    Per-program measurements')
    small(681,'Pages 25-55 present the 31 primary workloads. Pages 56-58 cover the serial controls. Each page shows all six implementations on both systems. Select a case on page 9 or a family on page 4 to jump to its data.',lim=731)
    for i,(label,no) in enumerate([('Workload map',4),('Ratio matrix',9),('First case',25),('Serial controls',56)]):
        x=L+131*i;rect(x,748,121,30,light);text(x+60.5,767,label,9.55,'B',teal,'m');jump(x,748,121,30,no)
def appendix():
    picks=np.random.default_rng(82761).integers(0,11,(5000,11))
    def case_ratio(h,n,k):
        def draws(l):return np.median(np.array(samples[h,n,l][k])[picks],axis=1)
        a,b=np.quantile(draws(B)/draws('C'),[.025,.975])
        return f'{rel(h,n,k=k):.3f} [{a:.3f}, {b:.3f}]'
    for i,n in enumerate(names):
        page('Appendix A    /    '+tasks[n]['family'],ids[n]+'   '+title(n),description(n),f'PROGRAM RESULTS     /     {i+1:02d} OF 34')
        cap(154,'Seed 7 output    /    '+fmtcheck(ref[n][0]))
        capright(154,'Shared draft interval    '+f'{draft[n]:.2f} s')
        for h,yy in zip(hosts,[179,369]):
            text(L,yy,long[h]+('    /    Peak RSS' if h=='linux' else '    /    Peak job commit'),10.3,'B',colors[h])
            text(R,yy,'Blood / C     wall  '+case_ratio(h,n,'wall')+'      body  '+case_ratio(h,n,'body'),9.0,'M',ink,'r',355)
            rr=[]
            for l in langs:
                d=m[h,n,l]
                rr.append([l,num(d['gen']),num(d['build']),num(d['cycle']),num(d['wall']),num(d['w1'])+' - '+num(d['w3']),num(d['body']),num(d['cput']),f"{d['cpu']:.1f}",f"{d['mem']:.2f}",str(d['sloc'])])
            table(yy+10,['Program','Gen','Build','Cycle','Wall','Wall Q1 - Q3','Body','CPU ms','CPU %','MiB','Lines'],rr,
                  [53,40,54,54,47,93,49,46,40,42,34],rh=20.5,fs=8.65,headsize=7.95,emph=0)
        cap(548,'Blood body times    /    11 timed launches in block order')
        capright(548,'Independent scales, ms')
        for j,h in enumerate(hosts):
            xx=L+j*266;w=249
            vals=samples[h,n,B]['body'];hi=max(vals);lo=min(vals)
            text(xx,569,long[h],9.7,'B',colors[h])
            text(xx+w-3,569,f'Range  {num(lo)} to {num(hi)}',8.5,'M',muted,'r')
            def y(a):return 639-56*(a-lo)/(hi-lo or 1)
            line(xx,639,xx+w-4,639,rule,.55)
            for k,v in enumerate(vals):
                x=xx+4+k*(w-13)/10
                if k:line(x-(w-13)/10,y(vals[k-1]),x,y(v),colors[h],1.15)
                (dot if not j else square)(x,y(v),2.15 if not j else 4.15,colors[h])
                text(x,653,k+1,7.75,'S',muted,'m')
        line(L,665,R,665)
        small(677,'Times are in milliseconds. Gen, build or syntax check, and cycle through first output are single observations. The draft interval covers the shared automated specification, including any intervening work. Serial controls reuse the corresponding parallel interval. No human coding times were measured.',lim=722)
        small(725,'Brackets give pointwise 95% bootstrap intervals for Blood/C ratios. Q1 and Q3 bound the middle half of wall times. Runtime and memory columns are separate medians. Windows CPU can round to zero. RSS and job commit differ. Lines count nonblank lines.',lim=768)
        text(L,786,'Back to workload map',8.85,'B',teal);jump(L,774,135,17,4)
        text(R-111,786,'Clocks   /   5',8.85,'B',teal,'r');jump(R-175,775,67,15,5)
        text(R,786,'Resources   /   16–17',8.85,'B',teal,'r');jump(R-101,775,101,15,16)

def main():
    start('base.pdf')
    for f in (cover,systems,questions,map_page,protocol,validity,pairings,clocks,heat,families_page,core_examples,parallel,render,interface,modeling,memory,cpu,dev_page,stability,limitations,discussion,answers,availability,references,appendix):f()
    assert D.number==58
    end()
    from equations import insert_equations
    insert_equations('base.pdf','manuscript.pdf')
if __name__=='__main__':main()
