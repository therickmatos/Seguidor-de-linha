"""Coroa 64T m0,3 para impressao em FILAMENTO (PLA/PETG, bico 0,4), 3 versoes.

Derivada de engrenagem_aro() de gerar_pecas.py (baseado no EVA-RT, EXOTIC TEAM MX,
AGPL-3.0). Em FDM o dente sai como um cordao so (~0,35-0,45 mm) e a peca tende a sair
maior no raio; por isso as versoes FDM tiram mais da ponta e aprofundam o fundo do dente.
Furo dos pinos maior (furo pequeno fecha em FDM) e marcas maiores e mais para dentro.
Saida: mecânica/stl/PLA/coroa_64T_fdm_*.stl e mecânica/mesas/mesa_coroas_fdm_3pares_PLA.3mf
"""
import sys
from pathlib import Path
import numpy as np
from manifold3d import Manifold
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import manifold3d
if not hasattr(manifold3d, 'set_circular_segments'):  # manifold3d 3.x
    manifold3d.set_circular_segments = getattr(manifold3d, 'set_circular_segments', lambda n: None)
import gerar_pecas as gp
import conferir_montagem as cm
import juntar_mesa_coroas as jm  # noqa: E402  (so as funcoes de 3MF/STL)

RAIZ = AQUI.parent.parent
E = dict(gp.ENGRENAGEM, d_furo_pino=3.40, r_marca=7.8, d_marca=1.3)
VERSOES = {
    1: dict(nome="fdm_A", folga_dente=0.12, fundo_extra=0.10, corte_ponta=0.04),
    2: dict(nome="fdm_B", folga_dente=0.18, fundo_extra=0.15, corte_ponta=0.06),
    3: dict(nome="fdm_C", folga_dente=0.24, fundo_extra=0.20, corte_ponta=0.08),
}

def perfil(v):
    return gp.perfil_engrenagem(E["z"], E["m"], E["alfa"], 0.0, v["folga_dente"],
                                fundo_extra=v["fundo_extra"], corte_ponta=v["corte_ponta"])

def coroa(n):
    g = gp.poligono(perfil(VERSOES[n])).extrude(E["largura"])
    furos = [(E["r_pinos"], 2 * np.pi * k / E["n_pinos"], E["d_furo_pino"]) for k in range(E["n_pinos"])]
    furos += [(E["r_marca"], np.radians(30 + 360 * k / n), E["d_marca"]) for k in range(n)]
    furos += [(0.0, 0.0, E["d_furo_central"])]
    for r, t, d in furos:
        g -= Manifold.cylinder(E["largura"] + 2, d / 2).translate((r * np.cos(t), r * np.sin(t), -1))
    return g

def conferir():
    from shapely.geometry import Polygon
    a = cm.distancia_eixos_caixa()
    print(f"distancia na caixa {a:.3f} mm")
    pin = {x: Polygon(gp.perfil_engrenagem(11, E["m"], E["alfa"], x, 0.0)).buffer(0) for x in (0.0, 0.33)}
    for n, v in VERSOES.items():
        g0 = Polygon(perfil(v)).buffer(0)
        rf = E["m"] * E["z"] / 2 - 1.25 * E["m"] - v["fundo_extra"]
        for x, p0 in pin.items():
            r = [cm.menor_folga(g0, p0, a + d, E["z"])[0] for d in (-0.10, 0.0, 0.10)]
            eps = cm.razao_contato(a, 11, x, E["z"], E["m"], E["alfa"], v["corte_ponta"])
            print(f"  {v['nome']} pinhao x={x:+.2f}: folga min (a-0,1 / caixa / a+0,1) "
                  + " / ".join(f"{w:+.3f}" for w in r) + f"  razao de contato {eps:.2f}")
        print(f"  {v['nome']}: parede marca-fundo do dente {rf - E['r_marca'] - E['d_marca']/2:.2f} mm")

if __name__ == "__main__":
    conferir()
    objs = []; x = 0.0; GAP = 5.0
    for n, v in VERSOES.items():
        m = coroa(n)
        vv, ff = gp.malha(m)
        gp.escrever_stl(vv, ff, RAIZ / "mecânica/stl/PLA" / f"coroa_64T_m0.3_{v['nome']}.stl", f"coroa 64T {v['nome']}")
        t0 = jm.ler(str(RAIZ / "mecânica/stl/PLA" / f"coroa_64T_m0.3_{v['nome']}.stl"))
        t, (w, h) = jm.colocar(t0, x, 0); objs.append((v["nome"] + "_a", t))
        t, _ = jm.colocar(t0, x, h + GAP); objs.append((v["nome"] + "_b", t))
        x += w + GAP
    jm.salvar_3mf(str(RAIZ / "mecânica/mesas/mesa_coroas_fdm_3pares_PLA.3mf"), objs)
    print("mesa", [round(c, 1) for c in jm.bbox([tri for _, t in objs for tri in t])])
