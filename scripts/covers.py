# Cover art for the home page. Writes white-on-transparent SVGs to the current folder;
# the site uses them rendered at 2x as lossless WebP in public/covers/.
import json, math, random, os
A = os.path.join(os.path.dirname(__file__), '..', 'analysis')
J = lambda p: json.load(open(f'{A}/{p}', encoding='utf-8'))
W,H = 800,600
random.seed(7)
def rect(x,y,w,h,o=1): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill-opacity="{o}"/>'
def line(x1,y1,x2,y2,w=2,o=1): return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#fff" stroke-width="{w}" stroke-opacity="{o}"/>'
def circ(x,y,r,o=1): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill-opacity="{o}"/>'
out={}
# sand on a square plate
s=[]; n,m=3,7
while len(s)<6500:
    x,y=random.random(),random.random()
    v=math.cos(n*math.pi*x)*math.cos(m*math.pi*y)-math.cos(m*math.pi*x)*math.cos(n*math.pi*y)
    if abs(v)<0.07 or random.random()<0.004: s.append(circ(130+x*540,30+y*540,1.5 if abs(v)<0.07 else 1,0.95))
out['sand']=''.join(s)
# Barnsley fern
s=[];x=y=0.0
for i in range(14000):
    r=random.random()
    if r<0.01: x,y=0,0.16*y
    elif r<0.86: x,y=0.85*x+0.04*y,-0.04*x+0.85*y+1.6
    elif r<0.93: x,y=0.2*x-0.26*y,0.23*x+0.22*y+1.6
    else: x,y=-0.15*x+0.28*y,0.26*x+0.24*y+0.44
    s.append(circ(400+x*54+(y-5)*8,585-y*55,1.05,0.9))
out['fern']=''.join(s)
yr=J('sudan-conflict/out/yearly.json'); mx=max(r['best'] for r in yr); bw=720/len(yr)
out['sudan']=''.join(rect(40+i*bw,560-500*r['best']/mx,bw*0.72,500*r['best']/mx) for i,r in enumerate(yr))
d=J('displacement/out/yearly.json'); mx=max(r['total'] for r in d); bw=720/len(d); s=[]
for i,r in enumerate(d):
    a=500*r['idps']/mx; b=500*(r['total']-r['idps'])/mx
    s.append(rect(40+i*bw,560-a,bw*.8,a)); s.append(rect(40+i*bw,560-a-b-4,bw*.8,b,.45))
out['displacement']=''.join(s)
# sanctions: one square per 40 entries, largest programmes
top=J('sanctions-list/out/programs.json')['top'][:8]; s=[]; col=0; row=0
shade=[1,.75,.55,1,.75,.55,1,.75]
for k,p in enumerate(top):
    for j in range(max(1,round(p['entries']/40))):
        s.append(rect(44+col*26,44+row*26,20,20,shade[k])); col+=1
        if col==28: col=0; row+=1
        if row==20: break
    if row==20: break
out['sanctions']=''.join(s)
fin=J('ericsson-due-diligence/out/financials.json')['rows']
v=[r['net_income']['bn'] for r in fin]; mx=max(abs(a) for a in v); bw=720/len(v)
out['ericsson']=''.join(rect(40+i*bw,300-(250*a/mx if a>0 else 0),bw*.8,abs(250*a/mx)) for i,a in enumerate(v))+rect(40,298,720,4)
ch=J('civil-liberties/out/changes.json')
out['liberties']=''.join(line(90,560-520*r['start'],710,560-520*r['end'],3 if r['class']!='unclear' else 1,.95 if r['class']!='unclear' else .22) for r in ch)
s=[]
for i in range(16):
    for j in range(11):
        cx,cy=70+i*44,60+j*48
        hole=((i-10)**2+(j-5)**2*1.3)<14
        s.append(f'<circle cx="{cx}" cy="{cy}" r="12" fill="none" stroke="#fff" stroke-width="2.5"/>' if hole else circ(cx,cy,13))
out['missing']=''.join(s)
s=[]
for k in range(9):
    r=60+k*44
    s.append(f'<path d="M{400-r},560 A{r},{r} 0 0 1 {400+r},560" fill="none" stroke="#fff" stroke-width="{22-k*2.2:.1f}"/>')
out['sun']=''.join(s)+circ(400,560,42)
out['stripes']=''.join(rect(40+i*30,300-(math.sin(i/25*math.pi)**2)*240,16,2*(math.sin(i/25*math.pi)**2)*240+4) for i in range(25))
s=[]
for k in range(34):
    a=random.random()*math.tau; r=190+random.random()*150
    x,y=400+math.cos(a)*r,300+math.sin(a)*r*.75
    s.append(line(x,y,400,300,1.4,.5)); s.append(rect(x-11,y-14,22,28,.95))
out['inbox']=''.join(s)+rect(320,236,160,128)
s=[]
for i in range(96):
    h=20+abs(math.sin(i*.31)*math.cos(i*.077))*230+random.random()*24
    s.append(rect(24+i*7.9,190-h/2,3.6,h))
    h2=h*.4
    s.append(rect(24+i*7.9,450-h2/2,6.2,h2,.6))
out['wave']=''.join(s)
t=J('ownership-screen/out/tree.json'); s=[line(400,92,400,150,3)]+[line(80,150,720,150,3)]
s.append(rect(360,40,80,52))
for i,c in enumerate(x for x in t if x['relation']!='parent'):
    cx,cy=70+(i%8)*94,190+(i//8)*76
    if c['registration']=='ISSUED': s.append(rect(cx,cy,54,42))
    else: s.append(f'<rect x="{cx+2}" y="{cy+2}" width="50" height="38" fill="none" stroke="#fff" stroke-width="4"/>')
out['tree']=''.join(s)
y=J('sudan-funding/out/years.json'); peak=max(r['required'] for r in y)
out['funding']=''.join(f'<rect x="{62+i*78}" y="{560-500*r["required"]/peak}" width="56" height="{500*r["required"]/peak}" fill="none" stroke="#fff" stroke-width="4"/>'+rect(62+i*78,560-500*r['funded']/peak,56,500*r['funded']/peak) for i,r in enumerate(y))
share=round(J('name-matching/out/summary.json')['steps'][-1]['found_percent'])
out['matching']=''.join(rect(184+(i%10)*45,56+(i//10)*49,30,30) if i<share else f'<rect x="{186+(i%10)*45}" y="{58+(i//10)*49}" width="26" height="26" fill="none" stroke="#fff" stroke-width="4"/>' for i in range(100))
# asylum: share granted protection per host country, both origins, 2025
rates=J('asylum-decisions/out/rates.json')
v=sorted((r['rate'] for c in rates.values() for r in c['2025']['countries'].values()),reverse=True)
h=520/len(v)
out['asylum']=''.join(f'<rect x="60" y="{40+i*h:.1f}" width="680" height="{h*.62:.1f}" fill-opacity=".22"/>'+rect(60,40+i*h,680*a/100,h*.62) for i,a in enumerate(v))
# lag: one dot per organisation on the US and EU lists, placed by the days between them
lag=sorted(m['days'] for m in J('sanctions-lag/out/matches.json') if m['pair']=='us_eu')
lo,hi=min(lag),max(lag); stack={}; s=[line(40+720*-lo/(hi-lo),60,40+720*-lo/(hi-lo),540,4)]
for d in lag:
    b=round((40+720*(d-lo)/(hi-lo))/16); n=stack.get(b,0); stack[b]=n+1
    s.append(circ(b*16,300+((n+1)//2*(1 if n%2 else -1))*15,6.5))
out['lag']=''.join(s)
# network: the larger groups of linked organisations on the US list, laid out by forces (no names drawn)
g=J('listing-network/out/edges.json'); adj={}
for e in g['edges']:
    adj.setdefault(e['src'],set()).add(e['dst']); adj.setdefault(e['dst'],set()).add(e['src'])
seen=set(); groups=[]
for k in sorted(adj):
    if k in seen: continue
    todo=[k]; part=[]; seen.add(k)
    while todo:
        a=todo.pop(); part.append(a)
        for b in sorted(adj[a]):
            if b not in seen: seen.add(b); todo.append(b)
    groups.append(part)
nodes=[]
for part in sorted(groups,key=len,reverse=True):
    if len(nodes)+len(part)<=420: nodes+=part
rnd=random.Random(3); pos={k:[rnd.uniform(-1,1),rnd.uniform(-1,1)] for k in nodes}; K=.09
for step in range(300):
    move={k:[-.12*pos[k][0],-.12*pos[k][1]] for k in nodes}
    for i,a in enumerate(nodes):
        for b in nodes[i+1:]:
            dx,dy=pos[a][0]-pos[b][0],pos[a][1]-pos[b][1]; q=dx*dx+dy*dy+1e-6
            if q<.25:
                f=K*K/q; move[a][0]+=dx*f; move[a][1]+=dy*f; move[b][0]-=dx*f; move[b][1]-=dy*f
    for a in nodes:
        for b in adj[a]:
            if b in pos:
                dx,dy=pos[b][0]-pos[a][0],pos[b][1]-pos[a][1]; f=math.hypot(dx,dy)/K*.5
                move[a][0]+=dx*f; move[a][1]+=dy*f
    cap=.1*(1-step/300)+.002
    for a in nodes:
        mx_,my_=move[a]; n=math.hypot(mx_,my_) or 1; t=min(n,cap)/n
        pos[a][0]+=mx_*t; pos[a][1]+=my_*t
xs=[p[0] for p in pos.values()]; ys=[p[1] for p in pos.values()]
at={k:(40+720*(p[0]-min(xs))/(max(xs)-min(xs)),40+520*(p[1]-min(ys))/(max(ys)-min(ys))) for k,p in pos.items()}
out['network']=''.join(line(*at[a],*at[b],1.8,.6) for a in nodes for b in sorted(adj[a]) if b in at and a<b)+''.join(circ(*at[k],min(3.2+len(adj[k])*.45,13)) for k in nodes)
# perhead: ranked bars of money per person in need, one per 2025 appeal
pp=[r['funded_per_need'] for r in J('appeals-per-person/out/plans.json')]
bw=720/len(pp)
out['perhead']=''.join(rect(40+i*bw,560-max(500*min(v,200)/200,6),bw*.7,max(500*min(v,200)/200,6)) for i,v in enumerate(pp))
# revisions: first and final count for the countries with the most deaths, joined by a line
cr=list(J('conflict-revisions/out/summary.json')['top'].values())[1:]
mx=max(max(r['candidate_deaths'],r['final_deaths']) for r in cr)**.5
out['revisions']=''.join(line(170,560-500*r['candidate_deaths']**.5/mx,630,560-500*r['final_deaths']**.5/mx,4)+circ(170,560-500*r['candidate_deaths']**.5/mx,9)+circ(630,560-500*r['final_deaths']**.5/mx,9) for r in cr)
# afghanistan: recorded deaths by month, 2018 to 2026
d=J('afghanistan-conflict/out/fig1.json'); v=d['best']; mx=max(v); bw=720/len(v)
out['afghan']=''.join(rect(40+i*bw,560-max(500*x/mx,2),bw*.72,max(500*x/mx,2)) for i,x in enumerate(v))
# the Afghanistan film: its provinces in outline
pr=J('afghanistan-conflict/out/outlines.json')['provinces']
pts=[q for p in pr.values() for r in p['rings'] for q in r]
x0,x1=min(q[0] for q in pts),max(q[0] for q in pts); y0,y1=min(q[1] for q in pts),max(q[1] for q in pts)
k=min(720/((x1-x0)*.83),520/(y1-y0))
def xy(q): return f'{40+(720-(x1-x0)*.83*k)/2+(q[0]-x0)*.83*k:.1f},{40+(520-(y1-y0)*k)/2+(y1-q[1])*k:.1f}'
out['filmafghan']=''.join(f'<path d="M{"L".join(map(xy,r))}Z" fill="none" stroke="#fff" stroke-width="2.5"/>' for p in pr.values() for r in p['rings'])
for k,v in out.items():
    open(f'{k}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="#fff">{v}</svg>')
print(len(out), list(out))

# wide version of the Sudan chart, for the top of its page
yr=J('sudan-conflict/out/yearly.json'); mx=max(r['best'] for r in yr); bw=1600/len(yr)
wide=''.join(rect(i*bw+bw*.14,480-470*r['best']/mx,bw*.72,470*r['best']/mx) for i,r in enumerate(yr))
open('sudanwide.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="480" viewBox="0 0 1600 480" fill="#fff">{wide}</svg>')
