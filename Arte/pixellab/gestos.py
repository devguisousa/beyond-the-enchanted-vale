"""Gestos dos moradores: um de trabalho e uma reação para cada um, em oito quadros de frente.

O braço parado sai do desenho e entra um novo, com ombro, cotovelo e mão. Cada gesto vem da
personalidade da pessoa: Garrick martela, Eleanor lê, Edith se assusta, Ambrose balança a cabeça.
"""
import math
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import figurino as f  # noqa: E402
import moradores as mo  # noqa: E402

Q, LINHA = 80, f.LINHA
c = m.base.c
P = {"k": c("#120b1c"), "m": c("#94683f"), "M": c("#6b4634"), "n": c("#c79a62"), "f": c("#c9c4bc"), "F": c("#8c8784"), "g": c("#5a5560"), "p": c("#f4ead2"), "P": c("#cdbb99"), "t": c("#8a7a72"),
     "r": c("#c8483c"), "R": c("#8a2c34"), "v": c("#74b061"), "V": c("#3f7a4c"), "a": c("#5a8ea4"), "A": c("#33586c"), "y": c("#f0c050"), "Y": c("#b87f30"), "w": c("#ffffff"), "o": c("#e89a5a")}
PROPS = {
    "martelo": (".fffff.", "fffffFg", "fFFFFFg", ".ggngg.", "...n...", "...m...", "...n...", "...m...", "...M..."),
    "serra": ("mm............", "mnm.ffffffffff", "mMmffFFFFFFFFf", ".MM.FgFgFgFgF.",),
    "livro": ("..pp.....pp..", "ApppPp.pPpppA", "ApttpPpPpttpA", "AppppPpPppppA", "ApttpPpPpttpA", ".ApppPpPpppA.", "..AAAAAAAAA.."),
    "livro2": ("..pp..p..pp..", "ApppPpppPpppA", "ApttpPPpPttpA", "AppppPpPppppA", "ApttpPpPpttpA", ".ApppPpPpppA.", "..AAAAAAAAA.."),
    "prancheta": ("...FF...", "MppppppM", "MpttttpM", "MppppppM", "MptttppM", "MppppppM", "MMMMMMMM"),
    "mapa": (".pp....pp....pp.", "ppppPPpppPPppppp", "pvvpPPparPPpttpp", "pvppPPpaaPPpprpp", "ppttPPppaPPttppp", ".pppPPpppPPpppp.", "...p....pp...p.."),
    "pao": (".nnn.", "nnYnn", ".nYn."),
    "tigela": (".aaaaaaaaa.", "aPpPpppPpPa", "aaaaaaaaaaa", ".aAaaaaaAA.", "..AAAAAAA..", "...AAAAA..."),
    "ramo": ("..v.v", ".vVvv", "..Vv.", ".vV..", "..V..", "..V.."),
    "bola": (".ppk.", "ppkkp", "pkppp", "kkppP", ".pPP."),
    "la": (".rrr.", "rrRrr", "rRrRr", "rrRrr", ".RRR."),
    "caneca": ("ppppp.", "nnmMMn", "nnmM.n", "FFFFFn", "nnmM..", "nnmM.."),
    "pano": ("pPp.", "ppPp", ".pPp", "..P."),
    "chapeu_mao": ("..mmm..", ".mmmMM.", "mmmMMMM", "kkkkkkk"),
}
# balões de emoção: desenho pequeno, com o pontudo voltado para quem fala
BALOES = {
    "exclama": (".....r.....", ".....rr....", "....rrr....", "....rr.....", "....rr.....", ".....r.....", "...........", "....rr.....", "....rr....."),
    "pergunta": ("...aaaa....", "..aa..aa...", "......aa...", ".....aa....", "....aa.....", "....aa.....", "...........", "....aa.....", "....a......"),
    "reticencias": ("...........", "...........", "...........", "...........", ".tt..tt.tt.", ".tt..tt.tt.", "...........", "...........", "..........."),
    "nota": (".....VVV...", ".....V.VV..", ".....V..V..", ".....V.....", ".....V.....", "...VVV.....", "..VVVV.....", "..VVV......", "..........."),
    "coracao": ("..rr..rr...", ".rrrrrrrr..", ".rwrrrrrr..", ".rrrrrrrR..", "..rrrrrR...", "...rrrR....", "....rR.....", "...........", "..........."),
    "gota": (".....a.....", "....aa.....", "....aaa....", "...awaa....", "...awaaA...", "...aaaAA...", "....aAA....", "...........", "..........."),
    "sono": (".aaaa......", "...a.......", "..a........", ".aaaa.aaa..", "........a..", ".......a...", "......aaa..", "...........", "..........."),
    "raiva": ("..r....r...", "..rr..rr...", "...r..r....", "...........", "..r...r....", ".rr...rr...", ".r.....r...", "...........", "..........."),
    "brilho": (".....y.....", ".....y.....", "....yyy....", "..yyywyyy..", "....yyy....", ".....y..y..", ".....y.yYy.", "........y..", "..........."),
    "martelo": ("..FFFFF....", "..FFFFFg...", "..ggmgg....", "....m......", "....m......", "....M......", "....M......", "...........", "..........."),
    "folha": ("......vv...", "....vvvv...", "...vvVvv...", "..vvVvv....", "..vVvv.....", "..Vv.......", ".V.........", "...........", "..........."),
}


QUADROS = 16                                                            # o dobro do desenho original, com posições no meio


class Tempo(float):
    """Momento do gesto, de 0 a 8. Comparado com inteiros, vale o quadro em que está."""

    def __eq__(self, outro):
        return int(self) == outro

    __hash__ = float.__hash__


def L(valores, i):
    """Valor entre dois quadros, com partida e chegada suaves. O último volta ao primeiro."""
    i = float(i) % len(valores); a = int(i); f_ = i - a; f_ = f_ * f_ * (3 - 2 * f_); return valores[a] + (valores[(a + 1) % len(valores)] - valores[a]) * f_


def prop(o, nome, x, y, espelho=False, giro=0):
    d = PROPS[nome]; im = Image.new("RGBA", (max(len(l) for l in d) + 8, len(d) + 8), (0, 0, 0, 0))
    for j, l in enumerate(d):
        for i, k in enumerate(l):
            if k != ".":
                im.putpixel((i + 4, j + 4), P[k])
    if espelho:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if giro:
        im = im.transpose({90: Image.ROTATE_90, 180: Image.ROTATE_180, 270: Image.ROTATE_270}[giro])
    im = m.base.contornar(im, LINHA); o.alpha_composite(im, (max(0, int(x) - 4), max(0, int(y) - 4)))


class Corpo:
    """O morador parado de frente, com os braços soltos do desenho."""

    def __init__(self, nome):
        fonte, _ = mo.QUEM[nome]; q = Image.open(f"{m.SAIDA}/{fonte}.png").convert("RGBA").crop((0, 0, Q, Q)); self.base = mo.folha(nome).crop((0, 0, Q, Q)); self.nome = nome; self.jovem = mo.altura(nome)
        self.tem_partes = fonte == "heroi"
        if self.tem_partes:
            seg, topo, x0, x1 = f.partes(q, 0); self.meio = (x0 + x1 + 1) / 2; seg_ = {}
            for (x, y), k in seg.items():
                if self.jovem:
                    if y in mo.fileiras(nome):
                        continue
                    if y > 35:
                        x += 1 if x < self.meio - 5 else -1 if x > self.meio + 4 else 0
                    y += sum(1 for t in mo.fileiras(nome) if t > y)
                seg_[x, y] = k
            self.seg, self.topo = seg_, topo + self.jovem
            r = mo.RECEITAS[nome].__closure__; roupa = next(v.cell_contents for v in r if isinstance(v.cell_contents, dict) and "manga" in v.cell_contents); self.manga = roupa["manga"]; self.pele = roupa.get("pele", mo.PELE); self.curta = roupa.get("curta")
        else:
            bb = q.getbbox(); self.seg, self.topo, self.meio = {}, bb[1], (bb[0] + bb[2]) / 2; self.manga = {"dalva": [(78, 122, 126), (56, 94, 104), (40, 70, 84), (28, 48, 62)], "maelis": [(186, 106, 112), (152, 82, 94), (112, 58, 76), (72, 38, 56)], "edith": [(140, 130, 96), (110, 100, 78), (80, 72, 62), (52, 46, 46)]}[nome]; self.pele = mo.PELE; self.curta = None

    def sem_braco(self, o, lado):
        """Apaga o braço de um lado (-1 esquerda do desenho, 1 direita) e refaz o contorno do tronco."""
        fora = set()
        for (x, y), k in self.seg.items():
            if k in ("manga", "mao") and (x - self.meio) * lado > 5:
                fora.add((x, y))
        for (x, y), k in self.seg.items():
            if k == "linha" and (x - self.meio) * lado > 6 and self.topo + 16 < y < self.topo + 37 and any((x + i, y + j) in fora for i in (-1, 0, 1) for j in (-1, 0, 1)):
                fora.add((x, y))
        if not self.tem_partes:
            fora = {(x, y) for y in range(self.topo + 20, self.topo + 36) for x in range(Q) if (x - self.meio) * lado > 9 and o.getpixel((x, y))[3]}
            def pele(x, y):
                r, g, b, a = o.getpixel((x, y)); return a and r > 140 and r > g * 1.22 and r - b > 34 and b > 60
            fora |= {(x, y) for y in range(self.topo + 24, self.topo + 40) for x in range(Q) if (x - self.meio) * lado > 6 and pele(x, y)}      # a mão, que passava do corte
        for p in fora:
            o.putpixel(p, (0, 0, 0, 0))
        for _ in range(4):                                             # rebarbas finas ao lado do corpo
            solto = [(x, y) for y in range(self.topo + 22, self.topo + 40) for x in range(2, Q - 2) if (x - self.meio) * lado > 7 and o.getpixel((x, y))[3] and sum(1 for i in (-1, 0, 1) for j in (-1, 0, 1) if o.getpixel((x + i, y + j))[3]) < 5]
            for p in solto:
                o.putpixel(p, (0, 0, 0, 0))
        import vegetacao
        vegetacao.sem_soltos(o, 24, False)
        borda = {}                                                     # onde a mão cobria o corpo, a silhueta volta a ser contínua
        for y in range(self.topo + 21, self.topo + 40):
            k = 0
            while 0 < int(self.meio + lado * (k + 1)) < Q - 1 and o.getpixel((int(self.meio + lado * (k + 1)), y))[3]:
                k += 1
            borda[y] = k
        for y, k in borda.items():
            alvo = min(max(v for w, v in borda.items() if w <= y), max(v for w, v in borda.items() if w >= y))
            if alvo > k + 1 and any((x, y) in fora for x in range(Q)):
                cor = next((o.getpixel((int(self.meio + lado * j), y)) for j in range(k, 0, -1) if sum(o.getpixel((int(self.meio + lado * j), y))[:3]) > 90), LINHA)
                for j in range(k, alvo + 1):
                    o.putpixel((int(self.meio + lado * j), y), cor if j < alvo else LINHA)
        for x, y in fora:
            if o.getpixel((x, y))[3]:
                continue
            if any((x + i, y) not in fora and self.seg.get((x + i, y)) not in (None, "linha") and o.getpixel((x + i, y))[3] for i in (-1, 1)):
                o.putpixel((x, y), LINHA)

    def braco(self, o, lado, cotovelo, mao, na_frente=True):
        """Ombro, cotovelo e mão, relativos ao centro e ao alto da cabeça."""
        T, X = self.topo, self.meio; o0 = (X + lado * 7.2, T + 20.5); a, b_ = (X + cotovelo[0], T + cotovelo[1]), (X + mao[0], T + mao[1]); pts = []
        for p, q, t0, t1 in ((o0, a, 0, .5), (a, b_, .5, 1)):
            n = max(6, int(math.hypot(q[0] - p[0], q[1] - p[1]) * 2))
            pts += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, t0 + (t1 - t0) * i / n) for i in range(n + 1)]
        for raio, contorno in ((2.9, True), (2.0, False)):
            for x, y, t in pts:
                r = raio - (.25 if t > .55 else 0) + (.2 if t < .15 else 0)
                for j in range(-3, 4):
                    for i in range(-3, 4):
                        if i * i + j * j <= r * r and 0 <= x + i < Q and 0 <= y + j < Q:
                            luz = 0 if i + j < -1 else 1 if i + j < 2 else 2
                            nu = t > .88 or self.curta and t > .42
                            o.putpixel((int(x + i), int(y + j)), LINHA if contorno else tuple((self.pele if nu else self.manga)[min(3, luz + (0 if nu else 0))]) + (255,))


def mover_cabeca(o, topo, dx=0, dy=0, altura=16):
    """Inclina ou baixa a cabeça sem mexer no corpo."""
    dx, dy, topo = round(dx), round(dy), round(topo)
    cab = o.crop((0, 0, Q, topo + altura)); r = o.copy(); r.paste((0, 0, 0, 0), (0, 0, Q, topo + altura)); base = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
    for y in range(topo + altura):
        d = round(dx * (1 - (y - topo) / altura * .7)) if y > topo else dx
        base.alpha_composite(cab.crop((0, y, Q, y + 1)), (0, max(0, y + dy))) if d == 0 else base.paste(cab.crop((0, y, Q, y + 1)), (d, max(0, y + dy)))
    if dy < 0:
        base.alpha_composite(o.crop((0, topo + altura + dy, Q, topo + altura)), (0, topo + altura + dy))
    r.alpha_composite(base); return r


def pular(o, k):
    k = round(k)
    r = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); r.alpha_composite(o, (0, 0)) if k == 0 else r.alpha_composite(o.crop((0, k, Q, Q)), (0, 0)); return r


def agachar(o, topo, k):
    """Dobra os joelhos: o corpo desce sobre as pernas."""
    k = round(k)
    r = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); corte = topo + 40; r.alpha_composite(o.crop((0, corte + k, Q, Q)), (0, corte + k)); r.alpha_composite(o.crop((0, 0, Q, corte + 2)), (0, k)); return r


def ponto(o, x, y, k):
    if 0 <= x < Q and 0 <= y < Q:
        o.putpixel((int(x), int(y)), P[k])


# -------------------------------------------------------------- trabalho: (corpo, quadro) -> imagem
def martelar(b, i):
    o = b.base.copy(); b.sem_braco(o, 1); y = L((4, -4, -8, -8, 2, 15, 15, 11), i); x = L((15, 15, 13, 13, 17, 16, 16, 16), i)
    if i in (5, 6):
        o = mover_cabeca(o, b.topo, 0, 1)
    b.braco(o, 1, (12, 20 if i < 4 else 24), (x, y + 10)); prop(o, "martelo", b.meio + x - 3, b.topo + y + (1 if i < 4 else 4), giro=0 if i < 4 else 270)
    if i in (5, 6):
        for dx, dy in ((9, 14), (12, 18), (5, 13), (14, 13))[: 4 if i == 5 else 2]:
            ponto(o, b.meio + 10 + dx, b.topo + y + dy - (3 if i == 6 else 0), "y")
    return o


def serrar(b, i):
    o = mover_cabeca(b.base.copy(), b.topo, 0, 1); b.sem_braco(o, 1); b.sem_braco(o, -1); d = L((0, 2, 4, 6, 6, 4, 2, 0), i)
    prop(o, "serra", b.meio - 9 + d, b.topo + 29); b.braco(o, -1, (-11, 26), (-7 + d, 31)); b.braco(o, 1, (11, 27), (7, 34))
    for k in range(3):
        ponto(o, b.meio + 2 + (k * 5 + i * 3) % 9, b.topo + 35 + (k * 3 + i * 2) % 8, "n")
    return o


def capinar(b, i):
    o = b.base.copy(); b.sem_braco(o, 1); b.sem_braco(o, -1); k = L((0, -7, -12, -12, -4, 5, 7, 4), i)
    if i in (5, 6):
        o = agachar(o, b.topo, 1)
    x, y = b.meio, b.topo; cabo = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); xa, ya, xb, yb = x - 8, y + 33 + k * .3, x + 16, y + 26 + k * 1.6 + (6 if i > 4 else 0)
    for t in range(60):
        u = t / 59; ponto(cabo, xa + (xb - xa) * u, ya + (yb - ya) * u, "n"); ponto(cabo, xa + (xb - xa) * u, ya + (yb - ya) * u + 1, "M")
    for j in range(5):
        for g in range(3):
            ponto(cabo, xb + g - 1, yb + j, "f" if g < 2 else "g")
    o.alpha_composite(m.base.contornar(cabo, LINHA)); b.braco(o, -1, (-10, 27), (-5, 32 + k * .3)); b.braco(o, 1, (11, 24 + k * .3), (6, 29 + k * .7))
    if i in (5, 6):
        for dx, dy in ((-3, 1), (2, -2), (5, 0)):
            ponto(o, xb + dx, yb + 5 + dy, "Y")
    return o


def ler(b, i, qual="livro"):
    o = mover_cabeca(b.base.copy(), b.topo, 0, 1); b.sem_braco(o, 1); b.sem_braco(o, -1); b.braco(o, -1, (-10, 27), (-6, 27)); b.braco(o, 1, (10, 27), (6 if i != 5 else 2, 27 if i != 5 else 24))
    prop(o, "livro2" if i in (5, 6) else "livro", b.meio - 6, b.topo + 21); return o


def mapa(b, i):
    olha = i in (3, 4, 5); o = b.base.copy() if olha else mover_cabeca(b.base.copy(), b.topo, 0, 1)
    if olha:
        o = mover_cabeca(o, b.topo, L((0, 1, 1, 1), i - 3), 0)
    b.sem_braco(o, 1); b.sem_braco(o, -1); b.braco(o, -1, (-12, 27), (-9, 25)); b.braco(o, 1, (12, 27), (9, 25)); prop(o, "mapa", b.meio - 8, b.topo + 22 + (i == 7)); return o


def anotar(b, i):
    o = mover_cabeca(b.base.copy(), b.topo, 0, 1); b.sem_braco(o, 1); b.sem_braco(o, -1); b.braco(o, -1, (-10, 27), (-4, 29)); prop(o, "prancheta", b.meio - 5, b.topo + 22)
    dx = L((0, 1, 2, 3, 1, 2, 3, 4), i); dy = 0 if i < 4 else 2; b.braco(o, 1, (11, 28), (3 + dx, 27 + dy)); ponto(o, b.meio + 1 + dx, b.topo + 24 + dy, "k"); ponto(o, b.meio + 2 + dx, b.topo + 23 + dy, "y"); return o


def colher(b, i):
    k = L((1, 3, 5, 6, 6, 5, 2, 0), i); o = b.base.copy(); b.sem_braco(o, 1); b.braco(o, 1, (11, 28), (7, 36) if i < 5 else ((8, 28) if i == 5 else (6, 24))); o = agachar(o, b.topo, k)
    if i >= 4:
        prop(o, "ramo", b.meio + (5 if i < 6 else 4), b.topo + (36 if i == 4 else 26 if i == 5 else 17) + k)
    if i >= 6:
        o = mover_cabeca(o, b.topo + k, 1, 0)
    return o


def arrumar(b, i):
    o = b.base.copy(); b.sem_braco(o, 1); b.sem_braco(o, -1); a = L((0, 2, 3, 2, 0, -2, -3, -2), i); o = mover_cabeca(o, b.topo, L((0, 0, 1, 1, 0, 0, -1, -1), i), 0)
    b.braco(o, -1, (-11, 26), (-7 + a, 29 - abs(a) * .5)); b.braco(o, 1, (11, 26), (7 + a, 29 + abs(a) * .3)); ponto(o, b.meio + 7 + a, b.topo + 26, "o"); ponto(o, b.meio + 8 + a, b.topo + 26, "o"); ponto(o, b.meio + 7 + a, b.topo + 25, "v"); return o


def pular_corda(b, i):
    """Pula corda no lugar."""
    a = float(i) / 8 * 2 * math.pi; sobe = max(0, math.sin(a)) * 6; o = pular(b.base.copy(), sobe); o2 = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); x, y = b.meio, b.topo + 26 - sobe
    for k in range(41):                                                # a corda passa por trás e pela frente
        u = k / 40; cx_ = x - 13 + 26 * u; arco = math.sin(u * math.pi); ponto(o2, cx_, y + arco * 24 * -math.cos(a + math.pi), "y"); ponto(o2, cx_, y + 1 + arco * 24 * -math.cos(a + math.pi), "Y")
    r = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
    for im in ((o2, o) if math.cos(a) < 0 else (o, o2)):
        r.alpha_composite(im)
    return r


def pescar(b, i):
    """De frente para o rio: vara para o alto, linha na água e um puxão de vez em quando."""
    costas = mo.folha(b.nome).crop((0, 4 * Q, Q, 5 * Q)); seg, topo, x0, x1 = f.partes(Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((0, 4 * Q, Q, 5 * Q)), 4); meio = (x0 + x1 + 1) / 2; o = costas.copy()
    for (x, y), k in seg.items():                                      # o braço direito vai para a vara
        if k in ("manga", "mao") and x - meio > 6 and y > topo + 22:
            o.putpixel((x, y), (0, 0, 0, 0))
    a = L((0, 0, 1, 0, 0, -3, -5, -2), i); v = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); px, py = meio + 20 + a * .4, topo - 4 - a; mx, my = meio + 9, topo + 24 + a * .4
    for t in range(60):
        u = t / 59; x, y = mx + (px - mx) * u, my + (py - my) * u ** .85; ponto(v, x, y, "n"); ponto(v, x, y + 1, "M")
    bx, by = meio + 33, topo + 17 + (1 if i % 4 < 2 else 0) + (2 if a < -2 else 0)
    for t in range(44):                                                # a linha cai adiante dele e entra no rio
        u = t / 43; ponto(v, px + (bx - px) * u ** 1.5, py + (by - py) * u - 2.5 * math.sin(u * math.pi), "f")
    anel = (i * .5) % 4                                                # a boia, meio afundada, e o anel que se abre na água
    for k in range(28):
        g = k / 28 * 2 * math.pi; r = 2.6 + anel * 1.1
        if (k + int(anel)) % (2 + int(anel)) == 0:
            v.putpixel((min(Q - 1, int(bx + math.cos(g) * r)), int(by + 1 + math.sin(g) * r * .45)), (165, 205, 201, 255))
    ponto(v, bx, by - 2, "r"); ponto(v, bx + 1, by - 2, "r"); ponto(v, bx, by - 1, "r"); ponto(v, bx + 1, by - 1, "R"); ponto(v, bx, by, "p"); ponto(v, bx + 1, by, "p"); q = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); q.alpha_composite(v); q.alpha_composite(o); b.braco(q, 1, (11, 25), (9, 24 + a * .4)); return q


def polir(b, i):
    """Seca uma caneca com o pano."""
    o = mover_cabeca(b.base.copy(), b.topo, 0, 1); b.sem_braco(o, 1); b.sem_braco(o, -1); a = L((0, 1, 2, 1, 0, -1, -2, -1), i); b.braco(o, -1, (-10, 27), (-4, 28)); prop(o, "caneca", b.meio - 3, b.topo + 23); b.braco(o, 1, (11, 26), (4 + a * .6, 27 + a)); prop(o, "pano", b.meio + 2 + a * .6, b.topo + 27 + a); return o


def comer(b, i):
    o = b.base.copy(); b.sem_braco(o, 1); y = L((26, 21, 16, 16, 16, 20, 25, 27), i); b.braco(o, 1, (12, 26), (5 if i in (2, 3, 4) else 7, y)); prop(o, "pao", b.meio + (2 if i in (2, 3, 4) else 5), b.topo + y - 4)
    if i in (3, 4):
        ponto(o, b.meio - 1, b.topo + 18, "n"); ponto(o, b.meio + 4, b.topo + 19 + i, "n")
    return mover_cabeca(o, b.topo, 0, 0)


def pedrinha(b, i):
    o = b.base.copy(); b.sem_braco(o, 1); h_ = L((0, 8, 14, 17, 17, 14, 8, 0), i); o = mover_cabeca(o, b.topo, 1 if 1 < i < 6 else 0, 0); b.braco(o, 1, (12, 27), (13, 24 if i in (0, 7) else 25)); x, y = b.meio + 13, b.topo + 20 - h_
    for dx, dy, k in ((0, 0, "f"), (1, 0, "F"), (0, 1, "F"), (1, 1, "g")):
        ponto(o, x + dx, y + dy, k)
    return o


def varrer(b, i):
    o = b.base.copy(); b.sem_braco(o, 1); b.sem_braco(o, -1); a = L((-6, -3, 1, 5, 8, 5, 1, -3), i); x, y = b.meio, b.topo; v = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); xa, ya, xb, yb = x - a * .4 + 2, y + 18, x + a, y + 42
    for t in range(60):
        u = t / 59; ponto(v, xa + (xb - xa) * u, ya + (yb - ya) * u, "n"); ponto(v, xa + (xb - xa) * u + 1, ya + (yb - ya) * u, "M")
    for j in range(6):
        for g in range(-2 - j // 2, 3 + j // 2):
            ponto(v, xb + g + a * j * .06, yb + j, ("y", "Y", "n")[(g + j) % 3])
    o.alpha_composite(m.base.contornar(v, LINHA)); b.braco(o, -1, (-9, 25), (xa - x + (xb - xa) * .5, 30)); b.braco(o, 1, (10, 25), (xa - x + (xb - xa) * .2, 23))
    for k in range(3):
        ponto(o, xb + (-6 if i > 3 else 6) + k * 2, yb + 5 - (i + k) % 3, "P")
    return o


def espiar(b, i):
    d = L((0, -1, -2, -2, -1, 0, 1, 2), i); o = mover_cabeca(b.base.copy(), b.topo, d, 0); b.sem_braco(o, 1); b.braco(o, 1, (13, 18), (6 + d, 9)); return o


def embaixadinha(b, i):
    h_ = L((0, 9, 16, 20, 20, 16, 9, 0), i); o = b.base.copy(); o = mover_cabeca(o, b.topo, 0, 1 if i in (0, 7) else 0)
    if i in (0, 7):
        r = o.copy(); pe = o.crop((int(b.meio), b.topo + 40, Q, Q)); r.paste((0, 0, 0, 0), (int(b.meio) + 1, b.topo + 41, Q, Q)); r.alpha_composite(pe.crop((1, 3, pe.width, pe.height)), (int(b.meio) + 2, b.topo + 40)); o = r
    prop(o, "bola", b.meio + 6, b.topo + 34 - h_, espelho=i % 4 > 1); return o


def barba_(b, i):
    o = b.base.copy(); b.sem_braco(o, 1); y = L((18, 20, 22, 24, 26, 24, 21, 18), i); b.braco(o, 1, (12, 27), (3, y)); return mover_cabeca(o, b.topo, -1 if i in (3, 4, 5) else 0, 0) if False else o


def cochilar(b, i):
    """Sentado no banco: o corpo desce e a cabeça vai caindo."""
    return agachar(mover_cabeca(b.base.copy(), b.topo, L((0, 0, 0, 1, 1, 1, 0, 0), i), L((0, 1, 2, 2, 3, 3, 2, 0), i)), b.topo, 7)


def tricotar(b, i):
    o = b.base.copy(); b.sem_braco(o, 1); b.sem_braco(o, -1); o = mover_cabeca(o, b.topo, 0, 1); a = L((0, 1, 2, 1, 0, -1, -2, -1), i); x, y = b.meio, b.topo + 27
    b.braco(o, -1, (-10, 26), (-4, 28)); b.braco(o, 1, (10, 26), (4, 28)); prop(o, "la", x - 3, y - 1)
    for t in range(7):
        ponto(o, x - 5 + t + a * .4, y - 4 + t * .5, "f"); ponto(o, x + 5 - t - a * .4, y - 4 + t * .5, "f")
    return o


def mexer(b, i):
    o = b.base.copy(); b.sem_braco(o, 1); b.sem_braco(o, -1); o = mover_cabeca(o, b.topo, 0, 1); a = i / 8 * 2 * math.pi; x, y = b.meio, b.topo; b.braco(o, -1, (-10, 27), (-6, 30)); prop(o, "tigela", x - 6, y + 27); hx, hy = 3 + 2.5 * math.cos(a), 25 + 1.2 * math.sin(a); b.braco(o, 1, (10, 24), (hx, hy - 2))
    for t in range(4):
        ponto(o, x + hx - t * .4, y + hy + t, "m")
    return o


def vigiar(b, i):
    return mover_cabeca(b.base.copy(), b.topo, L((0, -2, -2, -1, 0, 2, 2, 1), i), 0)


# -------------------------------------------------------------- reações
def acenar(b, i, forte=False):
    o = b.base.copy(); b.sem_braco(o, 1); x = L((11, 14, 17, 14, 11, 14, 17, 12), i); y = 10 if 0 < i < 7 else 17; b.braco(o, 1, (13, 19), (x, y))
    return pular(o, L((0, 2, 4, 2, 0, 2, 3, 0), i)) if forte else mover_cabeca(o, b.topo, 1 if i in (2, 6) else 0, 0)


def assustar(b, i):
    o = b.base.copy()
    if b.tem_partes and i < 6:
        b.sem_braco(o, 1); b.sem_braco(o, -1); b.braco(o, -1, (-12, 22), (-8, 16)); b.braco(o, 1, (12, 22), (8, 16))
    elif i < 6:
        b.sem_braco(o, 1); b.sem_braco(o, -1); b.braco(o, 1, (11, 24), (3, 19)); b.braco(o, -1, (-11, 24), (-3, 19))
    return pular(o, L((2, 5, 6, 4, 1, 0, 0, 0), i))


def negar(b, i):
    return mover_cabeca(b.base.copy(), b.topo, L((0, -1, -2, 0, 2, 0, -1, 0), i), 1 if i in (0, 7) else 0)


def assentir(b, i):
    return mover_cabeca(b.base.copy(), b.topo, 0, L((0, 1, 2, 2, 0, 1, 2, 0), i))


def dar_de_ombros(b, i):
    o = b.base.copy(); s = i in (2, 3, 4, 5); b.sem_braco(o, 1); b.sem_braco(o, -1); y = 24 if s else 30; b.braco(o, -1, (-12, 26), (-15 if s else -11, y)); b.braco(o, 1, (12, 26), (15 if s else 11, y)); return mover_cabeca(o, b.topo, 1 if s else 0, 1 if s else 0)


def tirar_chapeu(b, i):
    """Bento e Sebastião levam a mão ao chapéu."""
    o = b.base.copy(); b.sem_braco(o, 1); s = 1 < i < 7; b.braco(o, 1, (14, 17) if s else (12, 25), (8, 4) if s else (12, 20)); return mover_cabeca(o, b.topo, 0, L((0, 0, 1, 2, 2, 1, 0, 0), i))


def cruzar(b, i):
    """Braços cruzados, medindo de cima a baixo."""
    o = b.base.copy(); b.sem_braco(o, 1); b.sem_braco(o, -1); d = 0 if 0 < i < 7 else 1
    b.braco(o, -1, (-10, 27 + d), (4, 25 + d)); b.braco(o, 1, (10, 27 + d), (-4, 27 + d)); return mover_cabeca(o, b.topo, L((0, 0, -1, -1, 0, 1, 0, 0), i), 0)


def recuar(b, i):
    """Encolhe os ombros e recua um passo."""
    o = b.base.copy(); b.sem_braco(o, 1); b.sem_braco(o, -1); b.braco(o, -1, (-10, 25), (-3, 22)); b.braco(o, 1, (10, 25), (3, 22)); r = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); d = L((0, 1, 2, 3, 3, 3, 2, 1), i)
    r.alpha_composite(o, (round(d), 0)); return mover_cabeca(r, b.topo, 0, 1)


def abracar(b, i):
    """Abre os braços para receber quem chega."""
    o = b.base.copy(); b.sem_braco(o, 1); b.sem_braco(o, -1); a = L((12, 15, 17, 18, 18, 17, 15, 12), i); y = L((28, 24, 21, 20, 20, 21, 24, 28), i)
    b.braco(o, -1, (-12, 23), (-a, y)); b.braco(o, 1, (12, 23), (a, y)); return pular(o, L((0, 1, 2, 1, 0, 1, 0, 0), i))


def olhar(b, i):
    """Só olha, e desvia."""
    return mover_cabeca(b.base.copy(), b.topo, L((0, 0, 0, -1, -2, -2, -1, 0), i), 0)


def festejar(b, i):
    return acenar(b, i, True)


# trabalho e, ao ver o herói: desconhecido, conhecido, amigo e próximo
GESTOS = {
    "hazel": (tricotar, assentir, acenar, acenar, abracar), "rosa": (varrer, acenar, acenar, festejar, abracar), "otavio": (pescar, olhar, assentir, acenar, abracar), "teresa": (arrumar, assentir, acenar, acenar, abracar), "ysla": (varrer, assentir, acenar, festejar, abracar), "naevra": (anotar, olhar, assentir, acenar, abracar),
    "clara": (colher, assustar, acenar, festejar, abracar), "miguel": (pular_corda, acenar, festejar, festejar, abracar), "wren": (ler, recuar, olhar, acenar, abracar), "tomas": (comer, recuar, olhar, acenar, festejar),
        "jonas": (polir, acenar, acenar, festejar, abracar), "garrick": (martelar, cruzar, assentir, acenar, abracar), "cecilia": (arrumar, acenar, acenar, festejar, abracar), "thorne": (serrar, olhar, assentir, acenar, festejar), "bento": (capinar, assentir, tirar_chapeu, acenar, abracar),
    "ambrose": (barba_, negar, cruzar, assentir, acenar), "eleanor": (ler, assustar, assentir, acenar, festejar), "marina": (anotar, assentir, acenar, acenar, abracar), "orvell": (colher, olhar, assentir, acenar, abracar),
    "davi": (mapa, assentir, acenar, festejar, abracar), "vessa": (comer, acenar, acenar, festejar, abracar), "sebastiao": (cochilar, assentir, tirar_chapeu, acenar, abracar), "rowan": (pedrinha, cruzar, dar_de_ombros, assentir, acenar),
    "livia": (varrer, assentir, acenar, festejar, abracar), "nyra": (espiar, assustar, acenar, festejar, abracar), "caio": (embaixadinha, acenar, festejar, festejar, abracar), "dalva": (tricotar, olhar, assentir, acenar, abracar),
    "maelis": (mexer, acenar, acenar, abracar, abracar), "edith": (vigiar, assustar, recuar, acenar, abracar),
}


def folha(nome):
    """Uma linha por gesto. Reações são únicas: começam e terminam na pose parada."""
    b = Corpo(nome); o = Image.new("RGBA", (Q * QUADROS, Q * len(GESTOS[nome])), (0, 0, 0, 0))
    for l, g in enumerate(GESTOS[nome]):
        for k in range(QUADROS):
            o.paste(g(b, Tempo(k * 8 / QUADROS if l == 0 else min(7.99, k * 8 / QUADROS))), (k * Q, l * Q))
    return o


def coracao(cheio):
    """Coração de 10x10 da caixa de diálogo."""
    im = Image.new("RGBA", (10, 10), (0, 0, 0, 0)); des = (".kk...kk..", "krrk.krrk.", "krwrkrrrk.", "krrrrrrRk.", "krrrrrrRk.", ".krrrrRk..", "..krrRk...", "...kRk....", "....k.....")
    for j, l in enumerate(des):
        for i, k in enumerate(l):
            if k == "k":
                im.putpixel((i, j), P["R"] if cheio else P["g"])
            elif k != "." and cheio:
                im.putpixel((i, j), P[k])
    return im


def balao(nome):
    """Balão claro de 19x18, um pouco torto, com ponta para baixo à esquerda."""
    im = Image.new("RGBA", (20, 20), (0, 0, 0, 0)); forma = ("....pppppppp......", "..pppppppppppp....", ".pppppppppppppp...", ".ppppppppppppppp..", "pppppppppppppppp..", "pppppppppppppppp..", "pppppppppppppppp..", "pppppppppppppppp..", "pppppppppppppppp..", ".pppppppppppppppP.", ".ppppppppppppppP..", "..pppppppppppPP...", "...ppPppPPPPP.....", "...pP.............", "..pP..............", "..P...............")
    for j, l in enumerate(forma):
        for i, k in enumerate(l):
            if k != ".":
                im.putpixel((i + 1, j + 1), P[k])
    im = m.base.contornar(im, c("#2a2036"))
    for j, l in enumerate(BALOES[nome]):
        for i, k in enumerate(l):
            if k != ".":
                im.putpixel((i + 4, j + 3), P[k])
    return im


if __name__ == "__main__":
    s = Image.new("RGBA", (16 * 50, 9 * 66), (140, 187, 115, 255))
    for n, nome in enumerate(GESTOS):
        g = folha(nome)
        for l in range(4):
            for k, i in enumerate((4, 9)):
                s.alpha_composite(g.crop((i * 80 + 12, (l + 1) * 80 + 2, i * 80 + 66, (l + 1) * 80 + 68)), ((n % 2) * 400 + (l * 2 + k) * 50, n // 2 * 66))
    s.resize((2400, 1782), 0).convert("RGB").save(sys.argv[1])
