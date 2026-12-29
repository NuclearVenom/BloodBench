tasks={}
def add(key,group,title,detail,body):
    tasks[key]=(group,title,detail,body)
add('gemm','Matrix','Dense product','128 x 128, i-k-j order, two patterned operands and a weighted sum.',"""
def kernel(seed):
    n=I(128)
    a=D(n*n)
    b=D(n*n)
    c=D(n*n)
    for i in range(n*n):
        a[i]=float((i*7+seed)%53-26)/32.0
        b[i]=float((i*11+seed)%37-18)/32.0
    for i in range(n):
        for k in range(n):
            v=F(a[i*n+k])
            for j in range(n):
                c[i*n+j]=c[i*n+j]+v*b[k*n+j]
    total=F(0.0)
    for i in range(n*n):
        total=total+c[i]*float(1+i%17)
    return total
""")
add('transpose','Matrix','Blocked transpose','1024 x 1024, 32 x 32 tiles, out of place with full weighted readback.',"""
def kernel(seed):
    n=I(1024)
    a=D(n*n)
    b=D(n*n)
    for i in range(n*n):
        a[i]=float((i*seed+3)%257)
    for tr in range(32):
        for tc in range(32):
            for i in range(tr*32,tr*32+32):
                for j in range(tc*32,tc*32+32):
                    b[j*n+i]=a[i*n+j]
    total=F(0.0)
    for i in range(n*n):
        total=total+b[i]*float(i%29+1)
    return total
""")
add('lu','Matrix','LU factorization','192 x 192 diagonally dominant system, no pivoting, triangular solve.',"""
def kernel(seed):
    n=I(192)
    a=D(n*n)
    b=D(n)
    for i in range(n):
        b[i]=float(i+seed)
        for j in range(n):
            a[i*n+j]=float((i*37+j*23+seed)%29-14)/32.0
        a[i*n+i]=a[i*n+i]+120.0
    for k in range(n):
        for i in range(k+1,n):
            q=F(a[i*n+k]/a[k*n+k])
            a[i*n+k]=q
            b[i]=b[i]-q*b[k]
            for j in range(k+1,n):
                a[i*n+j]=a[i*n+j]-q*a[k*n+j]
    s=F(0.0)
    for t in range(n):
        i=I(n-t-1)
        for j in range(i+1,n):
            b[i]=b[i]-a[i*n+j]*b[j]
        b[i]=b[i]/a[i*n+i]
        s=s+b[i]*float(i+1)
    return s
""")
add('lcg','Control','Modular recurrence','2 million dependent steps, Park-Miller multiplier 48271, sum low residues.',"""
def kernel(seed):
    x=I(seed)
    total=I(0)
    for i in range(2000000):
        x=(48271*x)%2147483647
        total=total+x%101
    return float(total)
""")
add('fib','Control','Recursive Fibonacci','Naive binary recursion at n = 29 or 30 according to seed parity.',"""
def fib(n):
    if n<2:
        return n
    return fib(n-1)+fib(n-2)
def kernel(seed):
    return float(fib(29+seed%2))
""")
add('queens','Control','Queens search','11-queen backtracking with column and diagonal masks, one first column excluded.',"""
def search(cols,left,right,allow):
    if cols==2047:
        return 1
    slots=I((2047^(cols|left|right))&allow)
    total=I(0)
    while slots>0:
        bit=I(slots&(-slots))
        slots=slots-bit
        total=total+search(cols|bit,((left|bit)<<1)&2047,(right|bit)>>1,2047)
    return total
def kernel(seed):
    return float(search(0,0,0,2047^(1<<(seed%11))))
""")
add('heap','Algorithms','Heap sort','45,000 pseudorandom keys, binary max heap, weighted sorted sequence.',"""
def kernel(seed):
    n=I(45000)
    a=Z(n)
    x=I(seed)
    for i in range(n):
        x=(48271*x)%2147483647
        a[i]=x%1000003
    for t in range(n//2+n-1):
        top=I(n//2-1-t)
        size=I(n)
        if top<0:
            size=n+top
            top=0
            tmp=I(a[0])
            a[0]=a[size]
            a[size]=tmp
        while top*2+1<size:
            c=I(top*2+1)
            if c+1<size and a[c+1]>a[c]:
                c=c+1
            if a[top]>=a[c]:
                break
            v=I(a[top])
            a[top]=a[c]
            a[c]=v
            top=c
    s=I(0)
    for j in range(n):
        s=s+a[j]*(1+j%31)
    return float(s)
""")
add('bfs','Algorithms','Graph traversal','Breadth-first search on 150,000 vertices with five implicit directed edges per vertex.',"""
def kernel(seed):
    n=I(150000)
    dist=Z(n)
    q=Z(n)
    q[0]=seed
    dist[seed]=1
    head=I(0)
    count=I(1)
    total=I(0)
    while head<count:
        u=I(q[head])
        head=head+1
        total=total+dist[u]*(u+1)
        for k in range(5):
            v=I((u*(1+k*12)+1+k*7919)%n)
            if dist[v]==0:
                dist[v]=dist[u]+1
                q[count]=v
                count=count+1
    return float(total)
""")
add('edit','Algorithms','Edit distance','Levenshtein dynamic program on two generated 960-symbol strings, one row.',"""
def kernel(seed):
    n=I(960)
    row=Z(n+1)
    for k in range(n+1):
        row[k]=k
    for i in range(1,n+1):
        last=I(i-1)
        row[0]=i
        x=I((i*i+seed*i)%23)
        for j in range(1,n+1):
            old=I(row[j])
            cost=I(last)
            if x!=(j*73+j*j)%23:
                cost=cost+1
            if row[j-1]+1<cost:
                cost=row[j-1]+1
            if old+1<cost:
                cost=old+1
            row[j]=cost
            last=old
    return float(row[n])
""")
add('union','Algorithms','Disjoint sets','200,000 deterministic edge insertions on 60,000 nodes, path halving and union by size.',"""
def kernel(seed):
    n=I(60000)
    parent=Z(n)
    size=Z(n)
    for i in range(n):
        parent[i]=i
        size[i]=1
    x=I(seed)
    s=I(0)
    for t in range(200000):
        x=x*48271%2147483647
        u=I(x%n)
        x=x*48271%2147483647
        v=I(x%n)
        while u!=parent[u]:
            parent[u]=parent[parent[u]]
            u=parent[u]
        while v!=parent[v]:
            parent[v]=parent[parent[v]]
            v=parent[v]
        if u!=v:
            if size[u]<size[v]:
                tmp=I(u)
                u=v
                v=tmp
            parent[v]=u
            size[u]=size[u]+size[v]
        s=s+size[u]
    return float(s)
""")
add('ledger','Objects','Account transfers','Two stateful accounts settle 450,000 debit, credit and fee cycles with rejection counts.',"""
def step(self,amount):
    if self.x+amount>=0:
        self.x=self.x+amount
        self.y=self.y+1
        return amount
    self.z=self.z+1
    return 0
def kernel(seed):
    a=State(1000,0,0)
    b=State(1000,0,0)
    s=I(0)
    for i in range(450000):
        paid=I(a.step(-((i*seed)%97)))
        b.step(-paid)
        back=I(b.step(-((i+seed)%89)))
        a.step(-back)
        s=s+a.x+3*b.x
    return float(s+a.z*7+b.z+a.y+b.y)
""")
add('lift','Objects','Elevator controller','Two finite-state machines handle 700,000 floor requests and door dwell timers.',"""
def step(self,request):
    if self.z>0:
        self.z=self.z-1
    else:
        if self.x==self.y:
            self.y=request
            self.z=3
        else:
            if self.x<self.y:
                self.x=self.x+1
            else:
                self.x=self.x-1
    return self.x*7+self.z
def kernel(seed):
    a=State(0,0,0)
    b=State(32,32,0)
    s=I(0)
    for i in range(700000):
        s=s+a.step((i*seed)%37)+b.step((i+seed)%37)
    return float(s)
""")
add('bucket','Objects','Rate limiting','Two token buckets in series, 800,000 requests with replenishment and saturation.',"""
def step(self,qty):
    self.x=self.x+self.y
    if self.x>self.z:
        self.x=self.z
    if qty>self.x:
        return 0
    self.x=self.x-qty
    return qty
def kernel(seed):
    first=State(0,13,120)
    second=State(0,11,79)
    s=I(0)
    for i in range(800000):
        v=I(first.step((i*seed)%41))
        s=s+second.step(v)+second.x
    return float(s)
""")
add('spheres','Rendering','Ray casting','256 x 168 perspective image. Intersect six spheres and shade the nearest surface.',"""
def kernel(seed):
    pixels=Z(256*168)
    for j in range(168):
        for i in range(256):
            x=F(float(i-128)/165.0)
            y=F(float(j-84)/165.0)
            mag=F(x*x+y*y+1.0)
            best=F(1000.0)
            color=I(25+j//4)
            for k in range(6):
                a=F(float(k%3-1)*1.45+float(seed%7)*0.018)
                b=F(float(2*(k//3)-1)*0.67)
                c=F(3.9+0.13*float(k))
                dot=F(a*x+b*y+c)
                disc=F(dot*dot-mag*(a*a+b*b+c*c-0.41))
                if disc>0.0:
                    t=F((dot-sqrt(disc))/mag)
                    if t<best:
                        best=t
                        light=F((a-t*x)*0.45+(b-t*y)*0.7+(c-t)*0.45)
                        if light<0.0:
                            light=0.0
                        color=58+int(300.0*light)
            pixels[j*256+i]=color
    s=I(0)
    for p in range(256*168):
        s=s+pixels[p]*(p%127+1)
    return float(s)
""")
add('torus','Rendering','Sphere tracing','192 x 128 signed distance image of a tilted torus, at most 36 steps per ray.',"""
def kernel(seed):
    pixels=Z(192*128)
    for j in range(128):
        for i in range(192):
            dx=F(float(i-96)/128.0)
            dy=F(float(j-64)/128.0)
            depth=F(1.0)
            color=I(15+j//6)
            for k in range(36):
                a=F(depth*dx-float(seed-9)*0.012)
                b=F(depth*dy*0.8+(depth-3.0)*0.6)
                c=F(depth*dy*0.6-(depth-3.0)*0.8)
                q=F(sqrt(a*a+b*b)-0.86)
                dist=F(sqrt(q*q+c*c)-0.27)
                if dist<0.001:
                    color=245-5*k
                    break
                depth=depth+dist*0.75
                if depth>5.0:
                    break
            pixels[j*192+i]=color
    s=I(0)
    for p in range(192*128):
        s=s+pixels[p]*(p%127+1)
    return float(s)
""")
add('terrain','Rendering','Terrain projection','Project 640 x 480 height samples into a 256 x 168 depth buffer with fog.',"""
def kernel(seed):
    pixels=Z(256*168)
    zbuf=D(256*168)
    for j in range(480):
        for i in range(640):
            x=F(float(i-320)*0.014)
            z=F(2.0+float(j)*0.012)
            u=F(x+1.1+float(seed%5)*0.1)
            v=F(x-1.3)
            h=F(1.9/(1.0+u*u+(z-5.5)*(z-5.5))+1.4/(1.0+v*v+(z-4.2)*(z-4.2)))
            xx=I(128+int(160.0*x/z))
            yy=I(62+int(160.0*(1.3-h)/z))
            if xx>=0 and xx<256 and yy>=0 and yy<168:
                off=I(yy*256+xx)
                if zbuf[off]==0.0 or z<zbuf[off]:
                    zbuf[off]=z
                    pixels[off]=int(100.0+78.0*h-9.0*z)
    s=I(0)
    for p in range(256*168):
        s=s+pixels[p]*(p%127+1)
    return float(s)
""")
def pair(key,title,detail,body):
    add('p_'+key,'Threads',title,detail,body)
    add('s_'+key,'Serial',title,detail,body.replace('def kernel','def part')+"""
def kernel(seed):
    return part(seed,0)+part(seed,1)+part(seed,2)+part(seed,3)
""")
pair('escape','Escape times','Four horizontal strips of a 320 x 200 Mandelbrot grid, up to 80 iterations.',"""
def kernel(seed,shard):
    s=I(0)
    for j in range(shard*50,shard*50+50):
        for i in range(320):
            a=F(float(i-208)/102.0+float(seed)*0.0001)
            b=F(float(j-100)/102.0)
            x=F(0.0)
            y=F(0.0)
            k=I(0)
            while k<80 and x*x+y*y<4.0:
                u=F(x*x-y*y+a)
                y=2.0*x*y+b
                x=u
                k=k+1
            s=s+k
    return float(s)
""")
pair('paths','Random walks','Four streams, each simulating 5,000 independent paths of length 120 via a running generator.',"""
def kernel(seed,shard):
    state=I(seed+shard*1009)
    total=I(0)
    for i in range(5000):
        pos=I(0)
        for j in range(120):
            state=(state*48271)%2147483647
            if state%2==1:
                pos=pos+1
            else:
                pos=pos-1
        total=total+pos*pos
    return float(total)
""")
pair('primes','Trial division','Test 32,000 consecutive candidates near 9 million, odd divisors up to the square root.',"""
def kernel(seed,shard):
    lo=I(9000000+shard*8000+seed*997)
    s=I(0)
    for i in range(lo,lo+8000):
        if i%2==1:
            d=I(3)
            while d*d<=i and i%d!=0:
                d=d+2
            if d*d>i:
                s=s+i
    return float(s)
""")
add('panel','GUI','Dashboard','120 event-driven frames. A moving selection changes the heights and colors of 48 bars.',"""
def kernel(seed):
    ui(0,0,0,0,0,0)
    sel=I(0)
    for frame in range(120):
        ev=I(ui(3,(frame*seed)%48,0,0,0,0))
        sel=(sel+ev+1)%48
        ui(1,0,0,480,320,1186348)
        ui(1,22,18,132,12,14081776)
        ui(1,22,42,423,2,3753315)
        for i in range(48):
            h=I(24+((i*17+frame+seed)%37)*5)
            color=I(3771057)
            if i==sel:
                color=16343893
            ui(1,24+i*9,274-h,7,h,color)
        if frame+1<120:
            ui(2,0,0,0,0,0)
    return float(ui(4,0,0,0,0,0))
""")
add('grid','GUI','Toggle grid','100 click events with hit testing, toggle state and full redraw of 240 cells per frame.',"""
def kernel(seed):
    ui(0,0,0,0,0,0)
    a=Z(240)
    for frame in range(100):
        pos=I(ui(3,(frame*37+seed*7)%240,0,0,0,0))
        px=I(28+22*(pos%20))
        py=I(36+22*(pos//20))
        ui(1,0,0,480,320,1186348)
        for i in range(240):
            x=I(20+22*(i%20))
            y=I(28+22*(i//20))
            if x<=px and px<x+19 and y<=py and py<y+19:
                a[i]=1-a[i]
            c=I(2376531)
            if a[i]==1:
                c=5684154
            ui(1,x,y,19,19,c)
        if frame+1<100:
            ui(2,0,0,0,0,0)
    return float(ui(4,0,0,0,0,0))
""")
add('scroll','GUI','Virtual list','150 scroll events over 10,000 rows, viewport culling, selection and progress indicators.',"""
def kernel(seed):
    ui(0,0,0,0,0,0)
    top=I(0)
    for frame in range(150):
        delta=I(ui(3,(frame+seed)%19,0,0,0,0))
        top=(top+delta)%9990
        ui(1,0,0,480,320,1186348)
        for i in range(10):
            y=I(10+30*i)
            row=I(top+i)
            c=I(2376531)
            if i==frame%10:
                c=4087140
            ui(1,14,y,444,27,c)
            ui(1,25,y+8,50+row%109,10,13163243)
            ui(1,218,y+10,215,6,1186348)
            ui(1,218,y+10,(row*53)%215,6,5684154)
        ui(1,465,8+top*270//10000,5,30,16343893)
        if frame+1<150:
            ui(2,0,0,0,0,0)
    return float(ui(4,0,0,0,0,0))
""")
add('gravity','Physics','N-body gravity','96 planar masses, 72 symplectic Euler steps, softened inverse-square pair forces.',"""
def kernel(seed):
    n=I(96)
    x=D(n)
    y=D(n)
    u=D(n)
    v=D(n)
    for i in range(n):
        x[i]=float((i*173+seed)%199-99)/100.0
        y[i]=float((i*i+seed*i)%211-105)/100.0
        u[i]=0.1*y[i]
        v[i]=-0.1*x[i]
    for t in range(72):
        for i in range(n):
            ax=F(0.0)
            ay=F(0.0)
            for j in range(n):
                dx=F(x[j]-x[i])
                dy=F(y[j]-y[i])
                r=F(dx*dx+dy*dy+0.001)
                fac=F(0.00001/(r*sqrt(r)))
                ax=ax+fac*dx
                ay=ay+fac*dy
            u[i]=u[i]+ax
            v[i]=v[i]+ay
        for k in range(n):
            x[k]=x[k]+0.001*u[k]
            y[k]=y[k]+0.001*v[k]
    s=F(0.0)
    for i in range(n):
        s=s+(x[i]*x[i]+y[i]*y[i])*float(i+1)
    return s
""")
add('reaction','Physics','Reaction-diffusion','80 x 80 Gray-Scott system, 80 explicit steps, fixed outer boundary.',"""
def kernel(seed):
    n=I(80)
    u=D(n*n)
    v=D(n*n)
    a=D(n*n)
    b=D(n*n)
    for i in range(n*n):
        u[i]=1.0
        if i%n>30 and i%n<50 and i//n>30 and i//n<50:
            u[i]=0.5
            v[i]=0.23+float((i*seed)%17)*0.002
    for t in range(80):
        for y in range(1,n-1):
            for x in range(1,n-1):
                j=I(y*n+x)
                du=F(u[j-1]+u[j+1]+u[j-n]+u[j+n]-4.0*u[j])
                dv=F(v[j-1]+v[j+1]+v[j-n]+v[j+n]-4.0*v[j])
                z=F(u[j]*v[j]*v[j])
                a[j]=u[j]+0.16*du-z+0.035*(1.0-u[j])
                b[j]=v[j]+0.08*dv+z-0.097*v[j]
        for y in range(1,n-1):
            for x in range(1,n-1):
                j=I(y*n+x)
                u[j]=a[j]
                v[j]=b[j]
    s=F(0.0)
    for i in range(n*n):
        s=s+v[i]*float(1+i%43)
    return s
""")
add('wave','Physics','Damped membrane','96 x 96 wave stencil, 100 steps, fixed edges, two displaced initial sites.',"""
def kernel(seed):
    n=I(96)
    u=D(n*n)
    old=D(n*n)
    nxt=D(n*n)
    u[45*n+seed+32]=1.0
    u[52*n+52]=0.5
    for t in range(100):
        for i in range(1,n-1):
            for j in range(1,n-1):
                p=I(i*n+j)
                lap=F(u[p-1]+u[p+1]+u[p-n]+u[p+n]-4.0*u[p])
                nxt[p]=1.996*u[p]-0.996*old[p]+0.21*lap
        for k in range(n*n):
            old[k]=u[k]
            u[k]=nxt[k]
    s=F(0.0)
    for i in range(n*n):
        s=s+u[i]*u[i]*float(1+i%37)
    return s
""")
add('xorfit','Networks','Neural training','Two inputs, eight softsign hidden units, linear output. Train on XOR for 4,000 epochs by SGD.',"""
def kernel(seed):
    a=D(8)
    b=D(8)
    c=D(8)
    w=D(8)
    h=D(8)
    g=D(8)
    bias=F(0.0)
    for j in range(8):
        a[j]=float((seed+j*17)%37-18)/32.0
        b[j]=float((seed+j*13)%29-14)/32.0
        c[j]=float((seed+j*3)%17-8)/32.0
        w[j]=float((seed+j*11)%23-11)/32.0
    loss=F(0.0)
    for epoch in range(4000):
        loss=0.0
        for i in range(4):
            x=F(float(i%2))
            y=F(float(i//2))
            target=F(x+y-2.0*x*y)
            pred=F(bias)
            for j in range(8):
                z=F(a[j]*x+b[j]*y+c[j])
                mag=F(z)
                if z<0.0:
                    mag=-z
                g[j]=1.0/(1.0+mag)
                h[j]=z*g[j]
                pred=pred+w[j]*h[j]
            err=F(pred-target)
            loss=loss+err*err
            for j in range(8):
                delta=F(0.045*err*w[j]*g[j]*g[j])
                a[j]=a[j]-delta*x
                b[j]=b[j]-delta*y
                c[j]=c[j]-delta
                w[j]=w[j]-0.045*err*h[j]
            bias=bias-0.045*err
    return loss*100000.0+w[0]+a[3]
""")
add('conv','Networks','Convolution layer','128 x 128 single-channel image, eight valid 3 x 3 filters, ReLU and global sums.',"""
def kernel(seed):
    x=D(128*128)
    w=D(72)
    for i in range(128*128):
        x[i]=float((i*seed+i//127)%251)/256.0
    for k in range(72):
        w[k]=float((k*31+seed)%17-8)/16.0
    total=F(0.0)
    for c in range(8):
        channel=F(0.0)
        for i in range(126):
            for j in range(126):
                z=F(0.01)
                for u in range(3):
                    for v in range(3):
                        z=z+x[(i+u)*128+j+v]*w[c*9+u*3+v]
                if z>0.0:
                    channel=channel+z
        total=total+channel*float(c+1)
    return total
""")
add('rnn','Networks','Recurrent inference','32 hidden units and a scalar input, 1,200 sequential steps with softsign activation.',"""
def kernel(seed):
    w=D(1024)
    h=D(32)
    nxt=D(32)
    for i in range(1024):
        w[i]=float((i*13+seed)%31-15)/96.0
    total=F(0.0)
    for t in range(1200):
        x=F(float((t*seed)%79-39)/40.0)
        for i in range(32):
            z=F(x*float(i+1)*0.03125)
            for j in range(32):
                z=z+w[i*32+j]*h[j]
            mag=F(z)
            if z<0.0:
                mag=-z
            nxt[i]=z/(1.0+mag)
        for j in range(32):
            h[j]=nxt[j]
            total=total+h[j]*h[j]
    return total
""")
add('means','Learning','K-means clustering','4,096 planar samples, eight centroids, 24 Lloyd rounds, final assignment cost.',"""
def kernel(seed):
    x=D(4096)
    y=D(4096)
    a=D(8)
    b=D(8)
    u=D(8)
    v=D(8)
    count=Z(8)
    state=I(seed)
    for i in range(4096):
        state=state*48271%2147483647
        x[i]=float(state%4096)/4096.0
        state=state*48271%2147483647
        y[i]=float(state%4096)/4096.0
    for j in range(8):
        a[j]=x[j]
        b[j]=y[j]
    loss=F(0.0)
    for t in range(24):
        loss=0.0
        for j in range(8):
            u[j]=0.0
            v[j]=0.0
            count[j]=0
        for i in range(4096):
            best=F(9.0)
            which=I(0)
            for j in range(8):
                dx=F(a[j]-x[i])
                dy=F(b[j]-y[i])
                z=F(dx*dx+dy*dy)
                if z<best:
                    best=z
                    which=j
            loss=loss+best
            u[which]=u[which]+x[i]
            v[which]=v[which]+y[i]
            count[which]=count[which]+1
        for j in range(8):
            if count[j]>0:
                a[j]=u[j]/float(count[j])
                b[j]=v[j]/float(count[j])
    return loss+a[0]+b[1]
""")
add('ridge','Learning','Ridge regression','1,024 samples, 16 features, 48 full gradient steps with an L2 penalty.',"""
def kernel(seed):
    x=D(16384)
    y=D(1024)
    w=D(16)
    g=D(16)
    for i in range(1024):
        for j in range(16):
            x[i*16+j]=float((i*(17+j*seed)+j)%211-105)/128.0
        y[i]=1.3*x[i*16]-0.7*x[i*16+3]+x[i*16+7]
    loss=F(0.0)
    for t in range(48):
        loss=0.0
        for j in range(16):
            g[j]=0.0
        for i in range(1024):
            e=F(-y[i])
            for j in range(16):
                e=e+x[i*16+j]*w[j]
            loss=loss+e*e
            for j in range(16):
                g[j]=g[j]+x[i*16+j]*e
        for j in range(16):
            w[j]=w[j]-0.7*(g[j]/1024.0+0.006*w[j])
    return loss+w[3]
""")
add('svm','Learning','Linear classifier','2,048 samples, 12 features, 20 SGD epochs of hinge loss with weight decay.',"""
def kernel(seed):
    x=D(24576)
    y=D(2048)
    w=D(12)
    for i in range(2048):
        for j in range(12):
            x[i*12+j]=float((i*(j*seed+13)+j*5)%223-111)/128.0
        y[i]=1.0
        if x[i*12]+0.4*x[i*12+2]<x[i*12+3]:
            y[i]=-1.0
    loss=F(0.0)
    for epoch in range(20):
        loss=0.0
        for i in range(2048):
            dot=F(0.0)
            for j in range(12):
                dot=dot+w[j]*x[i*12+j]
            scale=F(0.0)
            if y[i]*dot<1.0:
                loss=loss+1.0-y[i]*dot
                scale=0.015*y[i]
            for j in range(12):
                w[j]=w[j]*0.99997+scale*x[i*12+j]
    return loss+w[0]
""")
