from layout import *
import layout as draw
import analysis as an
an.load_data()
from analysis import *
import fitz,zipfile,io
root=Path.cwd()
out=root.parent/'output/pdf';tmp=root.parent/'tmp/pdfs'
tmp.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
study='Blood-0.0.25-benchmark'
export()
def name(n):
    return tasks[n][1]+(' (serial)' if n.startswith('s_') else '')
def mid(k,l='Blood',ns=None):return middle(l,k,ns)
def reading(n,l='Blood',k='wall'):return m[n,l][k]
def family(n):return tasks[n][0]
def g(l,k='wall',base='C',ns=None):return group(l,base,k,ns)
def cv(l,k='wall',base='C'):return ci(l,base,k)
def times(a,b='C',k='wall'):return mult(g(a,k,b))
def spread(l,k='wall',base='C'):
    lo,hi=cv(l,k,base);return rat(lo)+' to '+rat(hi)
def side(y,title,body,end):
    text(L,y,title,11,'B',teal,mw=115)
    para(L+129,y-11,S-129,body,10.05,14.2,lim=end)
def label(n):return ids[n]+'   '+name(n)
def reportcards():
    for pair in range(17):
        pairkeys=allkeys[pair*2:pair*2+2]
        page('Appendix A    /    program measurements',ids[pairkeys[0]]+'   /   '+ids[pairkeys[1]],'Each row describes one program. Times are in milliseconds except for the shared specification interval. The highlighted row identifies Blood.','PROGRAM RESULTS     /     %02d OF 17'%(pair+1))
        for i,n in enumerate(pairkeys):
            y=165+i*269
            cap(y,ids[n]+'    /    '+family(n))
            text(R,y,'SHARED INTERVAL   '+f'{writing[n]:.2f} s',8.45,'B',muted,'r')
            text(L,y+23,name(n),15.5,'T')
            para(L,y+31,S,tasks[n][2],9.65,13.2,'S',muted,y+60)
            rows=[]
            for l in langs:
                d=m[n,l]
                rows.append([l,f"{d['gen']:.2f}",num(d['build']),num(d['cycle']),num(d['wall']),num(d['w1'])+' - '+num(d['w3']),num(d['body']),num(d['cput']),f"{d['cpu']:.1f}",f"{d['rss']:.2f}"])
            bot=table(y+63,['Program','Gen','Build¹','Cycle','Wall','Wall Q1 - Q3','Body','CPU ms','CPU %','MiB'],rows,[54,38,56,57,51,98,48,51,43,43],rh=20.25,fs=8.85,headsize=8.05,emph=0)
            text(L,bot+16,'Seed 7 output',8.8,'B',muted)
            text(L+70,bot+16,fmtcheck(m[n,'C']['answer']),9.1,'K',ink)
            text(R,bot+16,'Blood / C wall   '+mult(ratio(n,'Blood'))+'     |     body   '+mult(ratio(n,'Blood',field='body')),9.1,'M',accent,'r')
            text(L,bot+34,'Source lines',8.65,'B',muted)
            text(L+70,bot+34,'     '.join(l+'  '+str(m[n,l]['sloc']) for l in langs),8.65,'M',ink)
            line(L,bot+47,R,bot+47)
        cap(703,'How to read the measurements')
        para(L,711,S,'Gen covers source generation and writing. ¹Build is a release build or a Python / JavaScript syntax check. Cycle spans generation through one successful run. Each was recorded once after implementation. The shared interval covers the common draft and may include other work. These times exclude human effort.',9.1,12.6,'S',muted,754)
        para(L,757,S,'Wall, body, CPU time, CPU percentage and peak RSS are separate medians of 11 fresh processes. Q1 and Q3 bound the middle half of wall times. Source counts include all nonblank lines of the program file.',9.1,12.6,'S',muted,793)
def context():
    page('01    /    scope and related work','Which Blood is under test?','The subject is Anomaly’s Blood 0.0.25 for Linux x86-64, released on 27 December 2026 [1]. All measurements refer to that compiler and its bundled runtime.')
    sec(174,'A young toolchain with a native back end')
    para(L,186,S,'Blood compiles to native code and WebAssembly. Its project describes pre-alpha stability, including known gaps in the ownership checker [1]. The language checks ownership at compile time, uses explicit services for effects and offers scoped parallel tasks [2]. The experiment tests native executables. It cannot establish safety guarantees or predict later compiler releases.',lim=268)
    rect(L,277,S,117,light)
    code=['fn State.step(mut obj: State, amount: i64) -> i64 {','    if ((obj.x + amount) >= 0i64) {','        obj.x = (obj.x + amount)','        obj.y = (obj.y + 1i64)','        return amount','    }','    obj.z = (obj.z + 1i64)','    return 0i64','}']
    for j,v in enumerate(code):text(L+12,291+11.7*j,v,9.05,'K',ink)
    small(401,'Listing 1. The generated Blood method in W11 applies a transaction or counts a rejected debit. The mutable receiver gives the method exclusive access to the account state.',lim=438)
    sec(467,'What the comparison can test')
    para(L,479,S,'Matched algorithms isolate some implementation choices. The same loop order, state transitions and stopping rules run in every language. Native representations still differ. Blood and Rust use vectors, C uses allocated buffers, C++ uses standard vectors, JavaScript uses typed arrays, and Python uses lists. A language ranking based on these programs would also rank their compilers, runtimes and data layouts.',lim=573)
    sec(600,'Why full runs and timed bodies both matter')
    para(L,612,S,'Prior work distinguishes startup from steady-state performance [3] and identifies repeated runs and environmental layout as sources of measurement uncertainty [4, 5]. Here, a fresh process models a small command-line job. A second clock surrounds the computation. It retains first-use costs that occur inside the timed function, including any just-in-time compilation.',lim=700)
    note(714,69,'Reading the evidence','For a short command, start with wall time. For a reusable numerical routine, inspect the body and repeat-in-process tests. For parallel work, compare the matched serial controls.')
def map_page():
    page('02    /    experimental design','A map of the 31 workloads','Each primary workload has six standalone implementations. Three additional serial programs per language repeat the exact four shards of the parallel workloads.')
    rows=[]
    for f,ns in within.items():
        rows.append([ids[ns[0]]+' - '+ids[ns[-1]],f,'  /  '.join({
            'gemm':'Product','transpose':'Transpose','lu':'LU solve','lcg':'Recurrence','fib':'Fibonacci','queens':'Queens','heap':'Heap sort','bfs':'BFS','edit':'Edit distance','union':'Disjoint sets','ledger':'Ledger','lift':'Elevator','bucket':'Token buckets','spheres':'Ray casting','torus':'Sphere tracing','terrain':'Height field','p_escape':'Escape times','p_paths':'Walks','p_primes':'Primes','panel':'Dashboard','grid':'Toggle grid','scroll':'Virtual list','gravity':'Gravity','reaction':'Reaction-diffusion','wave':'Wave field','xorfit':'XOR fitting','conv':'Convolution','rnn':'Recurrent net','means':'K-means','ridge':'Ridge','svm':'Linear SVM'}[n] for n in ns)])
    rows.append(['S01 - S03','Serial controls','Escape times  /  Walks  /  Primes'])
    table(161,['IDs','Family','Tasks in ID order'],rows,[83,109,324],rh=23,fs=9.65,first=3)
    small(446,'Table 1. IDs link the figures to Appendix A. Every case uses a deterministic, synthetic input. The three controls are excluded from cross-workload aggregates to avoid double-counting.',lim=483)
    sec(504,'Design choices that affect interpretation')
    side(539,'Objects','These cases exercise encapsulated state and method calls. Blood uses struct methods, C uses structs and functions, Rust uses impl blocks, and the others use classes or structs. The study does not test inheritance or dynamic dispatch.',604)
    side(620,'Numerical tasks','Every solver and training loop runs on the CPU with scalar source code. Compilers may vectorize. No BLAS, NumPy, tensor framework or GPU performs the timed work. The Python results therefore describe Python-level loops.',690)
    side(704,'Interfaces','The clients implement event response, state, layout and draw commands. A shared C adapter calls SDL2. This holds the backend fixed while retaining language binding costs. The test excludes accessibility, text shaping and toolkit ergonomics.',785)
def methods():
    page('03    /    methods','Machine and measurement protocol','The experiment ran on 28 December 2026 inside one Linux virtual machine. The cgroup logged 41 throttled periods during testing. No run was discarded.')
    table(160,['Component','Observed configuration or invocation'],[
        ['Host','AMD EPYC 7763 as exposed by KVM, 5 vCPUs, 16 GiB cgroup limit'],
        ['System','Debian 13.7, Linux 6.18.64, glibc 2.41, 4 CPU equivalents per 100 ms'],
        ['Blood','0.0.25, store e480e909, Clang 19.1.7, build --release --opt 3 [1, 2]'],
        ['C and C++','GCC / G++ 14.2.0, GNU C17 / C++20, -O3 -march=x86-64-v3 -ffp-contract=off'],
        ['Rust','rustc 1.101.0, edition 2021, opt-level=3, target-cpu=x86-64-v3'],
        ['Python','CPython 3.12.14, default GIL, standard interpreter flags'],
        ['JavaScript','Node.js 24.22.3, V8 13.6.233.17, default JIT settings'],
        ['Graphics','SDL 2.32.4 software renderer, dummy video driver, Koffi 3.5.1 for Node.js']
    ],[102,414],rh=21.6,first=2,fs=9.15)
    sec(386,'A randomized block contains all 204 programs')
    para(L,398,S,'The driver first checks every build with input 7. In block zero, each process computes seeds 7 through 11 in sequence. The next 11 blocks start a new process for every program with seed 7. The driver shuffles workload order and then language order within a workload using seed 59673. Only one benchmark launches at a time, with affinity to virtual CPUs 1 through 4. File caches remain active.',lim=484)
    sec(504,'Two clocks and one resource record per run')
    para(L,516,S,'A compiled launcher uses CLOCK_MONOTONIC immediately before posix_spawnp and after wait4 [7]. The process interval includes startup, computation, output and exit. The body clock covers the kernel, including initialization, allocation and worker coordination. Each program prints its seed, result and body duration. No measurement subtracts an estimated startup baseline.',lim=603)
    rect(L,613,S,57,light)
    mathline(L+S/2,646,r'U=100\,\frac{t_{\mathrm{user}}+t_{\mathrm{system}}}{t_{\mathrm{wall}}}\quad\quad R=\frac{\mathrm{ru\_maxrss}}{1024}\ \mathrm{MiB}',13.5,ink,'c')
    small(679,'Equation 1. CPU utilization uses one logical CPU as 100%. Linux wait4 reports peak resident memory in KiB [7]. CPU time includes worker threads. RSS includes shared resident pages and excludes uncommitted virtual memory.',lim=727)
    small(737,'Runtime memory and CPU figures exclude compiler activity. Both include language runtime overhead. Precompiled executables, scripts and syntax checks have different deployment requirements.',lim=787)
def validation():
    page('04    /    analysis plan','Comparability and uncertainty','The primary comparisons give each workload one vote. A short routine has the same influence as a longer simulation. Serial controls inform scaling only.')
    sec(170,'What a ratio represents')
    para(L,184,S,'For each language and workload, take the median of 11 fresh runs. Divide by the corresponding C median. Summarize these 31 ratios with a geometric mean [6]. A value of 1.20 means the program took 20% longer than C. Values below 1 favor the language in the numerator.',lim=251)
    rect(L,256,S,67,light)
    mathline(L+S/2,296,r'G_L=\exp\!\left(\frac{1}{31}\sum_{i=1}^{31}\ln\frac{\widetilde{t}_{i,L}}{\widetilde{t}_{i,C}}\right)',15,ink,'c')
    small(332,'Equation 2. The tilde denotes a median over process launches. The same computation is applied separately to wall and body times. Different baselines are named in the relevant figures.',lim=373)
    sec(391,'Uncertainty within this machine')
    para(L,404,S,'The plotted 95% intervals resample the 11 whole measured blocks with replacement 5,000 times, preserving language and task pairing. Each resample recomputes the medians and geometric mean. The limits are the 2.5th and 97.5th percentiles. They describe repeat-run variation conditional on this suite. They omit machine, compiler version, implementation and workload selection uncertainty.',lim=493)
    sec(508,'Checks before interpretation')
    side(541,'Output agreement','All 204 programs ran on five inputs and in 11 single-input trials. Discrete outputs had to match exactly. Matrix, physics and learning results used a tolerance of 10<super>-7</super> absolute or 10<super>-8</super> relative, whichever was larger. All 3,264 parsed results matched their C references exactly.',601)
    side(617,'Independent checks','NumPy reproduced the product, transpose and linear solve. Additional checks used iterative Fibonacci, set-based queens search, built-in sorting, a deque traversal, a two-row edit distance and a prime sieve. The serial and parallel results also matched.',680)
    side(698,'Residual risk','Checksums can hide offsetting errors. All ports share an algorithm specification and can share a bug. Selected cross-checks, image comparisons and training diagnostics strengthen the evidence without proving model or compiler correctness.',775)
def heat():
    page('05    /    results','Fresh-process latency','Each cell is median wall time divided by the C median in the same row. Teal means faster than C. Red means slower. The C column reports milliseconds.')
    y=161;dx=56.4;left=R-6*dx
    heads=['C, ms','Blood','C++','Rust','Python','JS']
    rect(L,y,S,19,ink);text(L+6,y+13,'ID     Workload',8.7,'B',white)
    for j,t in enumerate(heads):text(left+(j+.5)*dx,y+13,t,8.65,'B',white,'m')
    y+=19;rh=16.8
    for i,n in enumerate(mainkeys):
        if i and family(n)!=family(mainkeys[i-1]):line(L,y,R,y,muted,.7);y+=2
        if i%2:rect(L,y,left-L,rh,light)
        text(L+4,y+11.55,ids[n],8.3,'M',muted)
        text(L+31,y+11.55,name(n),8.8,'M',ink,mw=left-L-35)
        for j,l in enumerate(['C','Blood','C++','Rust','Python','JS']):
            v=ratio(n,l)
            fill=light if not j else mix(teal if v<1 else accent,min(.93,.2*abs(math.log2(v))))
            rect(left+j*dx+.5,y+.4,dx-1,rh-.8,fill)
            col=white if j and abs(math.log2(v))>3.1 else ink
            text(left+(j+.5)*dx,y+11.55,num(reading(n,'C')) if not j else mult(v),8.8,'B' if j==1 else 'S',col,'m',dx-3)
        y+=rh
    line(L,y,R,y)
    small(y+9,'Figure 1. Shading follows the log ratio and saturates at the ends of the scale. A 2× cell denotes twice the C elapsed time. Small color differences provide no significance test. Absolute times and interquartile ranges appear in Appendix A.',lim=790)
def body_page():
    page('06    /    results','Time inside the workload','The body interval begins after argument parsing and ends before printing. Each dot compares Blood with a native peer for the same timed function. The axis uses a logarithmic scale.')
    peers=['C','C++','Rust']
    for i,l in enumerate(peers):
        dot(L+10+78*i,164,3,palette[l]);text(L+18+78*i,167,'Blood / '+l,8.7,'M')
    text(R,167,'Shorter in Blood   <   1   >   Longer in Blood',8.8,'B',muted,'r')
    x0=L+166;x1=R-61
    vals=[ratio(n,'Blood',l,'body') for l in peers for n in mainkeys]
    lo=min(-1,math.floor(math.log2(min(vals))));hi=max(1,math.ceil(math.log2(max(vals))))
    def X(v):return x0+(math.log2(v)-lo)/(hi-lo)*(x1-x0)
    y=196;rh=16.65
    for i,n in enumerate(mainkeys):
        if i%2==0:rect(L,y+i*rh,S,rh,light)
    for k in range(lo,hi+1):
        x=X(2**k)
        line(x,y-2,x,y+len(mainkeys)*rh,accent if k==0 else rule,1 if k==0 else .5)
        if hi-lo<10 or k%2==0:text(x,y-8,f'{2**k:g}×',8.2,'M',muted,'m')
    text(R,y-8,'vs C',8.4,'B',accent,'r')
    for i,n in enumerate(mainkeys):
        yy=y+(i+.5)*rh
        text(L+3,yy+3,ids[n],8.1,'M',muted)
        text(L+30,yy+3,name(n),8.55,'M',ink,mw=127)
        for j,l in enumerate(peers):dot(X(ratio(n,'Blood',l,'body')),yy+(j-1)*3.9,2.25,palette[l])
        text(R-2,yy+3,mult(ratio(n,'Blood','C','body')),8.55,'B',accent,'r')
    small(726,'Figure 2. Each point is a ratio of two body medians. Bodies include allocation and any binding or worker setup performed by the kernel. Compiler optimization, code layout and instruction selection can all affect short intervals. No constant timer cost is subtracted.',lim=785)
def thread_page():
    page('07    /    concurrency','Does four-way execution help?','The numerator is the wall median of a serial run of the same four partitions. A ratio above 1 indicates a shorter threaded run. Both programs return the same sum.')
    heads=['Language','Escape','CPU %','Walks','CPU %','Primes','CPU %']
    rows=[]
    for l in langs:
        r=[l]
        for n in controls:
            p='p_'+n[2:];v=reading(n,l)/reading(p,l)
            r.extend([(mult(v),teal if v>1 else accent),f"{reading(p,l,'cpu'):.1f}"])
        rows.append(r)
    table(166,heads,rows,[90,76,61,76,61,76,61],24,10.0,emph=0)
    small(343,'Table 2. Speedup uses process wall time. CPU % applies only to the threaded program. Each utilization percentage is a median of per-process ratios. More than 100% indicates aggregate use above one logical CPU.',lim=391)
    sec(416,'Three ways of dividing the work')
    side(448,'Escape times','Each task receives a horizontal strip of the complex plane. Points near the boundary need more iterations. Equal strip size therefore allows load imbalance.',492)
    side(510,'Walks','Each task runs 600,000 dependent generator steps with its own state. Four independent streams remove the need to share mutable data inside the loop.',553)
    side(572,'Primes','Each task tests 8,000 candidates. Early factors stop the search for many composite numbers. Work per candidate varies and there is no shared sieve.',618)
    sec(642,'What the scaling test includes')
    para(L,655,S,'Blood uses scoped forks with PoolTasks and BLOOD_THREADS=4. The native peers create four pthreads, std::threads or Rust threads. CPython submits four jobs to a ThreadPoolExecutor with the GIL active [8]. Node starts four worker isolates and waits for exit [9]. These arrangements pay different startup costs. A pool can run fewer jobs simultaneously than its permitted maximum.',lim=748)
    npos=sum(reading(n,'Blood')>reading('p_'+n[2:],'Blood') for n in controls)
    small(753,f'Blood shortened {npos} of 3 median wall times. The 1.03× escape-time result leaves little margin over noise. The 1.90× walk speedup was the largest of the three.',lim=795)
def render_page():
    page('08    /    graphics','Three 3D software renderers','Actual 8-bit grayscale output from the seed 7 Blood programs. The frame export was enabled only for verification. The timed variants retain the pixels in memory and return a weighted sum.')
    captions=[
    ('Nearest-hit ray casting','A perspective ray tests six spheres. The closest hit determines diffuse shading. A vertical gradient fills rays that miss.'),
    ('Sphere tracing','A ray advances by a fraction of the distance to a tilted torus. The shade encodes how many steps the ray required.'),
    ('Terrain projection','A perspective projection maps 307,200 height samples into a depth buffer. The small gaps at the lower edge come from point sampling.')]
    for i,n in enumerate(within['Rendering']):
        y=159+i*185
        png=Path('checks')/(n+'_blood.png')
        assert png.exists()
        h=153 if i!=1 else 155
        img(png,L,y,233,h)
        x=L+251
        cap(y+11,ids[n]+'    /    '+('192 × 128' if i==1 else '256 × 168')+' px',x)
        text(x,y+36,captions[i][0],13,'T')
        para(x,y+44,R-x,captions[i][1],9.6,13.2,lim=y+107)
        line(x,y+112,R,y+112)
        text(x,y+128,'Blood body',9.1,'M',muted)
        text(R,y+128,num(reading(n,'Blood','body'))+' ms',9.65,'B',accent,'r')
        text(x,y+146,'Pixel sum, weighted',9.1,'M',muted)
        text(R,y+146,fmtcheck(m[n,'C']['answer']),9.25,'K',ink,'r')
        if i<2:line(L,y+168,R,y+168)
    small(717,'Figure 3. The verification builds export each integer intensity before the checksum loop. The six languages produced identical pixel arrays for all three scenes. The PDF scales the raw frames to fit. No smoothing or retouching was applied to the stored pixel data.',lim=785)
def interface_page():
    page('09    /    interfaces','Event handling and drawing','Three clients in each language draw to a 480 × 320 SDL window using the dummy video driver. A synthetic SDL user event enters the queue on each frame. The client receives it, updates state and redraws.')
    w=(S-18)/3
    for i,n in enumerate(within['GUI']):
        x=L+i*(w+9)
        img(Path('checks')/(n+'.png'),x,165,w,2*w/3)
        text(x,294,label(n),9,'B',ink)
    small(309,'Figure 4. Final frames for the dashboard, toggle grid and virtual list. The saved 32-bit surfaces from all six language versions matched byte for byte within each task.',lim=351)
    sec(371,'Elapsed time including initialization and teardown')
    rows=[]
    for l in langs:
        row=[l]
        for n,numframes in zip(within['GUI'],[120,100,150]):
            row+=[num(reading(n,l)),num(reading(n,l,'body')/numframes)]
        rows.append(row)
    table(387,['Language','Panel ms','per frame','Grid ms','per frame','List ms','per frame'],rows,[86,72,72,72,72,72,72],23.1,9.8,emph=0)
    small(558,'Table 3. Per-frame figures divide the median body time by 120, 100 and 150 frames respectively. They include window creation, event traffic, draw calls, a final readback and cleanup. They are averages over a scripted workload.',lim=608)
    sec(633,'Binding costs and the display boundary')
    para(L,645,S,'The shared adapter performs SDL initialization, rectangle fills, event injection and retrieval, presentation, readback and checksum reduction. The program decides what to draw. Blood uses an extern service, C and C++ link directly, Rust uses an extern block, Python uses ctypes and Node uses Koffi. The grid makes 24,000 cell draws, so call overhead can matter even when the rendering backend is shared.',lim=738)
    small(751,'This design cannot estimate screen refresh, input-to-photon delay, window-manager cost or developer experience in Blood’s native UI package.',lim=792)
def learning():
    page('10    /    model checks','Physics, networks and training','The workload bodies use double-precision arithmetic and deterministic initial conditions. These checks test numerical behavior on synthetic inputs. They do not estimate application accuracy on real data.')
    sec(170,'Training objectives over the first and last pass')
    vals=json.loads(Path('checks/ml.json').read_text())
    rows=[]
    for n,obj in zip(['xorfit','means','ridge','svm'],['Squared error','Cluster SSE','Squared error','Hinge loss']):
        a,b=vals[n+'_loss']
        rows.append([ids[n],name(n),obj,f'{a:.4f}',f'{b:.4f}' if b>0.001 else f'{b:.2e}',num(reading(n,'Blood','body'))])
    table(187,['ID','Model','Sum over pass','First','Last','Blood ms'],rows,[40,127,106,75,84,72],24,9.5,first=3)
    small(317,'Table 4. Losses from separate instrumented Python runs at seed 7. Blood ms is the measured median body time of the full training job. Training checksums include parameters as well as losses. The cluster score sums squared distances. The ridge score excludes the penalty.',lim=369)
    sec(391,'What the network computes')
    para(L,401,S,'The XOR example trains a two-input network with eight softsign hidden units and a scalar linear output. Each sample updates all parameters by backpropagation. W27 performs a valid convolution with ReLU. W28 applies a recurrent layer over 1,200 steps. Only W26 trains neural weights.',lim=471)
    rect(L,477,S,58,light)
    mathline(L+S/2,510,r'h(z)=\frac{z}{1+|z|}\qquad h^{\prime}(z)=\frac{1}{(1+|z|)^2}',13.7,ink,'c')
    small(544,'Equation 3. The softsign function and derivative used in W26. Its near-zero loss describes four memorized XOR inputs. No held-out evaluation was performed.',lim=587)
    sec(610,'Numerical invariants in the physics programs')
    para(L,625,S,'Gravity applies softened pair forces and advances positions after the velocity update. In an instrumented run, the maximum absolute change in either total velocity component was below 10<super>-12</super>. The two field solvers retained their specified outer boundaries and finite values.',lim=696)
    para(L,703,S,'The final Gray-Scott concentrations spanned 0.287 to 1.000 and 0.000 to 0.376. Membrane displacement ranged from -0.035 to 0.058. These checks can detect gross errors. They do not establish convergence under grid refinement or long-horizon stability.',lim=785)
def resources():
    page('11    /    resource use','Peak memory and CPU time','Peak RSS measures resident process pages. The operating system may share some pages, and a runtime may reserve memory without touching it. Small values warrant particular caution.')
    sec(170,'Distribution of peak RSS across programs')
    vals={l:[reading(n,l,'rss') for n in mainkeys] for l in langs}
    xs=[x for a in vals.values() for x in a]
    lo=2**math.floor(math.log2(min(x for x in xs if x>0)));hi=2**math.ceil(math.log2(max(xs)))
    def X(v):return L+78+(math.log2(max(v,lo)/lo)/math.log2(hi/lo))*(S-145)
    step=lo
    while step<=hi:
        x=X(step);line(x,204,x,376,rule,.55)
        text(x,195,f'{step:g}',8.6,'M',muted,'m');step*=2
    text(R,195,'MiB',8.7,'B',muted,'r')
    for i,l in enumerate(langs):
        y=218+28*i;a=vals[l];col=palette[l]
        text(L,y+3,l,10,'B',col)
        line(X(min(a)),y,X(max(a)),y,col,1)
        line(X(q25(a)),y,X(q75(a)),y,col,7)
        dot(X(med(a)),y,4.4,col);dot(X(med(a)),y,2.25,white)
        text(R,y+3,f'{med(a):.2f}',9.9,'B',col,'r')
    small(388,'Figure 5. The thin line spans the lowest to highest workload median. The thick segment covers the middle half. The white dot and right column give the median of the 31 program medians. The horizontal axis doubles at each tick.',lim=441)
    rows=[]
    for l in langs:
        biggest=max(mainkeys,key=lambda n:reading(n,l,'rss'))
        rows.append([l,ids[biggest],num(reading(biggest,l,'rss')),num(mid('cput',l)),f"{mid('cpu',l):.1f}",f"{mid('cpu',l,within['Threads']):.1f}",f"{mid('faults',l):,.0f}"])
    table(461,['Language','Peak ID','Max MiB','CPU ms','CPU %','Threads %','Minor faults'],rows,[79,57,71,70,65,81,87],23,9.65,emph=0)
    small(633,'Table 5. Max MiB is the largest program median. CPU ms, CPU % and minor faults summarize all 31 medians. Threads % uses only W17 to W19. A minor fault requires no disk read. Worker and runtime threads all contribute to CPU time.',lim=690)
    n='transpose'
    note(706,76,'A memory-intensive case',f"W02 allocates two 1,024 × 1,024 arrays. The numeric payload alone is 16 MiB in contiguous double storage. Median RSS was {num(reading(n,'Blood','rss'))} MiB for Blood and {num(reading(n,'Python','rss'))} MiB for Python, whose lists hold references to objects.")
def development():
    page('12    /    development','What development time means here','One AI-assisted process wrote a shared specification, then generated six source files for each workload. The experiment did not recruit or time human programmers.')
    sec(171,'Source generation to first successful output')
    rows=[]
    for l in langs:
        rows.append([l,num(mid('gen',l)),num(mid('build',l)),num(mid('cycle',l)),str(mid('sloc',l)),f'{mid("src",l):,.0f}',f'{mid("size",l):,.1f}'])
    table(188,['Language','Gen ms','Build¹ ms','Cycle ms','Lines','Source B','File KiB'],rows,[83,66,76,80,54,71,78],23.5,9.6,emph=0)
    small(363,'Table 6. Medians over 31 programs. Each observation was timed once. ¹Python ran py_compile and Node ran --check. File size counts the unstripped compiler output or the script, excluding shared libraries and interpreters. Lines count nonblank lines in the main source.',lim=422)
    side(448,'Shared drafting',f"The 31 intervals between recorded draft markers total {sum(writing[n] for n in mainkeys):.1f} seconds on the workspace clock. They include authoring a common task, tool latency and occasional checking or harness work. Serial controls reuse their paired draft. Marker gaps are not isolated coding times.",522)
    side(545,'Automated cycle','The timer spans generator execution, source writes, the build or check, and one seed 7 run through parsed output. Cross-language agreement was checked separately. Earlier prototypes, debugging, generator design and installation are excluded. Compiler and OS caches could be warm.',617)
    side(639,'Repairs','A helper type in the serial control generator incorrectly specified an integer result. Blood and Rust rejected the generated code. The generator was fixed and all controls were rebuilt. The times reflect successful cycles after repairs.',706)
    note(713,71,'Implication for development teams',f"The median Blood cycle was {mid('cycle')/1000:.2f} s in this workflow. A human productivity comparison would need independent developers, balanced task order and time logs extending through debugging and review.")
def diagnostic():
    page('13    /    sensitivity','First calls and repeated work','An extra process per program ran five successive inputs before the 11 measured blocks. This diagnostic asks how much one-shot timing can differ from repeated execution.')
    rows=[]
    for l in langs:
        a=[pilot[n,l]['kernel'][0]/pilot[n,l]['kernel'][-1] for n in mainkeys]
        b=[(m[n,l]['w3']-m[n,l]['w1'])/m[n,l]['wall'] for n in mainkeys]
        rows.append([l,mult(gm(a)),str(sum(v>1 for v in a))+' / 31',f'{100*med(b):.1f}%',str(sum(v>.50 for v in b))+' / 31',mult(g(l,'body')),mult(g(l))])
    table(167,['Language','1st / 5th','5th faster','IQR / wall','Over 50%','Body / C','Wall / C'],rows,[85,74,70,72,68,69,68],24,9.5,emph=0)
    small(345,'Table 7. The first ratio is the geometric mean of 31 first-to-fifth body ratios within the same process. The next count identifies shorter fifth calls. IQR / wall is the median relative interquartile range over programs. The following count flags relative IQR above 50%. The final columns use the main experiment.',lim=409)
    sec(438,'Which conclusions depend on task selection?')
    rows=[]
    for f,ns in within.items():
        others=[n for n in mainkeys if n not in ns]
        rows.append([f,str(len(ns)),mult(g('Blood','wall','C',ns)),mult(g('Blood','body','C',ns)),mult(g('Blood','wall','C',others))])
    table(453,['Family','Cases','Wall / C','Body / C','Wall / C if omitted'],rows,[137,62,88,88,140],20,9.45)
    small(684,'Table 8. Each row gives Blood-to-C ratios for one family and recomputes the overall wall ratio with that family omitted. The algorithms family has four tasks, all others have three.',lim=723)
    small(734,'The repeated-call diagnostic changes both invocation order and seed. It cannot isolate warmup or estimate steady-state throughput. The main results preserve all timing outliers.',lim=786)
def cover():
    page('Benchmark study    /    28 December 2026','Blood 0.0.25 in practice',section='RESEARCH MANUSCRIPT     /     2026')
    text(L,128,'A six-language study of performance, resource use and build time',13.2,'M',muted,mw=S)
    line(L,144,R,144)
    t=f'Across 31 matched tasks, Blood used {times("Blood")} the elapsed time of C for fresh processes and {times("Blood","C","body")} the time inside the workload. Its median peak resident memory across tasks was {mid("rss"):.2f} MiB. The median cycle from generated source to a successful result took {mid("cycle")/1000:.2f} s. These estimates describe one Linux virtual machine. Blood’s wall time was close to Rust’s, with a 95% ratio interval of 0.93 to 1.10. The scalar design excludes optimized libraries. Rendering, physics and training results therefore apply to these implementations.'
    cap(166,'Abstract')
    para(L,177,S,t,10.85,15.7,'A',ink,294)
    cap(310,'Figure  A    /    Relative time across 31 workloads')
    text(L,333,'C is the reference. Lower ratios indicate shorter elapsed time.',10.45,'M',muted)
    x0=L+78;x1=R-123
    def X(v):return x0+(math.log2(v)+1)/8*(x1-x0)
    for k in range(-1,8):
        x=X(2**k)
        text(x,358,f'{2**k:g}×',8.2,'M',muted,'m')
        line(x,365,x,536,rule if k else muted,1.15 if not k else .45)
    for j,t in enumerate(['Wall','Body']):text(R-62+60*j,358,t,8.8,'B',ink,'r')
    for i,l in enumerate(langs):
        y=381+i*28
        text(L,y+3,l,10.7,'B',accent if not i else ink)
        for j,k in enumerate(['wall','body']):
            v=g(l,k);lo,hi=cv(l,k)
            yp=y-4.5+j*9
            col=accent if not j else teal
            line(X(lo),yp,X(hi),yp,col,1.65)
            for a in (lo,hi):line(X(a),yp-2.5,X(a),yp+2.5,col,1)
            dot(X(v),yp,3.0,col)
            text(R-62+60*j,y+3,mult(v),9.6,'B',col,'r')
    small(546,'Dots are geometric means of workload time ratios on a log scale. Bars show 95% block bootstrap intervals. The red series measures the full process. The teal series measures the workload body. Body times include any first-use compilation inside the workload.',lim=601)
    line(L,615,R,615)
    cap(637,'Scope and evidence')
    para(L,649,S,'The study covers <b>204 programs</b> across ten workload families and three serial controls. It reports 2,244 fresh-process measurements, plus 204 five-input verification runs. Development measures describe an automated workflow. No human productivity data were collected.',10.25,14.5,lim=719)
    text(L,742,'Methods   2-5      Results   6-15      Interpretation   16      Reproduction   17      Program tables   18-34',9.35,'B',teal,mw=S)
    small(759,'Automated study by OpenAI Codex. Manuscript for author review. Source code, raw observations and analysis scripts are attached to this PDF.',lim=794)
def pairings():
    page('14    /    direct comparisons','How consistent are the gaps?','Each row uses the peer named on the left as the reference. Values below 1 indicate shorter times for Blood. The intervals cover variation across blocks on this one machine.')
    rows=[]
    for l in langs[1:]:
        wins=sum(ratio(n,'Blood',l)<1 for n in mainkeys)
        count=sum(a<b for n in mainkeys for a,b in zip(raw[n,'Blood']['wall'],raw[n,l]['wall']))
        rows.append([l,mult(g('Blood','wall',l)),spread('Blood','wall',l),mult(g('Blood','body',l)),spread('Blood','body',l),str(wins)+' / 31',str(count)+' / 341'])
    table(160,['Peer','Wall','95% interval','Body','95% interval','Tasks','Pairs'],rows,[65,61,100,61,100,60,68],24,9.4)
    small(314,'Table 9. The Tasks column counts workloads with a lower Blood wall median. The Pairs column counts lower Blood wall times within the same block and workload, across 31 × 11 comparisons. The count is descriptive. Pairs from a common block can share environmental effects.',lim=370)
    sec(389,'Two cases behind the aggregate')
    for i,n in enumerate(['gravity','spheres']):
        y=423+104*i
        cap(y,label(n))
        nb=sum(a<b for a,b in zip(raw[n,'Blood']['body'],raw[n,'C']['body']))
        para(L,y+10,S,f'Blood spent {num(reading(n,"Blood","body"))} ms inside the workload, compared with {num(reading(n,"C","body"))} ms for C. In {nb} of 11 paired blocks Blood recorded a shorter body interval. The median wall times were {num(reading(n))} ms and {num(reading(n,"C"))} ms, respectively.',10.35,15,lim=y+87)
    sec(642,'Why a local result can look different')
    para(L,657,S,'Both programs compute square roots, but they expose different work to the compiler. The gravity solver accumulates pair forces at every step. The ray caster branches on intersections and shades only the nearest hit. The data identify a workload-specific difference. Attributing it to vectorization, bounds checks or instruction selection would require additional compiler or hardware evidence.',lim=749)
    small(756,'Intervals have no multiplicity adjustment. A range that includes 1 leaves the ordering unresolved under this resampling procedure. It does not establish equivalence.',lim=795)
def discussion():
    page('15    /    interpretation','What the measurements support','Blood’s relative performance varies by task and by the interval being measured. In particular, the Blood-to-C ratio in rendering changes from 1.20 for the process to 0.91 for the body.')
    by=sorted(mainkeys,key=lambda n:ratio(n,'Blood'))
    fast,slow=by[0],by[-1]
    a,b=cv('Blood');c,d=cv('Blood','body')
    sec(168,'How close was Blood to C?')
    para(L,179,S,f'The overall wall ratio was <b>{times("Blood")}</b> with a 95% interval of {rat(a)} to {rat(b)}. The body ratio was <b>{times("Blood","C","body")}</b> ({rat(c)} to {rat(d)}). Blood recorded a shorter wall median on {sum(ratio(n,"Blood")<1 for n in mainkeys)} of 31 tasks. Its smallest ratio was {mult(ratio(fast,"Blood"))} for {name(fast).lower()} and its largest was {mult(ratio(slow,"Blood"))} for {name(slow).lower()}. These extremes are descriptive and sensitive to timing noise.',lim=269)
    sec(286,'Which alternatives matter for a decision?')
    para(L,299,S,f'Blood took {times("Blood","C++")} the wall time of C++ and {times("Blood","Rust")} that of Rust. The interval against Rust includes parity. CPython and Node took {times("Python","Blood")} and {times("JS","Blood")} the Blood wall time, respectively. Optimized numerical libraries can replace Python loops, and persistent JavaScript processes can amortize startup. The results do not predict either scenario.',lim=392)
    sec(408,'Threats to validity')
    side(440,'Host variation',f'Across the 204 programs, {sum((v["w3"]-v["w1"])>.5*v["wall"] for v in m.values())} had a wall-time IQR greater than half their median. Short intervals are sensitive to scheduling and clock effects. The machine was virtualized. Frequency, physical placement and competing host load were uncontrolled.',508)
    side(529,'Semantics','Release Blood retains checked integer math [2]. C and C++ do not impose matching checks. Rust used ordinary optimized defaults. JavaScript uses binary64 numbers here and Python uses arbitrary-precision integers. Matched answers do not imply matched safety properties.',598)
    side(618,'External validity','One code generator encourages common loop shapes. It also limits idiomatic tuning. The test omits large datasets, user-facing application studies, package maintenance and production deployments. The review is specific to version 0.0.25.',689)
    note(708,76,'Practical conclusion','Use the closest workload and its absolute time to decide whether to prototype in Blood. Before deployment, rerun real inputs on dedicated hardware, profile the bottleneck and review the pre-alpha toolchain’s safety limitations.')
def references():
    page('16    /    reproducibility','Sources and replication','This PDF contains one embedded archive, blood-study.zip. It includes the generated source, generator, launcher, raw JSON Lines records, summary tables, image checks and report code.')
    sec(163,'Repeat the experiment')
    para(L,174,S,'Extract the archive from the PDF attachments pane or with the first command below. Use a fresh directory and the Linux dependencies listed in README.md. The run script keeps the supplied data separate from a new run. It does not install system packages.',lim=235)
    rect(L,239,S,54,light)
    text(L+10,260,'pdfdetach -saveall Blood-0.0.25-benchmark.pdf',9.85,'K')
    text(L+10,278,'unzip blood-study.zip && cd blood-study && sh reproduce.sh',9.85,'K')
    small(303,'The archive omits installed compilers and executables. The release archive was checked against the upstream SHA-256 digest. Exact version strings, flags and the host inventory are included. The PDF is sufficient for reading all program medians without extracting data.',lim=355)
    sec(379,'References')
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
    y=392
    for a,b,c in refs:
        y=para(L,y,S,a,9.35,12.5,lim=774)
        link(L+20,y+10,b,c);y+=20
    print('references end',y)
def run():
    start(tmp/'pages.pdf')
    for f in (cover,context,map_page,methods,validation,heat,body_page,thread_page,render_page,interface_page,learning,resources,development,diagnostic,pairings,discussion,references,reportcards):f()
    end()
    print('pages',draw.number)
if __name__=='__main__':run()
