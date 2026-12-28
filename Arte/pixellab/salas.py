"""Interiores do vilarejo: estalagem e biblioteca. Mesmas tábuas, vigas e pedras da casa."""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import interior as it  # noqa: E402
import objetos_vila as ov  # noqa: E402
import vila as v  # noqa: E402
from objetos_vila import CLARO, PALHA, PAU, PEDRA, contorno, elipse, pau, pt, tela  # noqa: E402

b, c = m.base, m.base.c
LINHA = it.LINHA
LIVROS = [[c(x) for x in t] for t in (("#a85648", "#84403c", "#5a2c34"), ("#5c7f8e", "#3f6072", "#2a4256"), ("#7d8f58", "#5c7046", "#3e5038"), ("#c79a56", "#9c7440", "#6e4f34"), ("#8a6f8c", "#665070", "#463754"), ("#b7a68a", "#8f8070", "#665a56"))]


def sala(w, h, parede, janelas, lambri=0, sem=4):
    """Fundo da sala: parede do fundo com 86 px, piso de tábuas, vigas e saída embaixo."""
    P, L = it.PAREDE, it.LADO; im = tela(w, h); b.ret(im, 0, 0, w, h, LINHA); im.paste(v.paredes(parede, w - 2 * L, P - 12, sem), (L, 6)); im.paste(it.piso(w - 2 * L, h - P - 10), (L, P))
    if lambri:
        im.paste(it.madeira(w - 2 * L, lambri, sem + 1), (L, P - lambri - 6)); b.ret(im, L, P - lambri - 9, w - 2 * L, 4, LINHA); im.paste(it.viga(w - 2 * L, True).crop((0, 0, w - 2 * L, 3)), (L, P - lambri - 9))
    im.alpha_composite(v.limpar(it.pedra(w - 2 * L, 11, 3)), (L, P - 11))
    for x in range(L, w - L):
        for y in range(7 + (x // 5 * 7 % 3)):
            p = im.getpixel((x, P + y)); im.putpixel((x, P + y), tuple(int(q * k) for q, k in zip(p[:3], (.50, .48, .60))) + (255,))
    for k in range(5):
        x = L + round(k * (w - 2 * L - 6) / 4); b.ret(im, x - 1, 6, 8, P - 7, LINHA); im.paste(it.viga(P - 8), (x, 6))
    b.ret(im, L, 4, w - 2 * L, 10, LINHA); im.paste(it.viga(w - 2 * L, True), (L, 5))
    for x in range(L, w - L):
        for y in range(12, 15 + (x // 4 * 5 % 4)):
            p = im.getpixel((x, y)); im.putpixel((x, y), tuple(int(q * .5) for q in p[:3]) + (255,))
    for x in (0, w - L):
        b.ret(im, x, 0, L, h, LINHA); im.paste(it.tom(it.viga(h), .62), (x + 3, 0))
    b.ret(im, 0, h - 11, w, 11, LINHA); im.paste(it.tom(it.viga(w, True), .62), (0, h - 9)); px = w // 2
    b.ret(im, px - 25, h - 13, 50, 13, LINHA); im.alpha_composite(v.limpar(it.rec(it.PEDRAS[2])), (px - 24, h - 13)); im.alpha_composite(it.capacho(), (px - 21, h - 33))
    for x in janelas:
        im.alpha_composite(v.janela(), (x - 20, 20))
    return im


def garrafa(o, x, y, sem):
    r = random.Random(sem); k = [c(q) for q in r.choice((("#7fae7a", "#4f8258", "#2f5a44"), ("#c98a4e", "#9a5e38", "#663a2c"), ("#8fb4bc", "#5c8896", "#3a5c70"), ("#a85a5a", "#7c3a44", "#522836")))]; h = r.randrange(9, 14); w = r.choice((3, 4, 4))
    b.ret(o, x, y - h + 4, w, h - 4, k[1]); b.ret(o, x, y - h + 4, 1, h - 5, k[0]); b.ret(o, x + w - 1, y - h + 5, 1, h - 5, k[2]); b.ret(o, x + 1, y - h, max(1, w - 2), 4, k[1]); b.ret(o, x + 1, y - h - 1, max(1, w - 2), 1, CLARO[1])
    if r.random() < .5:
        b.ret(o, x, y - 4, w, 2, c("#e4d6b2"))
    return w


def vela(o, x, y, h=6):
    b.ret(o, x, y - h, 3, h, c("#efe3c2")); b.ret(o, x + 2, y - h, 1, h, c("#c4b08a")); b.ret(o, x - 1, y, 5, 2, PEDRA[2]); b.ret(o, x + 1, y - h - 1, 1, 1, LINHA); b.ret(o, x + 1, y - h - 4, 1, 3, c("#ffc65a")); o.putpixel((x + 1, y - h - 3), c("#fff0b0"))


def caneca(o, x, y):
    b.ret(o, x, y - 6, 5, 6, CLARO[1]); b.ret(o, x, y - 6, 1, 6, CLARO[0]); b.ret(o, x + 4, y - 6, 1, 6, CLARO[3]); b.ret(o, x, y - 4, 5, 1, PEDRA[2]); b.ret(o, x, y - 7, 5, 1, c("#f4ead2")); b.ret(o, x + 5, y - 5, 1, 3, CLARO[3])


# ------------------------------------------------------------------ estalagem
def estalagem():
    im = sala(512, 320, "misto", (150, 344), sem=12); t = tela(512, 320)
    for y, x0, n in ((34, 206, 12), (54, 206, 11)):                    # prateleiras de garrafas atrás do balcão
        x = x0
        for k in range(n):
            x += garrafa(t, x, y, k * 7 + y) + 3 + (k * 5 % 3)
    im.alpha_composite(contorno(t)); t = tela(512, 320); pau(t, 200, 37, 306, 36, 4, CLARO, 201); pau(t, 200, 57, 306, 58, 4, CLARO, 202); im.alpha_composite(contorno(t))
    t = tela(512, 320); pau(t, 388, 30, 422, 30, 14, PAU, 203)          # quadro de chaves
    for k in range(8):
        x = 390 + k * 4; b.ret(t, x, 27, 1, 1, PEDRA[0])
        if k != 2:
            b.ret(t, x, 28, 1, 4 + k % 2, c("#d8b060")); b.ret(t, x, 32 + k % 2, 2, 1, c("#a87a3c"))
    im.alpha_composite(contorno(t)); return im


def balcao():
    im = tela(134, 52); t = tela(134, 52)
    for k, x in enumerate(range(6, 128, 11)):
        pau(t, x + 5, 50 - k % 2, x + 5, 20, 11, (PAU, PAU, CLARO)[k * 2 % 3], 210 + k)
    im.alpha_composite(contorno(t)); t = tela(134, 52); pau(t, 2, 17, 132, 16, 9, CLARO, 222, .5); im.alpha_composite(contorno(t)); t = tela(134, 52)
    for x in (18, 27, 88):
        caneca(t, x, 16)
    vela(t, 108, 15); b.ret(t, 48, 11, 20, 4, c("#a85648")); b.ret(t, 49, 9, 19, 2, c("#f4ead2")); b.ret(t, 48, 14, 20, 1, c("#5a2c34"))   # livro de hóspedes
    elipse(t, 122, 13, 6, 3, lambda x, y, e: CLARO[2 if e > .5 else 3]); im.alpha_composite(contorno(t)); return im


def mesa_redonda(sem):
    im = tela(60, 46); t = tela(60, 46); pau(t, 29, 44, 30, 24, 8, PAU, 230 + sem); pau(t, 17, 45, 43, 44, 4, PAU, 231 + sem); im.alpha_composite(contorno(t)); t = tela(60, 46); n = b.ruido(sem, 6)
    elipse(t, 30, 20, 26, 12, lambda x, y, e: PAU[3]); elipse(t, 30, 17, 26, 12, lambda x, y, e: CLARO[max(0, min(3, (0 if e > .88 and y < 17 else 1) + (1 if (x + sem) % 9 == 0 else 0) + (1 if n(x * .5, y * 2) > .66 else 0)))]); im.alpha_composite(contorno(t)); t = tela(60, 46)
    vela(t, 28, 17, 5 + sem % 3)
    for x, y in ((14, 17), (42, 19)) if sem % 2 else ((15, 20), (43, 15)):
        elipse(t, x, y, 5, 2.6, lambda i, j, e: PEDRA[0] if e > .45 else c("#d8a860") if sem % 2 else PEDRA[1])
    caneca(t, 36, 14 + sem % 2); im.alpha_composite(contorno(t)); return im


def banquinho():
    im = tela(22, 22); t = tela(22, 22); pau(t, 5, 21, 7, 9, 3, PAU, 241); pau(t, 17, 21, 15, 9, 3, PAU, 242); im.alpha_composite(contorno(t)); t = tela(22, 22); elipse(t, 11, 8, 9, 4, lambda x, y, e: PAU[2]); elipse(t, 11, 6, 9, 4, lambda x, y, e: CLARO[0 if e > .7 and y < 6 else 1 if x < 14 else 2]); im.alpha_composite(contorno(t)); return im


def escada():
    """Escada para os quartos, encostada na parede do fundo."""
    im = tela(76, 112); n = 9
    for k in range(n):
        y = 100 - k * 11; x0 = 6 + k * 1.2; t = tela(76, 112); b.ret(t, int(x0), y, 58, 11, PAU[4]); pau(t, x0, y + 1, x0 + 58, y + 1, 5, CLARO if k % 3 else PAU, 250 + k); im.alpha_composite(contorno(t))
    for x in range(76):                                                # some no escuro, em cima
        for y in range(34):
            p = im.getpixel((x, y))
            if p[3]:
                f_ = .25 + .75 * y / 34; im.putpixel((x, y), tuple(int(q * f_) for q in p[:3]) + (255,))
    t = tela(76, 112); pau(t, 5, 110, 5, 70, 5, PAU, 262); pau(t, 66, 110, 66, 70, 5, PAU, 263); pau(t, 5, 72, 15, 10, 4, CLARO, 264); pau(t, 66, 72, 73, 10, 4, CLARO, 265); im.alpha_composite(contorno(t)); return im


def barris():
    q = Image.open(f"{m.SAIDA}/barril.png").convert("RGBA"); im = tela(62, 54); im.alpha_composite(q, (22, 2)); im.alpha_composite(q, (4, 54 - q.height)); im.alpha_composite(q.transpose(Image.FLIP_LEFT_RIGHT), (34, 54 - q.height - 1)); return im


# ------------------------------------------------------------------ biblioteca
def biblioteca():
    im = sala(480, 336, "reboco", (), 26, 15); t = tela(480, 336); r = random.Random(3)
    for y in range(22, 60):                                            # mapa antigo do vale na parede
        for x in range(208, 272):
            borda = min(x - 208, 271 - x, y - 22, 59 - y); k = c("#e0cfa4") if borda > 1 else c("#b79a6a"); rio = abs(y - 40 - 6 * math.sin((x - 208) / 11)) < 1.4; mata = b.ruido(9, 6)(x, y) > .62
            pt(t, x, y, c("#6f98a4") if rio and borda > 2 else c("#8fa06a") if mata and borda > 3 else k)
    b.ret(t, 236, 47, 3, 3, c("#a84838")); b.ret(t, 204, 20, 72, 3, CLARO[2]); b.ret(t, 204, 59, 72, 3, CLARO[3]); im.alpha_composite(contorno(t)); return im


def lombadas(o, x0, y, larg, alt, sem, falha=None):
    """Livros em pé, com alguns deitados e outros tombados. falha: intervalo vazio."""
    r = random.Random(sem); x = x0
    while x < x0 + larg - 3:
        if falha and falha[0] <= x - x0 < falha[1]:
            x += 1; continue
        k = r.choice(LIVROS); w = r.choice((3, 3, 4, 4, 5)); h = r.randrange(alt - 7, alt - 1); s = r.random()
        if x + w > x0 + larg:
            break
        if s < .06 and x + 10 < x0 + larg:                              # deitados
            for j in range(r.randrange(2, 4)):
                q = r.choice(LIVROS); b.ret(o, x, y - 3 - j * 3, 9, 3, q[1]); b.ret(o, x, y - 3 - j * 3, 9, 1, q[0]); b.ret(o, x + 8, y - 2 - j * 3, 1, 2, c("#e4d6b2"))
            x += 10; continue
        b.ret(o, x, y - h, w, h, k[1]); b.ret(o, x, y - h, 1, h, k[0]); b.ret(o, x + w - 1, y - h + 1, 1, h - 1, k[2])
        if r.random() < .5:
            b.ret(o, x + 1, y - h + 3, w - 2, 1, c("#e0c070")); b.ret(o, x + 1, y - 4, w - 2, 1, c("#e0c070"))
        x += w + (1 if r.random() < .12 else 0)


def estante_alta(sem, falha=False):
    im = tela(72, 104); b.ret(im, 3, 3, 66, 100, LINHA)
    for k in range(4):
        y = 28 + k * 22; b.ret(im, 9, y - 18, 54, 18, c("#1c1220")); lombadas(im, 10, y, 52, 18, sem * 10 + k, (14, 44) if falha and k in (1, 2) else None)
        im.paste(it.tom(it.viga(54, True).crop((0, 0, 54, 4)), 1.05), (9, y))
        for x in range(9, 63):
            q = im.getpixel((x, y - 17)); im.putpixel((x, y - 18), LINHA) if q[3] else None
    t = tela(72, 104); pau(t, 5, 103, 5, 6, 6, PAU, sem * 3 + 270); pau(t, 66, 103, 66, 6, 6, PAU, sem * 3 + 271); pau(t, 1, 5, 71, 5, 7, CLARO, sem * 3 + 272); pau(t, 5, 100, 67, 100, 6, PAU, sem * 3 + 273); im.alpha_composite(contorno(t)); return im


def escadinha():
    im = tela(26, 98); t = tela(26, 98); pau(t, 4, 97, 8, 3, 3, CLARO, 281); pau(t, 21, 97, 18, 3, 3, CLARO, 282)
    for k in range(8):
        pau(t, 6 + k * .4, 88 - k * 11, 20 - k * .2, 87 - k * 11, 3, PAU, 283 + k)
    return contorno(t)


def escrivaninha():
    im = tela(84, 50); t = tela(84, 50); pau(t, 13, 48, 13, 20, 20, PAU, 291); pau(t, 71, 48, 71, 20, 20, PAU, 292); im.alpha_composite(contorno(t))
    for x in (6, 64):
        for y in (25, 34):
            b.ret(im, x, y, 14, 7, LINHA); b.ret(im, x + 1, y + 1, 12, 5, CLARO[1]); b.ret(im, x + 6, y + 3, 2, 1, PEDRA[0])
    t = tela(84, 50); pau(t, 2, 17, 82, 16, 9, CLARO, 293, .4); im.alpha_composite(contorno(t)); t = tela(84, 50)
    for i in range(24):                                                # livro aberto
        y = 9 + abs(i - 11.5) * .18; b.ret(t, 26 + i, int(y), 1, 7, c("#f0e4c4") if i not in (11, 12) else c("#b79a6a"))
        if i % 3 and i not in (11, 12):
            pt(t, 26 + i, y + 2, c("#8a7a72")); pt(t, 26 + i, y + 4, c("#8a7a72"))
    vela(t, 60, 15, 7); lombadas(t, 8, 16, 12, 12, 77); b.ret(t, 70, 12, 5, 4, c("#2f3a52")); pau(t, 72, 12, 77, 2, 1.6, [c("#f4ead2")] * 5, 294); im.alpha_composite(contorno(t)); return im


def fichario():
    im = tela(56, 52); t = tela(56, 52); pau(t, 28, 50, 28, 5, 50, PAU, 301); im.alpha_composite(contorno(t))
    for j in range(4):
        for i in range(4):
            x, y = 6 + i * 11, 10 + j * 10; aberta = (i, j) == (2, 1); b.ret(im, x, y, 10, 8, LINHA); b.ret(im, x + 1, y + 1 + aberta * 2, 8, 6, CLARO[1 if (i + j) % 3 else 0]); b.ret(im, x + 3, y + 3 + aberta * 2, 4, 2, c("#f0e4c4")); b.ret(im, x + 4, y + 6 + aberta, 2, 1, PEDRA[0])
            if aberta:
                b.ret(im, x + 1, y + 1, 8, 2, c("#1c1220"))
    t = tela(56, 52); pau(t, 1, 5, 55, 5, 5, CLARO, 302); im.alpha_composite(contorno(t)); return im


def poltrona():
    im = tela(42, 44); V = [c(x) for x in ("#a8605c", "#844448", "#5e2f3a", "#3e2030")]; t = tela(42, 44)
    for y in range(2, 30):
        w = 13 + min(4, (y - 2) * .8); [pt(t, x, y, V[0 if x < 14 and y < 12 else 1 if x < 27 else 2]) for x in range(int(21 - w), int(21 + w))]
    im.alpha_composite(contorno(t)); t = tela(42, 44)
    for x0, k in ((2, 0), (31, 1)):
        elipse(t, x0 + 4.5, 22, 4.6, 5, lambda x, y, e: V[k]); b.ret(t, x0, 22, 9, 17, V[k + 1]); b.ret(t, x0, 22, 2, 16, V[k])
    for y in range(24, 38):
        b.ret(t, 10, y, 22, 1, V[0] if y < 27 else V[1] if y < 33 else V[2])
    b.ret(t, 5, 39, 3, 4, PAU[2]); b.ret(t, 33, 39, 3, 4, PAU[2]); im.alpha_composite(contorno(t)); return im


def globo():
    im = tela(30, 42); t = tela(30, 42); pau(t, 15, 40, 15, 26, 4, PAU, 311); pau(t, 7, 41, 23, 41, 3, PAU, 312); im.alpha_composite(contorno(t)); t = tela(30, 42); n = b.ruido(31, 5)
    elipse(t, 15, 15, 11, 11, lambda x, y, e: (lambda q, s: tuple(int(a * s) for a in q[:3]))(c("#a8a060") if n(x, y) > .55 else c("#5f93a4"), 1.1 if x + y < 26 else .72 if x + y > 38 else .92)); im.alpha_composite(contorno(t))
    for a in range(-60, 110, 6):
        q = math.radians(a); pt(im, 15 + 13 * math.cos(q), 15 + 13 * math.sin(q), CLARO[0]); pt(im, 15 + 14 * math.cos(q), 15 + 14 * math.sin(q), CLARO[3])
    return im


def pilha(sem):
    im = tela(24, 22); t = tela(24, 22); r = random.Random(sem); y = 21
    for _ in range(5):
        k = r.choice(LIVROS); w, d = r.randrange(13, 19), r.randrange(0, 4); b.ret(t, 2 + d, y - 3, w, 3, k[1]); b.ret(t, 2 + d, y - 3, w, 1, k[0]); b.ret(t, 1 + d + w, y - 2, 1, 2, c("#e4d6b2")); y -= 4
    return contorno(t)


PECAS = {"estalagem_fundo": estalagem, "balcao": balcao, "mesa_redonda1": lambda: mesa_redonda(1), "mesa_redonda2": lambda: mesa_redonda(4), "banquinho": banquinho, "escada": escada, "barris": barris, "lareira": it.fogao, "tapete": it.tapete,
         "biblioteca_fundo": biblioteca, "estante1": lambda: estante_alta(1), "estante2": lambda: estante_alta(2), "estante3": lambda: estante_alta(5), "estante_falha": lambda: estante_alta(3, True), "escadinha": escadinha, "escrivaninha": escrivaninha, "fichario": fichario, "poltrona": poltrona, "globo": globo, "pilha1": lambda: pilha(1), "pilha2": lambda: pilha(6)}
# nome, centro x, base y e área sólida (largura, altura) — em pixels da sala
MOBILIA = {
    "estalagem": (512, 320, [("escada", 56, 120, 70, 30), ("balcao", 254, 134, 130, 24), ("barris", 160, 118, 56, 20), ("lareira", 456, 120, 64, 32), ("mesa_redonda1", 120, 212, 44, 22), ("mesa_redonda2", 232, 236, 44, 22), ("mesa_redonda1", 368, 222, 44, 22),
                              ("banquinho", 82, 214, 16, 9), ("banquinho", 158, 210, 16, 9), ("banquinho", 194, 238, 16, 9), ("banquinho", 272, 236, 16, 9), ("banquinho", 330, 222, 16, 9), ("banquinho", 408, 226, 16, 9), ("banquinho", 224, 158, 16, 9), ("banquinho", 276, 160, 16, 9)]),
    "biblioteca": (480, 336, [("estante1", 52, 120, 66, 22), ("estante2", 130, 119, 66, 22), ("estante_falha", 350, 120, 66, 22), ("estante3", 428, 119, 66, 22), ("escadinha", 172, 124, 18, 10), ("escrivaninha", 240, 172, 78, 24), ("fichario", 296, 120, 50, 20),
                               ("estante3", 76, 236, 66, 22), ("estante1", 148, 238, 66, 22), ("poltrona", 392, 226, 34, 18), ("globo", 444, 214, 22, 12), ("pilha1", 352, 232, 16, 8), ("pilha2", 196, 130, 16, 8)]),
}


def exportar(pasta):
    os.makedirs(pasta, exist_ok=True)
    for n, f in PECAS.items():
        f().save(f"{pasta}/{n}.png")
    for i, q in enumerate(it.fogos()):
        q.save(f"{pasta}/lareira_fogo_{i:02}.png")


if __name__ == "__main__":
    s = Image.new("RGB", (512 * 2, 336 * 2)); q = {n: f() for n, f in PECAS.items()}; y0 = 0
    for k, (n, (w, h, mob)) in enumerate(MOBILIA.items()):
        im = q[n + "_fundo"].copy(); im.alpha_composite(q["tapete"], (w // 2 - 62 + (110 if n == "biblioteca" else 0), 196))
        for p, x, y, _, _ in sorted(mob, key=lambda e: e[2]):
            im.alpha_composite(q[p], (round(x - q[p].width / 2), y - q[p].height))
            if p == "lareira":
                im.alpha_composite(it.fogo(), (round(x - q[p].width / 2), y - q[p].height))
        g = Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((0, 0, 80, 80)); im.alpha_composite(g, (w // 2 - 40, h - 130)); im.convert("RGB").resize((w * 2, h * 2), 0).save(f"{sys.argv[1]}_{n}.png")
