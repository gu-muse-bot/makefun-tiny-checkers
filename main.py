import json,os,urllib.request as u
def sq(i):
    r, p = divmod(i, 4)
    return 2 * p + (r & 1), r
def ix(f, r):
    return r * 4 + (f // 2 if r % 2 == 0 else (f - 1) // 2) if 0 <= f < 8 and 0 <= r < 8 and (f + r) % 2 == 0 else -1
def mid(a, z):
    fa, ra = sq(a); fz, rz = sq(z)
    return ix((fa + fz) // 2, (ra + rz) // 2)
NB = []
for i in range(32):
    f, r = sq(i)
    NB.append([ix(f - 1, r - 1), ix(f + 1, r - 1), ix(f - 1, r + 1), ix(f + 1, r + 1)])
R8=[4,8,11,15,18,24,32,0]
D={1:(2,3),3:(0,1)}
def ev(b):
    s = 0
    for i in range(32):
        p = b[i]
        if not p: continue
        f, r = sq(i)
        g = 1 - 2 * (p > 2)
        if p % 2: s += g * (100 + R8[r if g > 0 else 7 - r] + (2 if 2 <= f <= 5 else 0))
        else: s += g * (300 + 3 * (min(f, 7 - f) + min(r, 7 - r)))
    return s
def jp(b, i, p, path, out):
    f, r = sq(i)
    grew = False
    for d in (range(4) if p % 2 == 0 else D[p]):
        m = NB[i][d]
        if m < 0: continue
        df, dr = sq(m)
        lr = dr + dr - r
        land = ix(df + df - f, lr)
        if land < 0: continue
        q = b[m]
        if q and (q > 2) != (p > 2) and b[land] == 0:
            grew = True
            b[i] = 0; b[m] = 0
            crown = (p == 1 and lr == 7) or (p == 3 and lr == 0)
            b[land] = p + 1 if crown else p
            path.append(land)
            if crown: out.append(tuple(path))
            else: jp(b, land, p, path, out)
            path.pop()
            b[i] = p; b[m] = q; b[land] = 0
    if not grew and len(path) > 1: out.append(tuple(path))
def gn(b, side):
    caps = []
    for i in range(32):
        if b[i] and (b[i] < 3) == side: jp(b, i, b[i], [i], caps)
    if caps: return caps, True
    out = []
    for i in range(32):
        p = b[i]
        if not p or (p < 3) != side: continue
        for d in (range(4) if p % 2 == 0 else D[p]):
            t = NB[i][d]
            if t >= 0 and b[t] == 0: out.append((i, t))
    return out, False
def ap(b, path, cap):
    p = b[path[0]]
    b[path[0]] = 0
    if cap:
        for a, z in zip(path, path[1:]): b[mid(a, z)] = 0
    r = sq(path[-1])[1]
    b[path[-1]] = p + 1 if (p == 1 and r == 7) or (p == 3 and r == 0) else p
TT={}
nodes=0
CAP=0
INF = 10**9
def sr(b, side, depth, alpha, beta):
    global nodes
    nodes += 1
    if nodes > CAP: raise TimeoutError
    mv, cap = gn(b, side)
    if not mv: return -100000 - depth
    if depth <= 0 and not cap: return ev(b) if side else -ev(b)
    key = (bytes(b), side)
    if TT.get(key) in mv:
        mv.remove(TT[key]); mv.insert(0, TT[key])
    best, val = None, -INF
    for p in mv:
        old = b[:]
        ap(b, p, cap)
        v = -sr(b, 1 - side, depth - 1, -beta, -alpha)
        b[:] = old
        if v > val: val, best = v, p
        alpha = max(alpha, val)
        if alpha >= beta: break
    TT[key] = best
    return val
def pk(b, side):
    global nodes
    global CAP
    mv, cap = gn(b, side)
    if len(mv) == 1: return mv[0]
    nodes, CAP = 0, 2600
    best = mv[0]
    for depth in range(1, 27):
        val, cur = -INF, best
        try:
            for p in mv:
                old = b[:]
                ap(b, p, cap)
                v = -sr(b, 1 - side, depth - 1, -INF, INF)
                b[:] = old
                if v > val: val, cur = v, p
        except TimeoutError:
            break
        best = cur
    return best
def ps(pos):
    return [".bBwW".index(c) for c in pos[:32]], 1 if pos[33] == 'b' else 0
def main():
    url = os.environ["MAKEFUN_ENV_URL"]
    def post(route, obj):
        req = u.Request(url + route, data=json.dumps(obj).encode(),
                        headers={"Content-Type": "application/json"})
        with u.urlopen(req) as r: return json.loads(r.read())
    while True:
        st = post("/game", {})
        if st.get("status") == "done": return
        while st.get("status") == "your_move":
            b, side = ps(st["position"])
            p = pk(b, side)
            st = post("/move", {"game": st["game"], "move": "".join(chr(97 + sq(i)[0]) + str(sq(i)[1] + 1) for i in p)})
main()
