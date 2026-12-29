#!/usr/bin/env python3
"""Peta Jaringan Amplifikasi — modul Superpower Intel Agent Q.

Input CSV tepi publik: sumber,tujuan,relasi  (baris # = komentar)
Perintah:
  network_map.py analyze <tepi.csv> [--html keluar.html]
Keluaran: simpul/tepi, densitas, komponen, derajat teratas, k-core maks,
akun jembatan (articulation), dan peta HTML interaktif mandiri (tanpa CDN).
"""
import collections, csv, html, json, pathlib, sys

def load(path):
    edges = []
    for row in csv.reader(open(path)):
        if not row or row[0].strip().startswith("#") or len(row) < 2: continue
        edges.append((row[0].strip(), row[1].strip(), row[2].strip() if len(row) > 2 else ""))
    return edges

def build(edges):
    adj = collections.defaultdict(set)
    for s, t, _ in edges:
        adj[s].add(t); adj[t].add(s)
    return adj

def components(adj):
    seen, comps = set(), []
    for n in adj:
        if n in seen: continue
        stack, comp = [n], []
        while stack:
            x = stack.pop()
            if x in seen: continue
            seen.add(x); comp.append(x); stack.extend(adj[x] - seen)
        comps.append(comp)
    return sorted(comps, key=len, reverse=True)

def kcore_max(adj):
    deg = {n: len(adj[n]) for n in adj}
    alive, k, best = set(adj), 0, 0
    while alive:
        changed = True
        while changed:
            changed = False
            for n in list(alive):
                if sum(1 for m in adj[n] if m in alive) <= k:
                    alive.discard(n); changed = True
        if alive: best = k + 1
        k += 1
        if k > max(deg.values(), default=0): break
    return best

def bridges(adj):
    """Articulation points via DFS Tarjan."""
    sys.setrecursionlimit(100000)
    disc, low, parent, art, timer = {}, {}, {}, set(), [0]
    def dfs(u):
        timer[0] += 1; disc[u] = low[u] = timer[0]; children = 0
        for v in adj[u]:
            if v not in disc:
                parent[v] = u; children += 1; dfs(v)
                low[u] = min(low[u], low[v])
                if parent.get(u) is None and children > 1: art.add(u)
                if parent.get(u) is not None and low[v] >= disc[u]: art.add(u)
            elif v != parent.get(u):
                low[u] = min(low[u], disc[v])
    for n in adj:
        if n not in disc: parent[n] = None; dfs(n)
    return sorted(art)

def write_html(edges, adj, out):
    nodes = [{"id": n, "deg": len(adj[n])} for n in adj]
    links = [{"s": s, "t": t, "r": r} for s, t, r in edges]
    data = json.dumps({"nodes": nodes, "links": links}, ensure_ascii=False)
    page = f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">
<title>Peta Jaringan Amplifikasi Q</title>
<style>body{{margin:0;background:#0d1117;color:#e6edf3;font-family:system-ui}}
#info{{padding:10px 14px;font-size:14px}} canvas{{display:block}}</style></head>
<body><div id="info">Peta Jaringan Amplifikasi Q — {len(nodes)} simpul, {len(links)} tepi. Seret simpul, arahkan kursor untuk nama.</div>
<canvas id="c"></canvas><script>
const D={data};const cv=document.getElementById('c'),ctx=cv.getContext('2d');
let W,H;function rs(){{W=cv.width=innerWidth;H=cv.height=innerHeight-44}}rs();addEventListener('resize',rs);
const N=D.nodes.map((n,i)=>({{...n,x:W/2+Math.cos(i)*Math.min(W,H)/3,y:H/2+Math.sin(i)*Math.min(W,H)/3,vx:0,vy:0}}));
const idx=Object.fromEntries(N.map(n=>[n.id,n]));let drag=null,hover=null;
cv.onmousedown=e=>{{drag=N.find(n=>Math.hypot(n.x-e.offsetX,n.y-e.offsetY)<14)}};
addEventListener('mouseup',()=>drag=null);
cv.onmousemove=e=>{{hover=N.find(n=>Math.hypot(n.x-e.offsetX,n.y-e.offsetY)<14);
 if(drag){{drag.x=e.offsetX;drag.y=e.offsetY}}}};
function tick(){{for(const a of N){{for(const b of N){{if(a===b)continue;
 let dx=a.x-b.x,dy=a.y-b.y,d=Math.hypot(dx,dy)||1,f=2600/(d*d);
 a.vx+=dx/d*f;a.vy+=dy/d*f}}}}
 for(const l of D.links){{const a=idx[l.s],b=idx[l.t];let dx=b.x-a.x,dy=b.y-a.y,
 d=Math.hypot(dx,dy)||1,f=(d-130)*0.008;a.vx+=dx/d*f;a.vy+=dy/d*f;b.vx-=dx/d*f;b.vy-=dy/d*f}}
 for(const n of N){{if(n!==drag){{n.x+=n.vx;n.y+=n.vy}}n.vx*=0.82;n.vy*=0.82;
 n.x=Math.max(16,Math.min(W-16,n.x));n.y=Math.max(16,Math.min(H-16,n.y))}}
 ctx.clearRect(0,0,W,H);ctx.strokeStyle='rgba(120,160,255,.35)';
 for(const l of D.links){{const a=idx[l.s],b=idx[l.t];ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke()}}
 for(const n of N){{ctx.beginPath();ctx.arc(n.x,n.y,4+n.deg*1.6,0,7);
 ctx.fillStyle=n===hover?'#ffb454':'#58a6ff';ctx.fill();
 if(n.deg>=3||n===hover){{ctx.fillStyle='#e6edf3';ctx.font='11px system-ui';ctx.fillText(n.id,n.x+9,n.y+3)}}}}
 requestAnimationFrame(tick)}}tick();
</script></body></html>"""
    pathlib.Path(out).write_text(page)
    print(f"Peta HTML: {out}")

def analyze(path, html_out=None):
    edges = load(path); adj = build(edges)
    n, m = len(adj), len(edges)
    density = (2 * m / (n * (n - 1))) if n > 1 else 0
    comps = components(adj)
    print(f"# Peta Jaringan: {pathlib.Path(path).name}")
    print(f"Simpul {n}, tepi {m}, densitas {density:.3f}, komponen {len(comps)} "
          f"(terbesar {len(comps[0]) if comps else 0}), k-core maks {kcore_max(adj)}")
    print("\nDerajat teratas:")
    for node, d in sorted(((x, len(adj[x])) for x in adj), key=lambda x: -x[1])[:10]:
        print(f"  {node}: {d}")
    br = bridges(adj)
    print("\nAkun jembatan (putus = jaringan terbelah):", ", ".join(br) if br else "tidak ada")
    if html_out: write_html(edges, adj, html_out)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "analyze":
        out = a[a.index("--html") + 1] if "--html" in a else None
        analyze(a[1], out)
    else: print(__doc__)
