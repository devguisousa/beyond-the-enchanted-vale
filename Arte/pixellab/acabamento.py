"""Acabamento dos personagens: mais volume e tecido, sem mudar nenhum traço.

A luz vem do alto, à esquerda, como no resto do jogo. O filtro só olha a vizinhança de cada pixel, então serve para
qualquer folha: andar, gestos, golpes e derrota ficam iguais entre si.
"""
import colorsys
import sys
from PIL import Image

sys.dont_write_bytecode = True

ESCURO = 120                                                         # soma de cores até onde um pixel conta como contorno


def tom(k, luz, calor=0.0, vivo=1.0):
    """Clareia ou escurece girando um pouco a cor: a luz puxa para o quente, e a sombra, para o roxo."""
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in k[:3])); v = max(0, min(1, v * luz)); s = max(0, min(1, s * vivo)); r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return tuple(max(0, min(255, round(x * 255 + d * calor))) for x, d in zip((r, g, b), (14, 4, -12))) + (k[3],)


def e_pele(k):
    r, g, b = k[:3]; return r > 150 and r - b > 38 and g - b > 8 and r - g < 78 and g > 95


def realcar(im):
    im = im.convert("RGBA"); w, h = im.size; a = im.load(); o = im.copy(); p = o.load(); nada = (0, 0, 0, 0)
    g = lambda x, y: a[x, y] if 0 <= x < w and 0 <= y < h else nada
    linha = lambda k: k[3] > 0 and sum(k[:3]) < ESCURO
    corpo = lambda k: k[3] > 0 and sum(k[:3]) >= ESCURO
    for y in range(h):
        for x in range(w):
            k = a[x, y]
            if not k[3]:
                continue
            cima, baixo, esq, dir_ = g(x, y - 1), g(x, y + 1), g(x - 1, y), g(x + 1, y)
            if linha(k):
                # contorno do lado da luz: ganha a cor do que ele cerca. O lado da sombra continua escuro
                fora = not cima[3] or not esq[3]
                dentro = baixo if not cima[3] and corpo(baixo) else dir_ if not esq[3] and corpo(dir_) else None
                if fora and dentro and not e_pele(dentro):
                    c = tom(dentro, .42, -.6, 1.15); p[x, y] = c if sum(c[:3]) > sum(k[:3]) else k
                elif fora and dentro:
                    p[x, y] = tom(dentro, .40, 0, 1.5)
                continue
            pele = e_pele(k)
            topo = linha(cima) and not g(x, y - 2)[3]; lado = linha(esq) and not g(x - 2, y)[3]
            sombra = linha(dir_) and not g(x + 2, y)[3] or linha(baixo) and not g(x, y + 2)[3]
            if topo or lado and not sombra:
                p[x, y] = tom(k, 1.10 if pele else 1.24, .9, .94)
            elif sombra:
                p[x, y] = tom(k, .90 if pele else .82, -.7, 1.08)
            elif pele and corpo(cima) and not e_pele(cima) and sum(cima[:3]) < sum(k[:3]) - 90 and corpo(g(x, y - 2)):
                p[x, y] = tom(k, .86, .2, 1.12)                         # sombra do cabelo e da gola na pele
            elif not pele and corpo(baixo) and corpo(cima) and sum(abs(u - v) for u, v in zip(k, cima)) < 12 and sum(abs(u - v) for u, v in zip(k, baixo)) < 12 and sum(abs(u - v) for u, v in zip(k, dir_)) < 12:
                f = (x * 7 + y // 5 * 3) % 9                             # tecido liso ganha uma trama leve
                p[x, y] = tom(k, 1.09, .5) if f == 0 else tom(k, .92, -.5) if f == 4 else k
    return o


def corar(o, original, d, celula):
    """Um toque de cor nas maçãs do rosto, só de frente e de lado."""
    import rosto
    x0, y0 = celula; q = original.crop((x0, y0, x0 + 80, y0 + 80))
    return o


if __name__ == "__main__":
    P = "../../Jogo/Assets/_Project/Art/Characters/"; N = [("Hero", "heroi"), ("Hero", "heroina"), ("Morgana", "morgana"), ("Garrick", "garrick"), ("Cecilia", "cecilia"), ("Ambrose", "ambrose"), ("Lina", "lina"), ("Orvell", "orvell"), ("Eleanor", "eleanor"), ("Nyra", "nyra")]; s = Image.new("RGBA", (5 * 112, 4 * 62), (112, 150, 92, 255))
    for i, (p, n) in enumerate(N):
        f = Image.open(f"{P}{p}/{n}.png").convert("RGBA").crop((0, 0, 80, 400)); r = realcar(f)
        for k, l in enumerate((0, 2)):
            for z, q in enumerate((f, r)):
                s.alpha_composite(q.crop((12, l * 80 + 8, 68, l * 80 + 70)), (i % 5 * 112 + k * 56, (i // 5 * 2 + z) * 62))
    s.resize((s.width * 3, s.height * 3), 0).convert("RGB").save(sys.argv[1])
