import struct, zipfile, sys
def ler(fn):
    d=open(fn,'rb').read(); n=struct.unpack('<I',d[80:84])[0]
    return [struct.unpack('<9f',d[84+50*k+12:84+50*k+48]) for k in range(n)]
def bbox(t):
    xs=[v for tri in t for v in tri[0::3]]; ys=[v for tri in t for v in tri[1::3]]; zs=[v for tri in t for v in tri[2::3]]
    return min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)
def mover(t,dx,dy,dz): return [tuple(tri[i]+(dx,dy,dz)[i%3] for i in range(9)) for tri in t]
def colocar(t,x0,y0):
    b=bbox(t); return mover(t,x0-b[0],y0-b[2],-b[4]), (b[1]-b[0], b[3]-b[2])
def salvar_stl(fn,objs):
    tris=[tri for _,t in objs for tri in t]
    with open(fn,'wb') as f:
        f.write(b'mesa PLA'.ljust(80,b' ')); f.write(struct.pack('<I',len(tris)))
        for tri in tris: f.write(struct.pack('<3f',0,0,0)+struct.pack('<9f',*tri)+b'\0\0')
def salvar_3mf(fn,objs):
    res=[];items=[]
    for i,(nome,t) in enumerate(objs,1):
        vid={};vs=[];fs=[]
        for tri in t:
            idx=[]
            for p in (tri[0:3],tri[3:6],tri[6:9]):
                k=tuple(round(c,5) for c in p)
                if k not in vid: vid[k]=len(vs); vs.append(k)
                idx.append(vid[k])
            if len(set(idx))==3: fs.append(idx)
        v=''.join(f'<vertex x="{a}" y="{b}" z="{c}"/>' for a,b,c in vs)
        f=''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in fs)
        res.append(f'<object id="{i}" name="{nome}" type="model"><mesh><vertices>{v}</vertices><triangles>{f}</triangles></mesh></object>')
        items.append(f'<item objectid="{i}"/>')
    model=('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" '
      'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'+''.join(res)+
      '</resources><build>'+''.join(items)+'</build></model>')
    with zipfile.ZipFile(fn,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',model)
if __name__ == '__main__':
    S='mecânica/stl/'
    G=[('coroa_1_justa',S+'RESINA/engrenagem_64T_m0.3_1_justa.stl'),('coroa_2_media',S+'RESINA/engrenagem_64T_m0.3_2_media.stl'),('coroa_3_folgada',S+'RESINA/engrenagem_64T_m0.3_3_folgada.stl')]
    C=[('caixa_direita',S+'PETG/gearbox.stl'),('caixa_esquerda',S+'PETG/gearbox_esquerdo_espelhado.stl')]
    GAP=5
    # so coroas
    objs=[];x=0
    for nome,fn in G:
        t,(w,h)=colocar(ler(fn),x,0); objs.append((nome,t)); x+=w+GAP
    salvar_3mf('mecânica/mesas/mesa_coroas_PLA.3mf',objs); salvar_stl('mecânica/mesas/mesa_coroas_PLA.stl',objs)
    print('coroas', [round(v,1) for v in bbox([tri for _,t in objs for tri in t])])
    # coroas + caixas
    objs2=list(objs); y=max(bbox(t)[3] for _,t in objs)+GAP; x=0
    for nome,fn in C:
        t,(w,h)=colocar(ler(fn),x,y); objs2.append((nome,t)); x+=w+GAP
    salvar_3mf('mecânica/mesas/mesa_coroas_e_caixas_PLA.3mf',objs2); salvar_stl('mecânica/mesas/mesa_coroas_e_caixas_PLA.stl',objs2)
    print('tudo', [round(v,1) for v in bbox([tri for _,t in objs2 for tri in t])])
    # 3 pares (2 de cada versao): o robo usa 2 coroas iguais
    objs3=[];x=0
    for nome,fn in G:
        t0=ler(fn)
        t,(w,h)=colocar(t0,x,0); objs3.append((nome+'_a',t))
        t,_=colocar(t0,x,h+GAP); objs3.append((nome+'_b',t)); x+=w+GAP
    salvar_3mf('mecânica/mesas/mesa_coroas_3pares_PLA.3mf',objs3); salvar_stl('mecânica/mesas/mesa_coroas_3pares_PLA.stl',objs3)
    print('3 pares', [round(v,1) for v in bbox([tri for _,t in objs3 for tri in t])])
