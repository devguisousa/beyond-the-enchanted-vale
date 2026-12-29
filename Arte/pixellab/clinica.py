"""Capítulo 6: a clínica da Marina por dentro, a vista do telhado com as chaminés e os bilhetes molhados."""
import json
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import carvoaria as cb  # noqa: E402
import interior as it  # noqa: E402
import montar as m  # noqa: E402
import salas  # noqa: E402
import vila as v  # noqa: E402
from ruinas import CLARO, FERRO, FOGO, LINHA, PANO, PAU, b, c, contorno, elipse, pau, pt, tela  # noqa: E402

W, H = 480, 320
VERDE = [c(x) for x in ("#b9d8c4", "#86b39a", "#5a8a76", "#3b6358")]
TINTA = (18, 20, 44, 255)


def fundo():
    im = salas.sala(W, H, "reboco" if "reboco" in getattr(v, "PAREDES", {}) else "madeira", (196, 372), lambri=26, sem=81)
    for x in range(14, W - 14):                                                 # parede caiada em cima do lambri
        for y in range(16, 46):
            p = im.getpixel((x, y))
            if p[3] and sum(p[:3]) > 120 and not (170 < x < 222 or 346 < x < 398): im.putpixel((x, y), tuple(min(255, int(k * .35 + w * .62)) for k, w in zip(p[:3], (226, 222, 204))) + (255,))
    return im


def armario():
    """Armário de remédios, aberto, com vidros de toda cor. 84x112."""
    im = tela(84, 112); t = tela(84, 112); b.ret(t, 4, 6, 76, 102, PAU[2]); b.ret(t, 4, 6, 76, 3, PAU[0]); b.ret(t, 4, 6, 2, 102, PAU[1]); b.ret(t, 9, 13, 66, 72, c("#2a1f28")); im.alpha_composite(contorno(t))
    for k in range(3):
        y = 36 + k * 23; b.ret(im, 9, y, 66, 3, PAU[1]); b.ret(im, 9, y + 3, 66, 1, LINHA); x = 12
        while x < 68: x += salas.garrafa(im, x, y, k * 31 + x) + 3
    for x in (9, 43): b.ret(im, x, 88, 32, 17, PAU[1]); b.ret(im, x, 88, 32, 1, PAU[0]); b.ret(im, x, 104, 32, 1, PAU[3]); b.ret(im, x + 14, 95, 4, 3, FERRO[0])
    return im


def bancada():
    """Mesa de trabalho: pilão, ataduras, bule e duas xícaras. 104x62."""
    im = tela(104, 62); t = tela(104, 62); [pau(t, x, 36, x, 58, 6, PAU, 1510 + x) for x in (12, 91)]; b.ret(t, 4, 24, 96, 9, CLARO[1]); b.ret(t, 4, 24, 96, 2, CLARO[0]); b.ret(t, 4, 33, 96, 4, CLARO[3]); im.alpha_composite(contorno(t))
    t = tela(104, 62); b.ret(t, 12, 16, 14, 10, c("#b9aa96")); b.ret(t, 12, 16, 14, 2, c("#e0d6c2")); pau(t, 22, 16, 30, 6, 3, PAU, 1520); [elipse(t, x, y, 5, 4, lambda i, j, e: c("#f4efe0") if e > .3 else c("#cfc6b0")) for x, y in ((41, 21), (51, 21), (46, 15))]
    b.ret(t, 63, 14, 15, 12, c("#6f8fa6")); b.ret(t, 63, 14, 15, 2, c("#a9c8d8")); pau(t, 77, 21, 83, 14, 3, [c("#6f8fa6"), c("#55748a"), c("#3e5668")], 1521); b.ret(t, 68, 11, 5, 3, c("#55748a")); im.alpha_composite(contorno(t)); salas.caneca(im, 86, 26); salas.caneca(im, 93, 28); return im


def desenhos():
    """Desenhos da Clara, pregados na parede. Em todos, um pedaço de papel mais claro onde alguém apagou. 92x40."""
    im = tela(92, 40); r = random.Random(9)
    for k, x in enumerate((3, 33, 63)):
        t = tela(92, 40); y = 4 + k % 2 * 3; b.ret(t, x, y, 25, 30, c("#efe6cf")); im.alpha_composite(contorno(t)); b.ret(im, x + 11, y - 2, 2, 3, FERRO[0])
        for i, (cor, h) in enumerate((("#c86a48", 9), ("#5d7391", 7), ("#d8a040", 11))[:2 + k % 2]):
            a = x + 4 + i * 5; elipse(im, a + 1, y + 20 - h, 2, 2, lambda i_, j, e: c("#e0b090")); b.ret(im, a, y + 22 - h, 3, h - 2, c(cor))
        elipse(im, x + 19, y + 19, 4, 3.4, lambda i, j, e: c("#fbf6e8")); [pt(im, x + 16 + j, y + 21 - j % 2, c("#d8ceb4")) for j in range(6)]; b.ret(im, x + 2, y + 24, 21, 1, VERDE[1]); elipse(im, x + 20, y + 6, 2, 2, lambda i, j, e: c("#f0c050"))
    return im


def biombo():
    im = tela(70, 78); t = tela(70, 78)
    for k in range(3):
        x = 5 + k * 21; b.ret(t, x, 8 + k % 2 * 3, 19, 58, VERDE[0] if k % 2 else VERDE[1]); [b.ret(t, x + i, 10, 1, 54, VERDE[1 if k % 2 else 2]) for i in range(3, 18, 5)]; pau(t, x, 72, x, 5, 3, PAU, 1530 + k); pau(t, x + 19, 72, x + 19, 5, 3, PAU, 1534 + k); b.ret(t, x, 7, 20, 2, PAU[1])
    im.alpha_composite(contorno(t)); return im


def bacia():
    im = tela(38, 50); t = tela(38, 50); [pau(t, x, 46, 19 + (x - 19) * .7, 20, 3, PAU, 1540 + x) for x in (8, 30)]; b.ret(t, 5, 14, 28, 9, c("#e9e6da")); b.ret(t, 5, 21, 28, 2, c("#b8b4a4")); elipse(t, 19, 15, 13, 3.4, lambda i, j, e: c("#8accca") if e < .7 else c("#f7f4ea")); im.alpha_composite(contorno(t)); b.ret(im, 27, 22, 6, 13, c("#efe6cf")); b.ret(im, 27, 32, 6, 1, VERDE[2]); return im


def bilhete():
    """O bilhete de perto: papel que secou torto, a tinta escorrida, e letra de quem segura. 330x190."""
    im = Image.new("RGBA", (330, 190), c("#1a1626")); n, n2 = b.ruido(1551, 12), b.ruido(1552, 4); P = [c(x) for x in ("#ece4cc", "#d3cbb4", "#aeb0a6", "#7f8a8c")]; t = tela(330, 190); r = random.Random(23)
    for y in range(190):
        for x in range(330):
            e = 3 * math.sin(y / 13) + 2.4 * math.sin(x / 19 + 1)
            if 62 + e < x < 268 + e and 22 + e * .6 < y < 170 - e * .5: q = n(x, y) + (y - 90) / 500; pt(t, x, y, P[0 if q < .5 else 1 if q < .64 else 2 if q < .80 else 3])
    im.alpha_composite(contorno(t))
    for j in range(5):
        y, x = 58 + j * 20, 86; fim = 246 - r.randrange(40) * (j == 4)
        while x < fim:
            w = r.randrange(6, 17)
            for i in range(w):
                yy = y - abs((i * 7 + j * 3) % 9 - 4) + r.randrange(2); [pt(im, x + i, yy + q, TINTA) for q in range(2)]
            if r.random() < .5:                                                 # escorrido
                a = x + r.randrange(w); [pt(im, a, y + q, (58, 66, 104, 210 - q * 14)) for q in range(r.randrange(5, 14))]
            x += w + 6
    for x, y, h in ((92, 168, 12), (180, 170, 8), (236, 166, 14)): [pt(im, x + (q % 5 == 0), y + q, c("#8accca")) for q in range(h)]
    return im


def telhado(chamines=17):
    """O vilarejo visto do telhado de casa, no fim da tarde. Dá para contar as chaminés, uma por uma. 330x190."""
    im = Image.new("RGBA", (330, 190), (0, 0, 0, 255)); n = b.ruido(1561, 24); C = [c(x) for x in ("#f6d49a", "#eeb07a", "#d98a6c", "#a86a70", "#6e5272")]
    for y in range(190):
        for x in range(330): im.putpixel((x, y), C[max(0, min(4, int((104 - y) / 27 + n(x * .5, y * 2.4) * 1.5)))] if y < 112 else c("#3d4a4a"))
    elipse(im, 252, 88, 13, 13, lambda i, j, e: c("#fff0c4") if e < .8 else c("#fbe0a4"))
    for x in range(330):                                                        # serra e mata ao longe
        for y in range(int(84 - 13 * n(x * .7, 3) - 8 * math.sin(x / 47)), 118): im.putpixel((x, y), c("#7b5f78") if y < 100 else c("#54506a"))
    for x in range(330):
        for y in range(int(104 - 5 * n(x * 3, 9)), 190): im.putpixel((x, y), c("#3f5a52") if y < 122 else c("#34504a") if n(x * 1.4, y * 1.4) < .55 else c("#3f5f52"))
    def sorteio(sem):                                                           # três fileiras tortas; a do fundo é menor
        r = random.Random(sem); return [(22 + k * (296 // qtd) + r.randrange(-6, 7) + fila * 7, y0 + r.randrange(-3, 4), w0 + r.randrange(-3, 4), fila) for fila, (y0, qtd, w0) in enumerate(((122, 7, 30), (142, 6, 38), (166, 4, 52))) for k in range(qtd)]
    folga = lambda L: min(abs(a - z) for i, a in enumerate(L) for z in L[:i]); casas = max((sorteio(q) for q in range(4000)), key=lambda C_: folga([x + int(w * (.72 if i % 2 else .26)) for i, (x, _, w, _) in enumerate(C_)]))
    T = [[c(x) for x in q] for q in (("#c0785a", "#94543f", "#6a3a34"), ("#a8745c", "#7e5146", "#583838"), ("#8f8078", "#6a5d60", "#483f4a"), ("#7d9480", "#5a7266", "#3d5050"))]; some = 9
    for i, (x, y, w, fila) in enumerate(casas):
        K = T[(i * 7 + fila) % 4]; h = w // 2; t = tela(330, 190); b.ret(t, x + 2, y, w - 4, h - 2, c("#8a6a56") if i % 3 else c("#a89a84")); [b.ret(t, x + 6 + q * (w - 16), y + 4, 5, 5, FOGO[1]) for q in (0, 1)]
        for j in range(h):
            [pt(t, x - 3 + j // 2 + q, y - j, K[0 if (q + j * 2) % 7 == 0 else 1 if q < w * .55 else 2]) for q in range(w + 6 - j)]
        im.alpha_composite(contorno(t))
        if chamines == 16 and i == some: continue
        cx, cy = x + int(w * (.72 if i % 2 else .26)), y - h + (3 if fila else 2); t = tela(330, 190); b.ret(t, cx, cy - 9 - fila * 2, 5 + fila, 12 + fila * 2, c("#8b7f7a")); b.ret(t, cx - 1, cy - 10 - fila * 2, 7 + fila, 2, c("#b4a8a0")); im.alpha_composite(contorno(t))
        for q in range(16):                                                     # fumaça fina, para achar cada uma
            a = cx + 2 + int(2.4 * math.sin(q / 3 + i)) + q // 4; pt(im, a, cy - 13 - fila * 2 - q, (244, 232, 214, max(0, 230 - q * 13))); pt(im, a + 1, cy - 13 - fila * 2 - q, (244, 232, 214, max(0, 150 - q * 9)))
    t = tela(330, 190)                                                          # a beira do nosso telhado, embaixo
    for y in range(180, 190): [pt(t, x, y, c("#5a3a34") if (x // 11 + y // 5) % 2 else c("#72483c")) for x in range(330)]
    im.alpha_composite(contorno(t)); return im


def portinha():
    """A porta de serviço atrás do moinho: baixa demais, com a tranca do lado de fora. 30x36."""
    im = tela(30, 36); t = tela(30, 36); b.ret(t, 3, 3, 24, 31, PAU[3]); [b.ret(t, x, 5, 5, 29, PAU[1 if x % 2 else 2]) for x in (5, 11, 17, 22)]; im.alpha_composite(contorno(t)); t = tela(30, 36); b.ret(t, 2, 16, 26, 5, FERRO[1]); b.ret(t, 2, 16, 26, 1, FERRO[0]); b.ret(t, 11, 13, 9, 11, FERRO[2]); b.ret(t, 11, 13, 9, 1, FERRO[0]); im.alpha_composite(contorno(t)); b.ret(im, 15, 17, 1, 4, LINHA); return im


PECAS = {"portinha": portinha, "armario": armario, "bancada": bancada, "desenhos": desenhos, "biombo": biombo, "bacia": bacia, "maca": lambda: cb.catre(54, ("#86b39a", "#e4e8d8", "#5a8a76"), 1571), "maca2": lambda: cb.catre(54, ("#a9c8d8", "#e8e6da", "#6f97b2"), 1575), "fogao": it.fogao, "tapete": it.tapete, "banquinho": salas.banquinho, "poltrona": salas.poltrona}
OBJETOS = [("armario", 62, 126), ("desenhos", 284, 62), ("fogao", 436, 128), ("maca", 54, 266), ("maca2", 128, 266), ("biombo", 186, 250), ("bancada", 300, 196), ("banquinho", 258, 212), ("poltrona", 372, 214), ("bacia", 134, 122), ("tapete", 306, 262)]
MARCAS = [("entrada", W // 2, H - 24), ("fogo", 436, 108), ("janela", 196, 80), ("marina", 300, 162)]


def exportar(pasta, dados):
    P = os.path.join(m.AQUI, "..", "..", "Jogo", "Assets", "_Project", "Art", "UI", "Portraits"); bilhete().save(f"{P}/quadro_bilhete_0.png"); telhado(17).save(f"{P}/quadro_telhado_0.png"); telhado(16).save(f"{P}/quadro_dezesseis_0.png")
    os.makedirs(pasta, exist_ok=True); fundo().save(f"{pasta}/clinica_fundo.png"); [f().save(f"{pasta}/{n}.png") for n, f in PECAS.items()]
    solidos = [(0, 0, W, it.PAREDE + 2), (0, 0, 14, H), (W - 14, 0, 14, H), (0, H - 12, W, 12)]; lista = lambda q: [{"name": n, "x": x, "baseY": y} for n, x, y in q]
    json.dump({"name": "clinica", "width": W, "height": H, "solids": [dict(zip(("x", "y", "width", "height"), k)) for k in solidos], "objects": lista(OBJETOS), "marks": lista(MARCAS)}, open(dados, "w"))


def previa(pasta, saida):
    im = Image.open(f"{pasta}/clinica_fundo.png").convert("RGBA")
    for n, x, y in sorted(OBJETOS, key=lambda o: (o[0] != "tapete", o[0] != "desenhos", o[2])):
        q = Image.open(f"{pasta}/{n}.png").convert("RGBA"); im.alpha_composite(q, (int(x - q.width / 2), int(y - q.height + (0 if n == "desenhos" else 4))))
    im.alpha_composite(Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70)), (214, 210)); s = Image.new("RGB", (1640, 1060)); s.paste(im.convert("RGB").resize((W * 2, H * 2), 0), (0, 0)); s.paste(bilhete().convert("RGB").resize((660, 380), 0), (970, 0)); s.paste(telhado().convert("RGB").resize((660, 380), 0), (970, 390)); s.paste(telhado(16).convert("RGB").resize((660, 380), 0), (300, 670)); s.save(saida)


if __name__ == "__main__":
    exportar(sys.argv[1], sys.argv[2]); previa(sys.argv[1], sys.argv[3])
