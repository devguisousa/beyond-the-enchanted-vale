"""Efeitos de golpe e magia feitos na oficina de efeitos do PixelLab, recortados para o jogo.

Os originais ficam em original/efeitos. Os cortes foram desenhados para leste e sudeste: as outras
direções saem por giros exatos de 90 graus e espelho, sem redesenhar nenhum pixel.
"""
import json
import os
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

b = m.base
ORI = f"{m.ORI}/efeitos"
HOR, ANTI, VERT = Image.ROTATE_270, Image.ROTATE_90, Image.FLIP_TOP_BOTTOM


def quadros(nome):
    s = Image.open(f"{ORI}/{nome}.png").convert("RGBA"); return [s.crop((f["frame"]["x"], f["frame"]["y"], f["frame"]["x"] + f["frame"]["w"], f["frame"]["y"] + f["frame"]["h"])) for f in json.load(open(f"{ORI}/{nome}.json"))["frames"]]


def recorte(nome, x, y, lado, alto=None):
    alto = alto or lado; return [q.crop((x - lado // 2, y - alto // 2, x + lado // 2, y + alto // 2)) for q in quadros(nome)]


def girar(L, *passos):
    for p in passos:
        L = [q.transpose(p) for q in L]
    return L


def esvair(L, ultimos, extras, sem=6):
    """Desfaz os últimos quadros aos pedaços, para a explosão não sumir de uma vez."""
    n = b.ruido(sem, 5); o = L[:-ultimos] if ultimos else list(L); fim = (L[-ultimos:] if ultimos else []) + [L[-1]] * extras
    for k, q in enumerate(fim):
        corte = .18 + .72 * (k + 1) / (len(fim) + 1); q = q.copy(); px = q.load()
        for y in range(q.height):
            for x in range(q.width):
                if px[x, y][3] and n(x, y) < corte:
                    px[x, y] = (0, 0, 0, 0)
        o.append(q)
    return o


def por_direcao(leste, sudeste, sentido):
    """Uma lista por direção, na ordem sul, sudeste, leste, nordeste e norte."""
    e, d = leste, sudeste
    if sentido < 0:
        e, d = girar(leste, VERT), girar(sudeste, VERT, HOR)
    # o braço da espada muda de lado ao olhar para sul e norte: ali o corte corre ao contrário
    ei = girar(e, VERT) if sentido else e
    return [girar(ei, HOR), d, e, girar(d, ANTI), girar(ei, ANTI)]


def efeitos():
    """Nome -> lista de quadros. Os golpes têm uma lista por direção, em sequência."""
    corte = [recorte("espada", x, 88, 176)[:-1] for x in (88, 264)]; final = [recorte("espada", x, 264, 176) for x in (88, 264)]; o = {}
    for nome, L in (("corte", por_direcao(*corte, 1)), ("volta", por_direcao(*corte, -1)), ("final", por_direcao(*final, 0))):
        o[nome] = [q for d in L for q in d]
    o["especial_espada"] = quadros("especial_espada")[1:14]; o["dardo"] = recorte("orbes", 36, 56, 40); o["orbe"] = recorte("orbes", 140, 56, 112); o["impacto"] = esvair(quadros("impacto")[:9], 2, 2); o["circulo"] = quadros("circulo")[1:]
    o["eclipse"] = esvair(quadros("eclipse")[2:], 2, 4); o["acerto"] = recorte("acertos", 48, 72, 96)[:6]; o["garra"] = recorte("acertos", 148, 72, 144)[:7]; o["tremor"] = recorte("acertos", 312, 72, 160, 144); return o


def exportar(pasta):
    os.makedirs(pasta, exist_ok=True)
    for f in os.listdir(pasta):
        if f.endswith(".png"):
            os.remove(f"{pasta}/{f}")
    for n, L in efeitos().items():
        for i, q in enumerate(L):
            q.save(f"{pasta}/{n}_{i:02}.png")


if __name__ == "__main__":
    e = efeitos(); s = Image.new("RGBA", (176 * 8, 176 * 6), (38, 38, 54, 255)); h = Image.open("png/heroi_acoes.png").convert("RGBA") if os.path.exists("png/heroi_acoes.png") else None
    for l, (n, g) in enumerate((("corte", 2), ("volta", 3), ("final", 4))):
        for d in range(5):
            q = e[n][d * (len(e[n]) // 5) + 3]; s.alpha_composite(q, (d * 176, l * 176))
            if h and h.height >= 2400:
                s.alpha_composite(h.crop((4 * 80, (g * 5 + d) * 80, 5 * 80, (g * 5 + d + 1) * 80)), (d * 176 + 48, l * 176 + 44))
    s.convert("RGB").save(sys.argv[1] + "/dir.png"); print({k: (len(v), v[0].size) for k, v in e.items()})
