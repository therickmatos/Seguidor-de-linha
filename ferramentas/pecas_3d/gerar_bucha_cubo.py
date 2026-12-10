import struct, math, sys
N=64
def tube(cx,cy,ro,ri,h):
    t=[]
    for k in range(N):
        a0=2*math.pi*k/N; a1=2*math.pi*(k+1)/N
        po=lambda a,z:(cx+ro*math.cos(a),cy+ro*math.sin(a),z)
        pi=lambda a,z:(cx+ri*math.cos(a),cy+ri*math.sin(a),z)
        # externa (normal para fora)
        t+= [(po(a0,0),po(a1,0),po(a1,h)),(po(a0,0),po(a1,h),po(a0,h))]
        # interna (normal para dentro do furo)
        t+= [(pi(a0,0),pi(a1,h),pi(a1,0)),(pi(a0,0),pi(a0,h),pi(a1,h))]
        # topo
        t+= [(po(a0,h),po(a1,h),pi(a1,h)),(po(a0,h),pi(a1,h),pi(a0,h))]
        # fundo
        t+= [(po(a0,0),pi(a1,0),po(a1,0)),(po(a0,0),pi(a0,0),pi(a1,0))]
    return t
def normal(a,b,c):
    u=[b[i]-a[i] for i in range(3)]; v=[c[i]-a[i] for i in range(3)]
    n=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
    m=math.sqrt(sum(x*x for x in n)) or 1
    return tuple(x/m for x in n)
def save(fn,tris):
    with open(fn,'wb') as f:
        f.write(b'bucha cubo helice 1020'.ljust(80,b' ')); f.write(struct.pack('<I',len(tris)))
        for a,b,c in tris:
            f.write(struct.pack('<3f',*normal(a,b,c)))
            for p in (a,b,c): f.write(struct.pack('<3f',*p))
            f.write(b'\0\0')
H=4.0
EXT=[3.2,3.4,3.6]   # linhas (y)
FURO=[1.3,1.5,1.7]  # colunas (x)
tris=[]
for i,de in enumerate(EXT):
    for j,df in enumerate(FURO):
        tris+=tube(j*8.0, -i*8.0, de/2, df/2, H)
save(sys.argv[1],tris)
print(len(tris))
