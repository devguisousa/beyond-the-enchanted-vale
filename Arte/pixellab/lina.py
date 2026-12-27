"""Lina, a irmã do protagonista: criança de 36 px, com o esqueleto articulado do primeiro herói.

Casaco mostarda, cachecol azul como o casaco do irmão e duas tranças ruivas.
"""
import math
import os
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402

sys.path.insert(0, os.path.join(m.AQUI, "..", "teste-visual"))
import personagem as p  # noqa: E402

PALETA = {
    "casaco": ("#f8e096", "#e3b653", "#bd8a3a", "#875c2f", "#553727", "#2a1a18"),
    "forro": ("#8a5a4a", "#6d4540", "#533436", "#3d272e", "#2b1c25", "#170f19"),
    "camisa": ("#fdf5de", "#e9dab8", "#c5ad8d", "#947a6c", "#604b4c", "#33262e"),
    "cachecol": ("#8cc0bd", "#559096", "#386c79", "#274d5e", "#1a3546", "#101e2d"),
    "couro": ("#c99a66", "#97693f", "#6f4733", "#4d302c", "#332023", "#211319"),
    "calca": ("#7f8a86", "#5c6766", "#434c50", "#2f353c", "#212530", "#141820"),
    "cabelo": ("#ea9a5a", "#cc6c3c", "#a34c31", "#74332b", "#4a2025", "#24101a"),
}

CAB_FRENTE = """
.......bbbbbbb........
.....bbaabbbbbcc......
....baaabbbbbbccc.....
...baaabbbabbbcccd....
..baabbbbaabbbbcccd...
..babbbbbabbbbbcccd...
.cbbbbabbbbbbcbbccdd..
.cbbbbabbbabbcbbccdd..
.cbbcbb1bbabcbbcccdd..
.cbbc11cb11cb1bcccdd..
..cb11111111111ccdd...
..b11K1111K1112ccd....
...11K1111KI112c3d....
...22111111122233.....
....2111441122233.....
.....1111112223.......
.......222233.........
........3333..........
""".split()
CAB_LADO = """
......bbbbbbb.........
....bbaabbbbbbb.......
...baabbbbbbbbbbc.....
..cbaabbbabbbbbbbc....
..cbabbbaabbbbbbbbc...
.ccbbbbbabbbbcbbbbc...
.dcbbbbabbbbcbbbb1b...
.dcbbbbabbbcbbb11b1...
.dccbbcbbbccb11111b...
.dccbcbbbcd3111111....
.ddccbbbcc3211111K1...
..dccbbcdd321111IK1...
..ddccdcdd331111111...
...dddccd.3322111111..
....ddd...332221114...
...........3322111....
...........33322......
...........3333.......
""".replace(" ", "1").split()
CAB_COSTAS = """
.......bbbbbbb........
.....bbaabbbbbcc......
....baaabbbbbbccc.....
...baaabbbdbbbcccd....
..baabbbbbdbbbbcccd...
..babbbbbbdbbbbcccd...
.cbbbbabbbdbbcbbccdd..
.cbbbbabbbdbbcbbccdd..
.cbbcbbbbbdbbbbcccdd..
.cbbcbbbbcdcbbbcccdd..
..cbbbbbcc.dcbbccdd...
..ccbbbcc444dccccdd...
...cccccd333dccccd....
....cccd33334dccd.....
.....dd.333344dd......
........33334.........
........3334..........
.........333..........
""".split()


def tranca(t, x, y, comp, balanco, atras=False):
    """Trança: gomos que alternam, com laço na ponta."""
    pts = {}
    for i in range(comp):
        f = i / comp
        cx = x + balanco * f * f
        w = 2.4 if i % 4 != 3 else 1.6
        for k in range(-2, 3):
            if abs(k) <= w - .4:
                pts[(round(cx + k), y + i)] = ("cabelo", min(4, (1 if k < 0 else 2 if k < 1 else 3) + (1 if i % 4 == 3 else 0) + (1 if atras else 0)))
    fx = round(x + balanco)
    for i, j in ((-1, 0), (0, 0), (1, 0), (0, 1), (-1, 2), (1, 2), (0, 2)):
        pts[(fx + i, y + comp + j)] = ("cachecol", 1 if j < 1 else 2) if j < 2 else ("cabelo", 3)
    t.peca(pts, 1)


def configurar():
    """Corpo de criança: mais baixo e estreito, com a cabeça quase do tamanho da de um adulto."""
    p.EX, p.EY, p.ER = .80, .545, .80
    p.CAB_FRENTE, p.CAB_LADO, p.CAB_COSTAS = CAB_FRENTE, CAB_LADO, CAB_COSTAS
    p.PISCA_LINHA = {id(CAB_FRENTE): 12, id(CAB_LADO): 11, id(CAB_COSTAS): -1}
    p.bolsa = lambda *a, **k: None                 # sem bolsa nem alça
    p.linha = lambda *a, **k: None


def quadro(vista, anim, i):
    c = p.ciclo(anim, i)
    c["vento"] *= .5
    t = p.VISTAS[vista](c)
    xs = [x for (x, y), (mat, _) in t.p.items() if mat == "cabelo"]
    ys = [y for (x, y), (mat, _) in t.p.items() if mat == "cabelo"]
    x0, x1, topo = min(xs), max(xs), min(ys)
    s = (1.5 if anim == "andar" else .4) * math.sin(c["fase"] - .7)
    if vista == "frente":
        tranca(t, x0 + 1, topo + 13, 9, -.8 + s); tranca(t, x1 - 1, topo + 13, 9, .8 + s)
    elif vista == "lado":
        tranca(t, x0 + 5, topo + 12, 9, -1.2 + s - (1.2 if anim == "andar" else 0))
    else:
        tranca(t, x0 + 3, topo + 12, 9, -.4 + s); tranca(t, x1 - 4, topo + 12, 9, .6 + s)
    return t


def folha():
    """Parado e andar, 5 direções de 8 quadros em 80 px, como os outros personagens."""
    guardado = {k: getattr(p, k) for k in ("EX", "EY", "ER", "CAB_FRENTE", "CAB_LADO", "CAB_COSTAS", "PISCA_LINHA", "bolsa", "linha")}
    configurar()
    pal = p.paleta(PALETA)
    o = Image.new("RGBA", (m.Q * 8, m.Q * 10), (0, 0, 0, 0))
    # o desenho de frente e o de costas olham para a esquerda; os quadros guardam o lado direito
    vistas = (("frente", False), ("frente", True), ("lado", False), ("costas", True), ("costas", False))
    for a, anim in enumerate(("parado", "andar")):
        for d, (vista, espelha) in enumerate(vistas):
            for i in range(8):
                im = quadro(vista, anim, i).imagem(pal)
                if espelha:
                    im = im.transpose(Image.FLIP_LEFT_RIGHT)
                q = Image.new("RGBA", (m.Q, m.Q), (0, 0, 0, 0))
                q.alpha_composite(im, (8, 4))
                o.paste(q, (i * m.Q, (a * 5 + d) * m.Q))
    for k, v in guardado.items():
        setattr(p, k, v)
    return o


if __name__ == "__main__":
    f = folha()
    f.save(f"{m.SAIDA}/lina.png")
    b = f.crop((0, 0, 80, 80)).getbbox()
    print("altura", b[3] - b[1], "pés na linha", b[3])
