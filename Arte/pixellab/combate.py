"""Combate: armas de mão, guarda do herói, slime, fungo e ícones. Os golpes ficam em golpes.py."""
import math
import os
import random
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import acoes  # noqa: E402
import figurino as f  # noqa: E402
import objetos_vila as ov  # noqa: E402

b, c = m.base, m.base.c
Q, LINHA = m.Q, c("#0d0f1c")
ACO = [c(x) for x in ("#f1f4ee", "#c3cfd2", "#8c9ca8", "#5c6a7e")]
OURO = [c(x) for x in ("#e2b45c", "#a97a38", "#6c4a2c")]

ESCUDO = {"south": (30, 35, 9, 10), "south-east": (36, 34, 8, 10), "east": (37, 32, 5, 10), "north-east": (39, 26, 6, 9), "north": (13, 27, 8, 9)}
FRENTE = ("south", "south-east", "east")


def corpo_sem_mao(nome):
    """Corpo parado, sem a mão que vai segurar a arma."""
    im = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); im.alpha_composite(acoes.rot(nome), (14, 14))
    guia = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); guia.alpha_composite(acoes.rot_heroi(nome), (14, 14))
    seg, topo, x0, x1 = f.partes(guia, m.DIRECOES.index(nome)); meio = (x0 + x1 + 1) / 2; lado = {"south": -1, "north": 1}.get(nome, 0)
    fora = {p for p, k in seg.items() if (k == "mao" and (not lado or (p[0] - meio) * lado > 4)) or lado and k == "manga" and (p[0] - meio) * lado > 6 and p[1] > topo + 23}
    fora |= {(x, y) for (x, y), k in seg.items() if k == "linha" and lado and (x - meio) * lado > 7 and topo + 20 < y < topo + 37 and any((x + i, y + j) in fora for i in (-1, 0, 1) for j in (-1, 0, 1))}
    for x, y in fora:
        if lado:
            im.putpixel((x, y), (0, 0, 0, 0))
        else:
            cor = next((im.getpixel((x + i, y)) for d in range(1, 7) for i in (-d, d) if (x + i, y) not in fora and im.getpixel((x + i, y))[3] and sum(im.getpixel((x + i, y))[:3]) > 90), None)
            im.putpixel((x, y), cor or (0, 0, 0, 0))
    lim = im.copy()
    for x, y in fora:
        if not lim.getpixel((x, y))[3] and any(lim.getpixel((x + i, y))[3] and lim.getpixel((x + i, y))[:3] != LINHA[:3] for i in (-1, 1)):
            im.putpixel((x, y), LINHA)
    import vegetacao
    vegetacao.sem_soltos(im, 24, False)
    return im


def espada(t, x, y, ang, comp=20):
    """Lâmina um pouco gasta, com guarda de latão e cabo de couro."""
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    for i in range(-10, comp * 2):
        k = i / 2; w = 1.5 if k < comp - 4 else 1.5 * (comp - k) / 4
        if k < 1:
            for j in (-.5, .5):
                b.ponto(t, x + dx * k + nx * j, y + dy * k + ny * j, ov.PAU[2 if j < 0 else 3])
            continue
        for j in (-1, -.5, 0, .5, 1):
            if abs(j) <= w - .4:
                b.ponto(t, x + dx * k + nx * j, y + dy * k + ny * j, ACO[(0 if j * (ny + nx) < 0 else 2) if abs(j) > .4 else 1] if int(k) != 9 else ACO[2])
    for j in range(-6, 7):
        for k in (.5, 1.2):
            b.ponto(t, x + dx * k + nx * j / 2, y + dy * k + ny * j / 2, OURO[0 if j < 0 else 1])
    b.ponto(t, x - dx * 5, y - dy * 5, OURO[1])


def cajado(t, x, y, ang, aceso=0):
    """Galho torcido que prende um cristal. Aceso, brilha."""
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    for i in range(-26, 40):
        k = i / 2; w = math.sin(k * .5) * .7
        for j in (-.6, 0, .6):
            b.ponto(t, x + dx * k + nx * (j + w), y + dy * k + ny * (j + w), ov.PAU[1 if j < 0 else 2 if j == 0 else 3])
    px, py = x + dx * 21, y + dy * 21
    for s in (-1, 1):
        for i in range(9):
            u = i / 8; b.ponto(t, px + dx * (u * 7 - 3) + nx * s * (1 + 3.4 * math.sin(u * 2.7)), py + dy * (u * 7 - 3) + ny * s * (1 + 3.4 * math.sin(u * 2.7)), ov.PAU[1 if s < 0 else 3])
    import magia
    for j in range(-3, 4):
        for i in range(-3, 4):
            if abs(i) + abs(j) < 4:
                b.ponto(t, px + dx * 2 + i, py + dy * 2 + j, magia.R[(0 if i + j < 0 else 1) if aceso else (2 if i + j < 0 else 3)])


def escudo(t, cx, cy, rx, ry):
    """Escudo redondo de tábuas, com aro de ferro e um amassado."""
    n = b.ruido(63, 3)

    def cor(x, y, e):
        if e > .72:
            return ACO[1 if x + y < cx + cy - 4 else 2 if x + y < cx + cy + 5 else 3]
        if ((x - cx) / max(1, rx * .3)) ** 2 + ((y - cy) / max(1, ry * .3)) ** 2 < 1:
            return ACO[0 if x + y < cx + cy - 1 else 2]
        tab = int((x - cx + 20) // max(2, rx * .55)); return ov.CLARO[(1 if tab % 2 else 2) + (1 if n(x * .7, y * 2) > .66 or x > cx + rx * .4 else 0)]
    ov.elipse(t, cx, cy, rx, ry, cor)


def guardar(nome, i):
    cx, cy, rx, ry = ESCUDO[nome]; k = 3 if i == 6 else 0; q = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); e = q.copy(); bra = q.copy()
    escudo(e, cx + 14, cy + 14 + k, rx, ry); e = b.contornar(e, LINHA); corpo = acoes.agachar(acoes.rot(nome) if nome in ("south", "south-east") else acoes.corpo_sem(nome, (1 if nome == "north" else 0,)), 1); base = q.copy(); base.alpha_composite(corpo, (14, 14))
    if nome in FRENTE:
        q.alpha_composite(base)
        if nome == "east":
            acoes.braco(q, (39, 38), (cx + 13, cy + 14 + k))
        q.alpha_composite(e)
    else:
        acoes.braco(bra, tuple(v + 14 for v in acoes.OMBROS[nome][1 if nome == "north" else 0]), (cx + 14, cy + 15 + k)); q.alpha_composite(e); q.alpha_composite(base)
    return q


# ------------------------------------------------------------------ slime e fungo: desenho em monstro_slime.py e monstro_fungo.py
def folha_slime():
    """Seis por linha. Onde começa cada movimento: criaturas.QUADROS."""
    import criaturas
    return grade(criaturas.folha("slime"))


def folha_fungo():
    import criaturas
    return grade(criaturas.folha("fungo"))


def grade(quadros, col=6):
    w, h = quadros[0].size; o = Image.new("RGBA", (w * col, h * ((len(quadros) + col - 1) // col)), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        o.paste(q, (i % col * w, i // col * h))
    return o


def esporos():
    """Nuvem que se abre em volta do fungo e se rasga. Seis quadros de 96x72."""
    r = random.Random(3); bolos = [(r.uniform(0, 2 * math.pi), r.uniform(.3, 1), r.uniform(5, 11), r.uniform(0, 6)) for _ in range(20)]; graos = [(r.uniform(0, 2 * math.pi), r.uniform(.5, 1.25), r.randrange(3)) for _ in range(46)]
    L = []; n, n2 = b.ruido(5, 3.6), b.ruido(6, 1.8); cor = [c(x) for x in ("#dcd58e", "#a3a062", "#6a7050", "#454d42")]
    for k in range(6):
        im = Image.new("RGBA", (96, 72), (0, 0, 0, 0)); u = (k + 1) / 6; ab = u ** .55; m = {}
        for a, d, t_, z in bolos:
            cx, cy, rr = 48 + math.cos(a + .25 * u) * d * 36 * ab, 40 + math.sin(a + .25 * u) * d * 23 * ab - 1.6 * k, t_ * (.55 + .6 * ab)
            for y in range(max(0, int(cy - rr)), min(72, int(cy + rr) + 1)):
                for x in range(max(0, int(cx - rr * 1.2)), min(96, int(cx + rr * 1.2) + 1)):
                    e = ((x - cx) / rr / 1.2) ** 2 + ((y - cy) / rr) ** 2 + (n2(x, y) - .5) * .7
                    if e < 1 and n(x + z * 2, y * 1.2) > (k - 1.4) * .19 + max(0, e) * .16:
                        m[x, y] = max(m.get((x, y), -9), -((x - cx) * .5 + (y - cy)) / rr + (n(x * 1.3, y) - .5) * 1.4)
        for p, v in m.items():
            im.putpixel(p, cor[0 if v > .85 else 1 if v > .2 else 2 if v > -.55 else 3])
        for a, d, z in graos:                                          # grãos acesos, que passam da nuvem
            x, y = 48 + math.cos(a) * d * 38 * ab, 38 + math.sin(a) * d * 25 * ab - 2 * k
            if (z + k) % 4 and 1 < x < 94 and 1 < y < 70:
                b.ponto(im, x, y, c("#f4eeb0")); b.ponto(im, x + 1, y, cor[0]) if z else None
        L.append(im)
    return grade(L)



# ------------------------------------------------------------------ ícones
CORES = {"k": "#1a1626", "a": "#f1f4ee", "A": "#c3cfd2", "s": "#8c9ca8", "S": "#5c6a7e", "o": "#e2b45c", "O": "#a97a38", "m": "#94683f", "M": "#6b4634", "l": "#d8ae76", "g": "#a9d68c", "G": "#6fb57c", "v": "#43877a", "w": "#f4fbe0", "r": "#e08a5c", "R": "#c0603f", "d": "#94433a", "p": "#f4e8c8", "P": "#c9b082", "Q": "#ffffff"}
ICONES = {
    "espada": ("............kkk.", "...........kaAk.", "..........kaAsk.", ".........kaAsk..", "........kaAsk...", ".......kaAsk....", "......kaAsk.....", ".....kaAsk......", ".kk.kaAsk.......", ".kokkAsk........", "..kookk.........", "..kOook.........", ".kmkkOok........", "kmMk.kkk........", "kMk.............", ".k.............."),
    "escudo": ("....kkkkkkk.....", "..kkAAAAAsskk...", ".kAAlmmlmmssk...", ".kAlmmmlmmmSk...", "kAllmmmlmmmMSk..", "kAlmmmkkkmmMSk..", "kAlmmkaAskmMSk..", "kAlmmkAssklMSk..", "kslmmkssSkmMSk..", "kslmmmkkkmmMSk..", "ksmmmmmlmmMMSk..", ".ksmmmmlmmMSk...", ".ksSmmmlmMMSk...", "..kkSSSSSSkk....", "....kkkkkkk.....", "................"),
    "adagas": ("............kk..", "..kk.......kaAk.", ".kaAk.....kaAk..", "..kaAk...kaAk...", "...kaAk.kaAk....", "....kaAkaAk.....", ".....kaaAk......", "......kak.......", ".....kakak......", "..kkkaAkaAkkk...", "..koOAk.kaOok...", "...kook.kook....", "..kmkOk.kOkmk...", ".kmk.k...k.kmk..", ".kk.........kk..", "................"),
    "lanca": (".............kkk", "...........kkaAk", "..........kaaAk.", "..........kaAAk.", ".........krAkk..", "........kmkrk...", ".......kmk.k....", "......kmk.......", ".....kmk........", "....kmk.........", "...kmk..........", "..kmk...........", ".kmk............", "kmk.............", "kk..............", "................"),
    "martelo": ("........kkkk....", ".......kaAAskk..", "......kaAAsssSk.", ".....kaAAsssSSk.", "......kAssOSSSk.", ".......ksOSSSk..", "........kOSSk...", ".......kmkkk....", "......kmMk......", ".....kmMk.......", "....kmMk........", "...kmMk.........", "..kmMk..........", ".kmMk...........", ".kkk............", "................"),
    "arco": ("...kkkkk........", "..kmlllkkk......", "...kkkmlllk.....", "...p..kkmmlk....", "....p...kkmlk...", ".....p....kmk...", "......p...kmlk..", ".......p...kmk..", "........p..kmk..", ".........p.kmlk.", "..........p.kmk.", "...........pkmk.", "............pkk.", "............kk..", "................", "................"),
    "besta": ("....kkkk........", "...kAAsskkk.....", "...kkkkkssSk....", "..p...kaAkSSk...", "...p.kaAk.kSk...", "....kaAk...kSk..", "....kApk...kSk..", "...kmkppp..kSk..", "..kmMk...ppkSk..", ".kmMk......kkk..", "kmMk............", "kMk.............", ".k..............", "................", "................", "................"),
    "facas": ("...kaak.........", "...kask.....k...", "...kask....kak..", "...kask...kak...", "...kask..kask...", "...kask.kassk...", "...kaskkaask....", "...kaskkask.....", "...kaskassk..kkk", "...kosasskkkkaaa", "..kmkooskkaaasss", "..kmmmkaaasssskk", "...kmmosssskkk..", "....kkkkkkk.....", "................", "................"),
    "grimorio": ("................", "..kkkkkkkkkkk...", ".kRRRRRRRRRRdk..", ".kRrrrrrrrrRdPk.", ".kRr..kk..rRdPk.", ".kRr.kook.rRdPk.", ".kRrkoaaokrRdPk.", ".kRrkoaaokrRdPk.", ".kRr.kook.rRdPk.", ".kRr..kk..rRdPk.", ".kRrrrrrrrrRdPk.", ".kRRRRRRRRRRdPk.", ".kddddddddddpPk.", "..kpPpPpPpPpPk..", "...kkkkkkkkkk...", "................"),
    "cajado": ("..........kkk...", ".........kPpPk..", "........kmpQpPk.", "........kMpppMk.", ".........kPPMk..", "........kmkkk...", ".......kmMk.....", "......kmMk......", "......kMk.......", ".....kmk........", "....kmMk........", "....kMk.........", "...kmk..........", "..kmMk..........", "..kMk...........", "...k............"),
    "pedra": ("................", "................", "......kkkk......", "....kkAAsskk....", "...kaAAsssSSk...", "...kAAssssSSk...", "..kaAsssSsSSSk..", "..kAAsssSSSSSk..", "..kAsssssSSSSk..", "..kssSsssSSSSk..", "...kSSSssSSSk...", "....kkSSSSkk....", "......kkkk......", "................"),
    "cobre": ("................", "................", "......kkkk......", "....kkAAsskk....", "...kaOoAssSSk...", "...kAoOsssSSk...", "..kaAsssOosSSk..", "..kAoOssoOSSSk..", "..kAOosssSSOok..", "..kssSsOosSoOk..", "...kSSSoOSSSk...", "....kkSSSSkk....", "......kkkk......", "................"),
    "ferro": ("................", "................", "......kkkk......", "....kkMMmmkk....", "...kmaAMmmMMk...", "...kmAaMmMMMk...", "..kmMMMMaAMMMk..", "..kmaAMMAaMMMk..", "..kmAaMMMMMaAk..", "..kMMMMaAMMAak..", "...kMMMAaMMMk...", "....kkMMMMkk....", "......kkkk......", "................"),
    "gosma": ("................", "................", ".......kk.......", "......kwgk......", ".....kwggGk.....", "....kwgggGGk....", "...kwwgggGGGk...", "...kwggggGGvk...", "..kwggGggGGvvk..", "..kggggGGGGvvk..", "..kgGggGGGvvvk..", "..kgggGGGvvvvk..", "...kGGGGvvvvk...", "....kkkkkkkk....", "................", "................"),
    "cogumelo": ("................", "....kkkkkk......", "..kkrrrRRRkk....", ".krrppRRRRRdk...", ".krrppRRppRdk...", "krrRRRRRppRddk..", "kRRRRRRRRRRddk..", "kRppRRRRRRdddk..", ".kddddddddddk...", "..kkkpppPkkk....", "....kppPPk......", "....kppPPk......", "....kpppPPk.....", "...kppppPPk.....", "....kkkkkk......", "................"),
}


ICONES["grimorio_agua"] = ICONES["grimorio"]
ICONES["barra_cobre"] = ("................", "................", "................", "................", "......kkkkkkkk..", "....kkaaaaaookk.", "..kaaaooooookMk.", "..kaaooooookkmMk", "..kaooooookkmmMk", ".kkkkkkkkkkmmMMk", ".kaOOOOOOOkmMMk.", ".kOOOOOOOOkmMk..", ".kOOmmmmOOkMk...", ".kOOOOOOMMkk....", ".kkkkkkkkkk.....", "................")
ICONES["barra_ferro"] = ICONES["barra_cobre"]; ICONES["espada_ferro"] = ICONES["espada"]
ICONES["escudo_ferro"] = ("....kkkkkkk.....", "..kkAAAAAAAkk...", ".kAaassSssssAk..", ".kAasssSsssSSk..", "kAassssSssssSSk.", "kAasskkkkkssSSk.", "kAasskaoOkssSSk.", "kASSSkoOmkSSSSk.", "kAssskkkkkssSSk.", "kAsssssSssssSSk.", "kAsssssSssssSSk.", ".kAssssSsssSSk..", ".kSAsssSssSSSk..", "..kkSSSSSSSkk...", "....kkkkkkk.....", "................")
# letras que mudam de cor em um ícone
TROCAS = {"cobre": {"A": "#d08a5c", "s": "#a5633f", "S": "#6f4034", "a": "#ffd8a8", "o": "#f2a45e", "O": "#d8743c"}, "ferro": {"m": "#7f8da0", "M": "#4d5870", "a": "#f1f4ee", "A": "#c3cfd2"}, "barra_cobre": {"a": "#ffd8a8", "o": "#e8935a", "O": "#c46a3c", "m": "#a04e32", "M": "#74342a"}, "barra_ferro": {"a": "#f1f4ee", "o": "#b9c4ca", "O": "#8c9ca8", "m": "#6a7888", "M": "#4a5468"}, "espada_ferro": {"a": "#ffffff", "A": "#dfe9ee", "s": "#9fb4c8", "o": "#6fa0c8", "O": "#3f6a9a", "m": "#4a4a6a", "M": "#2f2f4a"},
          "cajado": {"p": "#cf97ff", "P": "#9353ea", "Q": "#ffffff"}, "grimorio_agua": {"R": "#2f6fb0", "r": "#5aa6d8", "d": "#1f4478", "o": "#43c3f0", "a": "#dcfaff"}}

# aviso de fraqueza ou resistência: o elemento e uma seta dupla, para cima ou para baixo
SINAIS = {"fogo": ("...k...", "..kyk..", "..kyok.", ".kyook.", "kyowok.", "kowwok.", ".kooo k".replace(" ", ""), "..kkk.."), "agua": ("...k...", "..kak..", "..kak..", ".kabbk.", "kabbbk.", "kabbbk.", ".kbbk..", "..kk..."),
          "magia": ("...k...", "..kpk..", ".kkpkk.", "kpppppk", ".kkpkk.", "..kpk..", "...k...", "......."), "fisico": (".....kk", "....ksk", "k..ksk.", "kkksk..", ".kok...", "kokkk..", "kk..k..", ".......")}
CORES_SINAL = {"k": "#1a1626", "y": "#ffcf74", "o": "#ea4630", "w": "#fff7e0", "a": "#dcfaff", "b": "#43c3f0", "p": "#cf97ff", "s": "#dfe6e2"}
SETA = ("...k...", "..kxk..", ".kxkxk.", "kxkkkxk", ".kkxkk.", ".kxkxk.", "kxk.kxk", ".k...k.")


def sinal(elemento, fraco):
    im = Image.new("RGBA", (18, 10), (0, 0, 0, 0)); seta = SETA if fraco else SETA[::-1]
    for y in range(8):
        for x, z in enumerate(SINAIS[elemento][y]):
            if z in CORES_SINAL:
                im.putpixel((x + 1, y + 1), c(CORES_SINAL[z]))
        for x, z in enumerate(seta[y]):
            if z != ".":
                im.putpixel((x + 10, y + 1), c("#1a1626" if z == "k" else "#ffb03a" if fraco else "#8fa3b8"))
    return im


def icone(nome):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, l in enumerate(ICONES[nome]):
        for x, k in enumerate(l):
            if k != ".":
                im.putpixel((x, y), c(TROCAS.get(nome, {}).get(k, CORES[k])))
    return im


def exportar(monstros, icones):
    os.makedirs(monstros, exist_ok=True); folha_slime().save(f"{monstros}/slime.png"); folha_fungo().save(f"{monstros}/fungo.png"); e_ = esporos(); [e_.crop((i * 96, 0, i * 96 + 96, 72)).save(f"{monstros}/esporos_{i}.png") for i in range(6)]
    Image.new("RGBA", (22, 4), c("#1a1626")).save(f"{monstros}/barra.png"); f_ = Image.new("RGBA", (20, 2), c("#d8483f")); f_.paste(c("#f08a6a"), (0, 0, 20, 1)); f_.save(f"{monstros}/barra_cheia.png")
    for e in SINAIS:
        sinal(e, True).save(f"{monstros}/sinal_{e}_fraco.png"); sinal(e, False).save(f"{monstros}/sinal_{e}_resiste.png")
    import feiticos                                                    # os livros e o cajado têm ícone próprio
    for n in ICONES:
        (feiticos.icone(n) if n in feiticos.ICONES else icone(n)).save(f"{icones}/icone_{n}.png")


if __name__ == "__main__":
    s = Image.new("RGBA", (580, 240), (92, 104, 110, 255)); s.alpha_composite(folha_slime(), (0, 0)); s.alpha_composite(folha_fungo(), (290, 0))
    for i, n in enumerate(ICONES):
        s.alpha_composite(icone(n), (10 + i * 20, 200))
    for i, n in enumerate(SINAIS):
        s.alpha_composite(sinal(n, True), (400 + i * 24, 196)); s.alpha_composite(sinal(n, False), (400 + i * 24, 212))
    s.resize((s.width * 2, s.height * 2), 0).convert("RGB").save(sys.argv[1] + "/monstros.png")
