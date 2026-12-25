"""Finds the counterparts of the 2004 game's routines, memory and tables in Worldwide Edition (USA).

    python3 worldwide/map_engine.py wct2004_europe.gba worldwide_edition.gba map.pkl

Both games come from one engine, compiled anew: addresses and registers differ. Three steps: routines compared with their addresses masked; anchors from
the effect table, whose columns are the same, through the cards both games have; then along the calls and constants of routines that match.
map.pkl: routine -> routine, its likeness 0..1, instruction -> instruction, and constants and calls with how often each counterpart was seen.
It is a finding aid: check a counterpart in the code before using it. Results: research/worldwide-edition.md.
"""
import bisect, collections, difflib, heapq, pickle, re, struct, sys, time
a, b = (open(p, "rb").read() for p in sys.argv[1:3])
def funcs(d,end):
    H=struct.unpack_from('<%dH'%(end//2),d,0); t=set(); calls=collections.defaultdict(list)
    for i in range(0x60,len(H)-1):
        x,y=H[i],H[i+1]
        if x>>11==30 and y>>11==31:
            o=((x&0x7ff)<<12|(y&0x7ff)<<1); o-=(o&0x400000)<<1
            q=i*2+4+o
            if 0xc0<=q<end: calls[q].append(i*2)
    # called at least once and begins plausibly, plus push{..lr} starts
    starts={q for q,c in calls.items() if (H[q//2]>>8)==0xB5 or len(c)>1}
    starts|={i*2 for i in range(0x60,len(H)) if H[i]>>8==0xB5 and (H[i-1] in(0x4770,0x4700,0x4708,0,0x46c0,0xbd00) or H[i-1]>>8==0x47 or H[i-1]>>8 in(2,3,8) )}
    s=sorted(starts); out={}
    for p,q in zip(s,s[1:]+[end]):
        q=min(q,p+0x3000); w=[];i=p//2;lit=set()
        while i<q//2:
            h=H[i]
            if i*2 in lit: w.append('L');i+=2;continue
            if h>>11==9: lit.add((i*2+4&~3)+(h&255)*4); w.append(('l',h>>8&7))
            elif h>>11==30 and i+1<len(H) and H[i+1]>>11==31: w.append('B');i+=1
            elif h>>12==13: w.append(('c',h>>8&15))
            elif h>>11==28: w.append('b')
            else: w.append(h)
            i+=1
        if len(w)>5: out[p]=w
    return out,calls,s
FA,CA,SA=funcs(a,0xA0000); FB,CB,SB=funcs(b,0x98000)
print('functions',len(FA),len(FB),'code bytes',sum(map(len,FA.values()))*2,sum(map(len,FB.values()))*2)
def sh(w,k=5): return {tuple(w[i:i+k]) for i in range(max(1,len(w)-k+1))}
GA={p:sh(w) for p,w in FA.items()}; GB={p:sh(w) for p,w in FB.items()}
inv=collections.defaultdict(list)
for p,g in GB.items():
    for x in g: inv[x].append(p)
M={}
for p,g in GA.items():
    c=collections.Counter()
    for x in g:
        l=inv.get(x,())
        if len(l)<60:
            for q in l:c[q]+=1/len(l)**.5
    best=(0,None)
    for q,_ in c.most_common(12):
        s=len(g&GB[q])/len(g|GB[q])
        if s>best[0]: best=(s,q)
    M[p]=best
tot=sum(len(w) for w in FA.values())
for t in(.99,.8,.6,.4,.25): 
    k=[p for p in M if M[p][0]>=t]; print('similarity >=',t,len(k),'functions',round(100*sum(len(FA[p]) for p in k)/tot),'% of code')

ok=lambda r:0<r[0]<0x700 and all(x==0 or (0x8000000<x<0x8098000 and x&1) for x in r[1:])
best=None
for off in range(0,24,4):
    q=0x233000+off
    if ok(struct.unpack_from('<6I',b,q)) and ok(struct.unpack_from('<6I',b,q+24)) and struct.unpack_from('<I',b,q)[0]<struct.unpack_from('<I',b,q+24)[0]:
        lo=q
        while ok(struct.unpack_from('<6I',b,lo-24)):lo-=24
        hi=q
        while ok(struct.unpack_from('<6I',b,hi+24)):hi+=24
        best=(lo,hi)
lo,hi=best; R=[struct.unpack_from('<6I',b,p) for p in range(lo,hi+24,24)]
print(hex(lo),len(R),'ids',hex(R[0][0]),hex(R[-1][0]),'sorted',all(x[0]<y[0] for x,y in zip(R,R[1:])))
name=lambda i:b[0x385564+64*i:0x385564+64*i+64].split(b'\0')[0].decode('latin1')
eu={}
for n in range(1,1139):
    at=0x56E00C+struct.unpack_from('<I',a,0x58ACF4+24*(n-1)+4)[0]; eu[struct.unpack_from('<H',a,0x99A64+2*n)[0]]=a[at:a.index(b'\0',at)].decode('latin1')
norm=lambda s:re.sub('[^a-z0-9]','',s.lower())
RA={struct.unpack_from('<I',a,0xC4313C+24*k)[0]:struct.unpack_from('<5I',a,0xC4313C+24*k+4) for k in range(742)}
byname={norm(v):k for k,v in eu.items()}

S=struct.unpack_from('<1087I',b,0x832b84); T=struct.unpack_from('<3262H',b,0x833c80)
print('T max',max(x for x in T if x<0xffff),'distinct',len(set(T[:1086])),T[1080:1100])
st={norm(eu[struct.unpack_from('<H',a,0x99A64+2*n)[0]]):struct.unpack_from('<I',a,0x663A04+4*(n-1))[0] for n in range(1,1139)}
names=[name(i) for i in range(1086)]
inv={}
for i,v in enumerate(T):
    if v!=0xffff: inv.setdefault(v,i)

def words(d,p,end):
    """tokens with address, literal value or call target"""
    out=[];i=p;lit=set()
    while i<end:
        h=struct.unpack_from('<H',d,i)[0]
        if i&~3 in lit: i+=2; continue
        if h>>11==9:
            q=(i+4&~3)+(h&255)*4; lit.add(q); out.append((('l',h>>8&7),i,('L',struct.unpack_from('<I',d,q)[0])))
        elif h>>11==30:
            g=struct.unpack_from('<H',d,i+2)[0]
            if g>>11==31:
                o=((h&0x7ff)<<12|(g&0x7ff)<<1); o-=(o&0x400000)<<1; out.append(('B',i,('B',i+4+o))); i+=2
            else: out.append((h,i,None))
        elif h>>12==13: out.append((('c',h>>8&15),i,None))
        elif h>>11==28: out.append(('b',i,None))
        elif h>>13==0 or h>>13==1 or h>>12<=4: out.append((h>>6 if h>>13!=1 else h,i,None))
        else: out.append((h,i,None))
        i+=2
    return out
sa=sorted(FA);sb=sorted(FB)
def end(s,p):
    k=bisect.bisect_right(s,p); return min(s[k] if k<len(s) else p+0x200,p+0x3000)
ta={};tb={}
def tok(c,d,s,p):
    if p not in c: c[p]=words(d,p,end(s,p))
    return c[p]
anch=[]
for r in R:
    if r[0] in inv:
        k=inv[r[0]]-1
        if 0<=k<1086:
            e=byname.get(norm(names[k]))
            if e in RA: anch+=[(x&~1&0xffffff,y&~1&0xffffff,'eff') for x,y in zip(RA[e],r[1:]) if x and y]
votes=collections.defaultdict(collections.Counter); lits=collections.defaultdict(collections.Counter); hv=collections.defaultdict(collections.Counter)
for x,y,_ in anch: votes[x][y]+=3
for p,(s,q) in M.items():
    if q and s>.35: votes[p][q]+=2 if s>.8 else 1
done={};queue=[(c.most_common(1)[0][1],x) for x,c in votes.items()]
h=[(-n,x) for n,x in queue]; heapq.heapify(h); code=lambda q,m:0xc0<=q<m
sim={}; addr={}
t0=time.time()
while h and time.time()-t0<100:
    n,x=heapq.heappop(h)
    if x in done: continue
    y=votes[x].most_common(1)[0][0]; done[x]=y
    A=tok(ta,a,sa,x);B=tok(tb,b,sb,y)
    if not A or not B or len(A)>4000: continue
    m=difflib.SequenceMatcher(None,[w[0] for w in A],[w[0] for w in B],autojunk=False)
    sim[x]=r=m.ratio()
    if r<.45: continue
    for i,j,k in m.get_matching_blocks():
        if k<3: continue
        for u in range(k):
            P,Q=A[i+u],B[j+u]; addr[P[1]]=Q[1]
            if P[2] and Q[2]:
                if P[2][0]=='L':
                    v,w=P[2][1],Q[2][1]
                    lits[v][w]+=1
                    if v&1 and w&1 and 0x8000000<v<0x80A0000 and 0x8000000<w<0x8098000:
                        votes[v&0xfffffe][w&0xfffffe]+=1; heapq.heappush(h,(-votes[v&0xfffffe][w&0xfffffe],v&0xfffffe))
                else:
                    v,w=P[2][1],Q[2][1]
                    if code(v,0xA0000) and code(w,0x98000): votes[v][w]+=1; heapq.heappush(h,(-votes[v][w],v))
print('pairs',len(done),'good (>=.6):',sum(s>=.6 for s in sim.values()),'>=.8:',sum(s>=.8 for s in sim.values()),round(time.time()-t0),'s')
tot=sum(end(sa,p)-p for p in sa); print('code mapped >=.6: %d %%'%(100*sum(end(sa,p)-p for p in done if sim.get(p,0)>=.6)/tot))
for lo,hi,n in((0x02000000,0x03008000,'RAM'),(0x08098000,0x09000000,'ROM data')):
    c=[(v,k.most_common(2)) for v,k in lits.items() if lo<=v<hi]; sure=[x for x in c if len(x[1])==1 or x[1][0][1]>=2*x[1][1][1]]
    print(n,'addresses paired',len(c),'clear',len(sure))

pickle.dump((done, sim, addr, {k: dict(v) for k, v in lits.items()}, {k: dict(v) for k, v in votes.items()}), open(sys.argv[3], 'wb'))
