"""Os cinco lugares dos capítulos 8 a 10: oficinas da Serra, quartel do Campo Raso, mercado do Charco, Mosteiro do Sino e o Coração.

Cada um tem planta própria. As peças vêm dos lugares já prontos, tingidas para o clima de cada um. python3 lugares_finais.py exportar
"""
import json
import math
import os
import random
import sys

import corpo as k
from PIL import Image

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Jogo", "Assets", "_Project")
ARTE, DADOS = f"{RAIZ}/Art/Environments/Places", f"{RAIZ}/Editor/ValleyRoad/Places"
C = 16
R = lambda x, y, w, h: ("r", x, y, w, h)
O = lambda x, y, a, b: ("o", x, y, a, b)

# chao: do claro ao escuro. parede: do claro ao escuro. tinta: a cor que puxa as peças emprestadas
LUGARES = {
    "oficinas": dict(tam=(1408, 1712), chao=("#6d6a76", "#565462", "#444252", "#343242", "#262431"), parede=("#7d7683", "#5a5463", "#413c4b", "#2c2835", "#191620"), tinta=(150, 160, 190), agua=0.0, salas=[
        R(560, 1488, 304, 176), R(656, 1248, 112, 256), R(752, 1040, 528, 288), R(128, 1040, 448, 288), R(560, 1152, 224, 80), R(240, 752, 128, 304), R(240, 752, 720, 128), R(832, 592, 128, 208), R(400, 176, 672, 448)],
        pecas=[("coluna_a", 480, 330), ("coluna_b", 990, 330), ("bancada", 860, 1130), ("bancada", 1130, 1130), ("carrinho", 1010, 1290), ("toras", 200, 1130), ("caixote", 330, 1110), ("caixote", 372, 1118), ("estatua_a", 280, 800), ("estatua_b", 620, 800), ("caixote", 900, 850), ("lampada", 600, 1540), ("lampada", 820, 1540), ("roda", 500, 1140), ("bau", 1230, 1130), ("toras", 460, 270), ("caixote", 560, 250), ("caixote", 600, 258), ("bancada", 1000, 560), ("roda", 1030, 270), ("caixote", 440, 580), ("carrinho", 520, 590), ("estatua_a", 736, 250), ("bancada", 200, 1280), ("caixote", 1230, 1290), ("toras", 1180, 1210)],
        marcas=[("entrada", 712, 1630), ("chefe", 736, 330), ("peca", 520, 470), ("peca", 950, 470), ("peca", 610, 250), ("peca", 860, 250), ("peca", 736, 540), ("monstro_troll", 1010, 1200), ("monstro_enraizado", 520, 830), ("examina_oficinas_corrente", 1130, 1146), ("examina_oficinas_marcas", 280, 816), ("examina_oficinas_carrinho", 1010, 1306), ("luz_brasa", 1000, 1180), ("luz_brasa", 340, 1180), ("luz_brasa", 736, 400), ("luz_brasa", 600, 820)]),
    "quartel": dict(tam=(1280, 1808), chao=("#7a6660", "#62504e", "#4c3e40", "#392f34", "#282127"), parede=("#8a6e62", "#64504c", "#473a3c", "#30282d", "#1b161b"), tinta=(196, 150, 130), agua=0.0, salas=[
        R(528, 1600, 224, 160), R(560, 688, 160, 928)] + [q for y in (784, 1008, 1232, 1440) for q in (R(320, y, 192, 144), R(496, y + 48, 80, 64), R(768, y, 192, 144), R(704, y + 48, 80, 64))] + [R(288, 192, 704, 512)],
        pecas=[("cama", 370, 850), ("cama", 900, 850), ("cama", 370, 1074), ("cama_desfeita", 900, 1074), ("cama", 370, 1298), ("caixote", 900, 1290), ("saco", 370, 1510), ("cavalinho", 890, 1510), ("coluna_a", 350, 300), ("coluna_a", 930, 300), ("coluna_b", 350, 600), ("coluna_b", 930, 600), ("estatua_a", 590, 262), ("estatua_b", 690, 262), ("lampada", 580, 1660), ("bau", 470, 1290), ("banco", 420, 262), ("banco", 860, 262), ("banco", 340, 450), ("banco", 940, 450), ("saco", 400, 660), ("caixote", 880, 664), ("caixote", 920, 672), ("cavalinho", 640, 262), ("caixote", 470, 850), ("saco", 810, 1070), ("caixote", 460, 1510), ("cama", 830, 1290)],
        marcas=[("entrada", 640, 1726), ("chefe", 640, 380), ("monstro_fantasma", 640, 1240), ("monstro_fantasma", 640, 900), ("examina_quartel_cama", 900, 1090), ("examina_quartel_cavalo", 890, 1526), ("examina_quartel_parede", 420, 816), ("luz_brasa", 640, 460), ("luz_brasa", 420, 420), ("luz_brasa", 860, 420), ("luz_brasa", 640, 1000), ("luz_brasa", 640, 1400), ("luz_brasa", 860, 1500)]),
    "mercado": dict(tam=(1504, 1504), chao=("#5f7a70", "#4a6260", "#384c4e", "#29383d", "#1c272d"), parede=("#6a8076", "#4b5e5a", "#35454a", "#232f36", "#12191f"), tinta=(120, 190, 165), agua=.34, salas=[
        R(656, 1312, 192, 144), R(704, 1104, 96, 224), O(752, 704, 520, 424), R(64, 608, 192, 176), R(240, 672, 64, 64), R(1248, 608, 192, 176), R(1200, 672, 64, 64), R(656, 96, 192, 160), R(720, 240, 64, 64)],
        pecas=[("prateleira", 420, 470), ("mesa_botica", 520, 400), ("prateleira", 980, 400), ("mesa_botica", 1090, 470), ("bancada", 400, 960), ("caixote", 500, 1020), ("bancada", 1100, 960), ("caixote", 1000, 1020), ("coluna_a", 330, 720), ("coluna_a", 1174, 720), ("prateleira", 130, 660), ("prateleira", 1370, 660), ("estatua_a", 752, 170), ("bau", 200, 740), ("lampada", 690, 1360), ("lampada", 814, 1360), ("bancada", 620, 370), ("bancada", 880, 370), ("caixote", 330, 860), ("caixote", 1180, 860), ("prateleira", 330, 580), ("prateleira", 1180, 580), ("cavalinho", 1300, 660), ("cavalinho", 1290, 750), ("caixote", 120, 750), ("estatua_b", 420, 700), ("estatua_b", 1084, 700), ("lampada", 600, 1080), ("lampada", 900, 1080)],
        marcas=[("entrada", 752, 1424), ("chefe", 752, 620), ("peca", 560, 600), ("peca", 950, 600), ("peca", 640, 880), ("peca", 880, 880), ("examina_mercado_banca", 1090, 486), ("examina_mercado_lista", 130, 676), ("examina_mercado_brinquedos", 1370, 676), ("luz_verde", 752, 700), ("luz_verde", 440, 520), ("luz_verde", 1060, 520), ("luz_verde", 450, 940), ("luz_verde", 1050, 940), ("luz_verde", 160, 700), ("luz_verde", 1340, 700), ("luz_verde", 752, 1200)]),
    "mosteiro": dict(tam=(1200, 1904), chao=("#8784a0", "#6b6886", "#53506e", "#3e3b56", "#2b2940"), parede=("#9793b0", "#6f6b8c", "#504c6c", "#363350", "#1e1c30"), tinta=(170, 170, 215), agua=0.0, salas=[
        R(496, 1712, 208, 144), R(432, 896, 336, 832), R(144, 1072, 912, 176), O(600, 704, 270, 236), R(560, 368, 80, 160), R(416, 176, 368, 224)],
        pecas=[(n, x, y) for y in (1000, 1300, 1460, 1620) for n, x in (("coluna_a", 460), ("coluna_a", 740))] + [("banco", x, y) for y in (1360, 1420, 1540) for x in (540, 660)] + [("nichos", 230, 1112), ("nichos", 970, 1112), ("altar", 600, 640), ("estatua_a", 420, 660), ("estatua_b", 780, 660), ("sino", 600, 262), ("lampada", 540, 1770), ("lampada", 660, 1770), ("bau", 1010, 1190), ("banco", 540, 1600), ("banco", 660, 1600), ("nichos", 330, 1112), ("nichos", 870, 1112), ("estatua_b", 200, 1220), ("estatua_a", 460, 240), ("estatua_a", 740, 240), ("lampada", 480, 760), ("lampada", 720, 760)],
        marcas=[("entrada", 600, 1822), ("monstro_fantasma", 600, 1160), ("monstro_troll", 860, 1170), ("examina_mosteiro_nichos", 230, 1130), ("examina_mosteiro_altar", 600, 668), ("examina_mosteiro_sino", 600, 286), ("luz_lua", 600, 1600), ("luz_lua", 600, 1300), ("luz_lua", 300, 1160), ("luz_lua", 900, 1160), ("luz_lua", 600, 740), ("luz_lua", 600, 300)]),
    "coracao": dict(tam=(1408, 1712), chao=("#5a5484", "#433e68", "#302c4f", "#211e39", "#141226"), parede=("#5c568a", "#3e3a64", "#292645", "#191730", "#0c0b1a"), tinta=(140, 130, 205), agua=.52, salas=[
        R(592, 1536, 224, 128), R(656, 960, 96, 592), O(704, 560, 470, 370)],
        pecas=[("coluna_a", 330, 480), ("coluna_a", 1078, 480), ("coluna_b", 450, 330), ("coluna_b", 958, 330), ("estatua_a", 590, 260), ("estatua_b", 818, 260), ("coluna_a", 420, 760), ("coluna_a", 988, 760), ("cadeirinha", 704, 270)] + [('cadeirinha', 832, 298), ('cadeirinha', 946, 344), ('cadeirinha', 1034, 415), ('cadeirinha', 1086, 503), ('cadeirinha', 1097, 599), ('cadeirinha', 1065, 692), ('cadeirinha', 994, 772), ('cadeirinha', 891, 831), ('cadeirinha', 516, 831), ('cadeirinha', 413, 772), ('cadeirinha', 342, 692), ('cadeirinha', 310, 599), ('cadeirinha', 321, 503), ('cadeirinha', 373, 415), ('cadeirinha', 461, 344), ('cadeirinha', 575, 298)],
        marcas=[("entrada", 704, 1630), ("chefe", 704, 440), ("peca", 520, 500), ("peca", 890, 500), ("peca", 560, 730), ("peca", 850, 730), ("peca", 704, 620), ("examina_coracao_cadeira", 704, 290), ("luz_lua", 704, 560), ("luz_lua", 440, 560), ("luz_lua", 970, 560), ("luz_lua", 704, 1200), ("luz_lua", 704, 1500)]),
}
FONTE = {"coluna_a": "capela/coluna1", "coluna_b": "capela/coluna2", "estatua_a": "capela/estatua1", "estatua_b": "capela/estatua2", "banco": "capela/banco1", "altar": "capela/altar", "nichos": "capela/nichos", "sino": "capela/sino", "bau": "capela/bau", "bau_aberto": "capela/bau_aberto", "bancada": "serraria/bancada", "caixote": "serraria/caixote", "carrinho": "serraria/carrinho", "toras": "serraria/toras", "saco": "serraria/saco_de_dormir", "cama": "casas/cama", "cama_desfeita": "casas/cama_desfeita", "cavalinho": "casas/cavalinho", "prateleira": "casas/prateleira", "mesa_botica": "casas/mesa_botica", "roda": "porto/roda", "lampada": "arquivo/lampada_acesa", "cadeirinha": "arquivo/cadeirinha", "apagada": "arquivo/lampada"}


def cor(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def dentro(salas, x, y):
    for t, a, b, c, d in salas:
        if t == "r" and a <= x < a + c and b <= y < b + d or t == "o" and ((x - a) / c) ** 2 + ((y - b) / d) ** 2 < 1: return True
    return False


def grade(l):
    W, H = l["tam"]; return [[dentro(l["salas"], i * C + 8, j * C + 8) for i in range(W // C)] for j in range(H // C)]


def fundo(nome):
    l = LUGARES[nome]; W, H = l["tam"]; g = grade(l); im = Image.new("RGBA", (W, H), (6, 5, 10, 255)); px = im.load(); CH, PA = [cor(c) for c in l["chao"]], [cor(c) for c in l["parede"]]; semente = sum(map(ord, nome)); n, n2, r = k.base.ruido(semente, 38), k.base.ruido(semente + 1, 3), random.Random(semente); L, A = len(g[0]), len(g)
    livre = lambda i, j: 0 <= i < L and 0 <= j < A and g[j][i]; laje = {}
    for j in range(A):
        for i in range(L):
            if livre(i, j):
                for y in range(j * C, j * C + C):
                    for x in range(i * C, i * C + C):
                        fila = y // 24; desl = (fila * 17) % 40; col = (x + desl) // 40; q = laje.setdefault((fila, col), r.uniform(-.7, .7)); u, w = (x + desl) % 40, y % 24
                        t = 1.7 + q + (n(x, y) - .5) * 2.4 + (n2(x, y) - .5) * 1.0
                        if u == 0 or w == 0: t += 1.4
                        elif u == 1 or w == 1: t -= .6
                        if l["agua"] and n(x + 300, y + 90) < l["agua"]:             # poça: reflexo em faixas deitadas
                            t = 3.3 + (1 if (y + int(5 * n2(x // 6, y))) % 7 else -1.4)
                        if not livre(i, j - 1): t += 1.2 if y % C < 9 else .5       # sombra da parede
                        if not livre(i - 1, j) and x % C < 5: t += .9
                        px[x, y] = CH[max(0, min(4, int(t)))]
            else:
                alto = next((h_ for h_ in range(1, 5) if livre(i, j + h_)), 0)      # face da parede, com quatro blocos de altura
                perto = any(livre(i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1))
                for y in range(j * C, j * C + C):
                    for x in range(i * C, i * C + C):
                        if alto:
                            fila = y // 13; desl = (fila % 2) * 14; u, w = (x + desl) % 28, y % 13; t = 1.5 + (4 - alto) * .4 + (n(x * 2, y * 2) - .5) * 1.6 + (n2(x, y) - .5) * .9 + (1.3 if u == 0 or w == 0 else -.5 if w == 1 else 0)
                            if alto == 4 and y % C < 4: t = 0 if y % C < 2 else .9
                            px[x, y] = PA[max(0, min(4, int(t)))]
                        elif perto: px[x, y] = PA[4] if (x + y) % 5 else PA[3]
    return im


def tingida(nome, tinta):
    im = Image.open(f"{ARTE}/{FONTE[nome]}.png").convert("RGBA"); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            a, b, c, d = px[x, y]
            if d: s = (a + b + c) / 3; px[x, y] = tuple(int(v * .55 + s * t / 170 * .45) if v < 235 else v for v, t in zip((a, b, c), tinta)) + (d,)
    return im


def exportar(nomes=LUGARES):
    from regioes import Regiao
    for nome in nomes:
        l = LUGARES[nome]; pasta = f"{ARTE}/{nome}"; os.makedirs(pasta, exist_ok=True); fundo(nome).save(f"{pasta}/{nome}_fundo.png")
        for p in sorted({p[0] for p in l["pecas"]} | {"bau_aberto", "apagada"}): tingida(p, l["tinta"]).save(f"{pasta}/{p}.png")
        tapado = [[not c for c in f] for f in grade(l)]; solidos = [dict(zip(("x", "y", "width", "height"), q)) for q in Regiao.juntar(tapado, C)]; lista = lambda q: [{"name": n, "x": x, "baseY": y} for n, x, y in q]
        for n, x, y in l["pecas"] + l["marcas"]: assert dentro(l["salas"], x, y), f"{nome}: {n} fora do chão em {x},{y}"
        json.dump({"name": nome, "width": l["tam"][0], "height": l["tam"][1], "solids": solidos, "objects": lista(l["pecas"]), "marks": lista(l["marcas"])}, open(f"{DADOS}/{nome}.json", "w"), ensure_ascii=False)


def previa(saida):
    o = Image.new("RGBA", (sum(l["tam"][0] for l in LUGARES.values()) // 2, 960), (0, 0, 0, 255)); X = 0
    for nome, l in LUGARES.items():
        im = Image.open(f"{ARTE}/{nome}/{nome}_fundo.png").convert("RGBA")
        for n, x, y in sorted(l["pecas"], key=lambda q: q[2]): q = Image.open(f"{ARTE}/{nome}/{n}.png"); im.alpha_composite(q, (int(x - q.width / 2), max(0, int(y - q.height + 4))))
        im = im.resize((im.width // 2, im.height // 2)); o.alpha_composite(im, (X, 0)); X += im.width
    o.convert("RGB").save(saida)


if __name__ == "__main__":
    exportar() if sys.argv[1] == "exportar" else previa(sys.argv[2])
