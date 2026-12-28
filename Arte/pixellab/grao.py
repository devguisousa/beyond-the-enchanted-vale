"""Grão da magia: todo feitiço é desenhado em blocos de 2x2, com poucos tons chapados e borda dura.

Os originais têm riscos de um pixel só. Reduzir por média os borraria, e por maioria os apagaria:
aqui cada bloco escolhe um tom da escala, e o claro vence o escuro quando o risco é fino.
"""
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

c = m.base.c
ARCANO = [c(x) for x in ("#0f0620", "#26104d", "#47208a", "#7f2ee6", "#b257f7", "#e88cff", "#ffdcf6", "#ffffff")]
MARE = [c(x) for x in ("#04101f", "#0a2a4a", "#0f4f80", "#1a86bd", "#3fbfe0", "#94e6f2", "#e6fdfb")]
ORBE = ARCANO + [c("#5e1238"), c("#b32a55"), c("#ff6a78")]          # as foices vermelhas em volta da orbe
BLOCO = 2


def luz(k):
    return k[0] * .3 + k[1] * .55 + k[2] * .15


def perto(k, tons, memo):
    k = k[:3]
    if k not in memo:
        memo[k] = min(range(len(tons)), key=lambda i: sum((a - b) ** 2 * w for a, b, w in zip(k, tons[i], (3, 4, 2))))
    return memo[k]


def engrossar(L, tons=None, corte=60, vidro=False, fino=3):
    """Devolve os quadros no grão de 2x2.

    tons: a escala em que tudo cai. None guarda as cores do original. vidro: mantém o que era transparente.
    fino: quantos degraus o risco de um pixel só perde, para a linha clara não engordar com o bloco."""
    memo, o = {}, []
    for q in L:
        w, h = q.size; q = q.convert("RGBA"); px = q.load(); n = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = n.load()
        for y in range(0, h - 1, BLOCO):
            for x in range(0, w - 1, BLOCO):
                V = [k for k in (px[x, y], px[x + 1, y], px[x, y + 1], px[x + 1, y + 1]) if k[3] >= corte]
                if not V or len(V) == 1 and luz(V[0]) < 110:
                    continue
                if tons:
                    I = sorted(perto(k, tons, memo) for k in V); i = I[len(I) // 2]
                    if I[-1] - i > 1:                                  # um claro só, no meio do escuro
                        i = max(i, I[-1] - fino)
                    elif len(V) < 3:
                        i = max(0, i - 1)
                    k = tons[i]
                else:
                    V.sort(key=luz); k = V[len(V) // 2]
                a = 255 if not vidro else min(255, sum(z[3] for z in V) // len(V) // 40 * 40 + 15) if max(z[3] for z in V) < 250 else 255
                for j in range(BLOCO):
                    for i in range(BLOCO):
                        d[x + i, y + j] = k[:3] + (a,)
        o.append(limpar(n))
    return o


def limpar(im, minimo=1):
    """Tira blocos escuros soltos, que viram sujeira na grama. Os claros são fagulhas e ficam."""
    px = im.load(); w, h = im.size; fora = []
    for y in range(0, h - 1, BLOCO):
        for x in range(0, w - 1, BLOCO):
            if px[x, y][3] and luz(px[x, y]) < 90:
                v = sum(1 for i in (-2, 0, 2) for j in (-2, 0, 2) if (i or j) and 0 <= x + i < w and 0 <= y + j < h and px[x + i, y + j][3])
                if v <= minimo:
                    fora.append((x, y))
    for x, y in fora:
        for j in range(BLOCO):
            for i in range(BLOCO):
                px[x + i, y + j] = (0, 0, 0, 0)
    return im
