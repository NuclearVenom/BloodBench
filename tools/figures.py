"""Render the three README figures from archived measurements. No new trials."""
import csv
import math
import statistics
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import to_rgb

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / 'study'
OUTPUT = ROOT / 'docs' / 'figures'
HOSTS = ('linux', 'win')
BLUE, RED = '#175D91', '#A51F43'
INK, GRAY, GRID = '#132D3F', '#455E70', '#D9E3E9'
GREEN, PEACH = '#00695E', '#AC3B1A'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': INK,
                     'axes.edgecolor': 'none', 'font.size': 11,
                     'figure.facecolor': 'white', 'axes.facecolor': 'white'})


def read(path):
    with (STUDY / path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def save(fig, name):
    OUTPUT.mkdir(exist_ok=True, parents=True)
    fig.savefig(OUTPUT / f'{name}.png', dpi=180, metadata={'Software': 'BloodBench'})
    plt.close(fig)


def title(fig, heading, byline):
    fig.text(.04, 1-.42/fig.get_figheight(), heading, fontsize=19, weight='bold')
    fig.text(.04, 1-.71/fig.get_figheight(), byline, fontsize=11.4, color=GRAY)


def ratios(summary):
    data = {}
    for host in HOSTS:
        for row in read(f'{host}/data/ratios.csv'):
            lang, ref = row['comparison'].split('/')
            if ref != 'C':
                continue
            clock = row['field']
            key = host, lang, clock
            data[key] = [float(row[k]) for k in ('geometric_ratio', 'low', 'high')]
            # Check that a ratio uses the 31 primary tasks only.
            ids = [f'W{i:02d}' for i in range(1,32)]
            raw = [summary[host, i, lang, clock] / summary[host, i, ref, clock] for i in ids]
            assert math.isclose(statistics.geometric_mean(raw), data[key][0], rel_tol=1e-10)
    fig = plt.figure(figsize=(12,5.2))
    title(fig, 'Native programs relative to C', 'Geometric mean of 31 task ratios with 95% bootstrap intervals. Shorter times are to the left.')
    for j,(clock,heading) in enumerate([('body','Workload only'), ('wall','Whole command')]):
        ax = fig.add_axes([.108+.481*j, .185, .365, .55])
        ax.text(0, 1.095, heading, transform=ax.transAxes, fontsize=13, weight='bold')
        ax.set_xlim(.79,1.41)
        ax.set_ylim(-.5,3.5)
        ax.set_yticks([3,2,1,0],['Blood','C','C++','Rust'], fontsize=12)
        ax.get_yticklabels()[0].set_weight('bold')
        ax.tick_params(axis='both', length=0, colors=INK, pad=7)
        ticks=[.8,.9,1.,1.1,1.2,1.3,1.4]
        ax.set_xticks(ticks, [f'{t:.1f}×' for t in ticks],fontsize=10)
        ax.axhspan(2.52,3.48,color='#F1F6FA', zorder=0)
        for t in ticks:
            ax.axvline(t, color=GRAY if t==1 else GRID, lw=1.3 if t==1 else .75,zorder=1)
        for i,lang in enumerate(['Blood','C','C++','Rust']):
            for h,host in enumerate(HOSTS):
                x,low,high=data[host,lang,clock]
                ax.errorbar(x,3-i+.16-.32*h,xerr=[[x-low],[high-x]],
                            capsize=4, lw=1.6, markersize=7, marker=['o','s'][h],
                            color=[BLUE,RED][h], zorder=3, label=['Linux VM','Windows laptop'][h] if i==0 else None)
    fig.legend(*ax.get_legend_handles_labels(), ncol=2, loc='lower center',
               frameon=False, bbox_to_anchor=(.5,.001), fontsize=11)
    save(fig,'native-ratios')


def workloads(summary):
    cases = [r for r in read('linux/data/workloads.csv') if r['id'].startswith('W')]
    assert len(cases)==31
    fig = plt.figure(figsize=(11.9,14.3))
    title(fig,'Blood time divided by C time', 'Each cell compares medians on one host. The colors use a log scale and saturate at 0.5× and 2×.')
    ax=fig.add_axes([.03,.047,.94,.855])
    ax.set_xlim(0,11.2)
    ax.set_ylim(31,-1)
    ax.axis('off')
    for x,txt in [(0.1,'ID'),(.82,'Family'),(2.45,'Workload')]:
        ax.text(x,-.48,txt,weight='bold',va='center')
    cols = [(h,c) for h in HOSTS for c in ['body','wall']]
    step=1.5
    for j,(host,clock) in enumerate(cols):
        x=5.18+j*step
        if clock=='body':
            ax.text(x+step,-1.27,'Linux VM' if host=='linux' else 'Windows laptop',
                    color=BLUE if host=='linux' else RED, weight='bold', ha='center',fontsize=12.6)
        ax.text(x+.75,-.48,'Workload' if clock=='body' else 'Command',
                ha='center',va='center',weight='bold')
    last=None
    for i,r in enumerate(cases):
        case,group=r['id'],r['family']
        if last!=group:
            ax.plot([0,11.2],[i,i],lw=.9,color='#AFC2CD')
            ax.text(.82,i+.5,group,va='center',fontsize=10.5,weight='bold')
        last=group
        ax.text(.1,i+.5,case,va='center',color=GRAY,fontsize=10.4)
        ax.text(2.45,i+.5,r['name'],va='center',fontsize=11)
        for j,(host,clock) in enumerate(cols):
            x=5.18+j*step
            q=summary[host,case,'Blood',clock]/summary[host,case,'C',clock]
            shade=min(abs(math.log2(q)),1)*.57+.055
            color=to_rgb(GREEN if q<1 else PEACH)
            ax.add_patch(Rectangle((x+.014,i+.04),1.472,.92,
                                   facecolor=tuple(1-shade*(1-c) for c in color)))
            ax.text(x+.75,i+.5,f'{q:.3f}×',ha='center',va='center',fontsize=10.9,
                    weight='bold' if q<=.90 or q>=1.10 else 'normal')
    fig.text(.04,.021,'Below 1×   Blood finished sooner',color=GREEN,weight='bold')
    fig.text(.38,.021,'1×   Equal time',color=GRAY,weight='bold')
    fig.text(.605,.021,'Above 1×   C finished sooner',color=PEACH,weight='bold')
    save(fig,'workload-ratios')


def speedups(summary):
    fig=plt.figure(figsize=(12,4.75))
    title(fig,'How much did four workers save in Blood?', 'Matched serial time divided by parallel time. Values above 1× favor parallel execution.')
    for j,(host,label) in enumerate(zip(HOSTS, ('Linux VM','Windows laptop'))):
        ax=fig.add_axes([.16+.48*j,.20,.30,.5])
        ax.text(0,1.11,label,weight='bold',fontsize=13,transform=ax.transAxes)
        ax.set_xlim(0,3.25)
        ax.set_ylim(-.5,2.5)
        ax.set_yticks([2,1,0],['Mandelbrot','Random walks','Trial division'])
        ax.set_xticks([0,1,2,3],['0','1×','2×','3×'])
        ax.tick_params(axis='both',length=0, labelsize=10.7,colors=INK,pad=8)
        for t in (0,1,2,3):
            ax.axvline(t, color=GRAY if t==1 else GRID, lw=1.25 if t==1 else .8, zorder=0)
        for i in range(3):
            for k,(clock,name,color) in enumerate([('body','Workload only',GREEN),('wall','Whole command',BLUE)]):
                v = summary[host,f'S0{i+1}','Blood',clock] / summary[host,f'W{i+17}','Blood',clock]
                y=2-i+.173-.346*k
                ax.barh(y,v,height=.275,color=color,label=name if i==0 else None)
                ax.text(v+.045,y,f'{v:.2f}×',va='center',fontsize=10.8,color=color,weight='bold')
    fig.legend(*ax.get_legend_handles_labels(),ncol=2,loc='lower center',frameon=False,bbox_to_anchor=(.5,.00))
    save(fig,'parallel-speedup')


if __name__=='__main__':
    times={(host,r['id'],r['language'],clock):float(r[clock+'_ms'])
           for host in HOSTS for r in read(f'{host}/data/summary.csv') for clock in ['body','wall']}
    assert len(times)==816
    ratios(times)
    workloads(times)
    speedups(times)
