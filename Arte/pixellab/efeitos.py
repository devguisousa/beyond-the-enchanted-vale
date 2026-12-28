"""Efeitos de golpe e magia feitos na oficina de efeitos do PixelLab, recortados para o jogo.

Os originais ficam em original/efeitos. Os cortes foram desenhados para leste e sudeste: as outras
direções saem por giros exatos de 90 graus e espelho, sem redesenhar nenhum pixel.
"""
import json
import os
import sys
from PIL import Image

sys.dont_write_bytecode = True
import magia  # noqa: E402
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


# cores das magias, da mais escura à mais clara: arcana (a original), fogo e água
ARCANA = ("#160a33", "#3d1478", "#7f2ee6", "#c45cff", "#ff8ae6", "#ffdcf6", "#ffffff")
BRASA = ("#2b0a22", "#6a0f36", "#b51d3c", "#ea4630", "#ff8b3a", "#ffcf74", "#fff7e0")
VERDE, ACO = ("#12302a", "#2c6a50", "#6cc088", "#c4f4b8", "#ffffff"), ("#1c2438", "#5c6a7e", "#9fb0bc", "#dfe8ea", "#ffffff")
TINTAS = {"fogo": BRASA, "agua": ("#071633", "#0d3b78", "#1f7fd0", "#43c3f0", "#8fe8ff", "#dcfaff", "#ffffff"), "magia": ARCANA}


def tingir(L, de, para):
    """Troca uma escala de cores por outra, degrau por degrau, sem mexer no desenho."""
    de, para = [b.c(k)[:3] for k in de], [b.c(k)[:3] for k in para]; memo = {}; o = []
    for q in L:
        q = q.copy(); px = q.load()
        for y in range(q.height):
            for x in range(q.width):
                r, g, z, a = px[x, y]
                if a:
                    if (r, g, z) not in memo:
                        memo[r, g, z] = para[min(range(len(de)), key=lambda i: sum((u - v) ** 2 for u, v in zip((r, g, z), de[i])))]
                    px[x, y] = memo[r, g, z] + (a,)
        o.append(q)
    return o


def marcas():
    """O que cada feitiço deixa no chão: acende, esfria e se desfaz. A grande e a pequena de cada tipo, sem os quadros vazios do fim."""
    import grao
    o = {}
    for nome, arquivo in (("marca_fisico", "rachadura"), ("marca_magia", "marca_magia"), ("marca_fogo", "marca_fogo"), ("marca_agua", "marca_agua")):
        for n, a, w, h in ((nome, arquivo, 136, 88), (nome.replace("marca", "marquinha"), {"rachadura": "rachadurinha"}.get(arquivo, arquivo.replace("marca", "marquinha")), 72, 48)):
            L = recorte(a, 80, 56, w, h)
            if nome != "marca_fisico":                                     # o que a magia deixa tem o acabamento dela
                L = grao.assentar(L, vidro=True)
            while not L[-1].getbbox():
                L.pop()
            if nome == "marca_fogo":                                       # a brasa do chão acompanha o fogo de fluidos.py
                troca = dict(zip((b.c(k)[:3] for k in BRASA), (b.c(k)[:3] for k in ("#2a0a06", "#5c1408", "#94260a", "#d9500e", "#fd9722", "#ffd060", "#fffdf0"))))
                for q in L:
                    q.putdata([troca.get(p[:3], p[:3]) + (p[3],) for p in q.getdata()])
            o[n] = L
    return o


def efeitos():
    """Nome -> lista de quadros. Os golpes têm uma lista por direção, em sequência."""
    corte = [recorte("espada", x, 88, 176)[:-1] for x in (88, 264)]; final = [recorte("espada", x, 264, 176) for x in (88, 264)]; o = {}
    for nome, L in (("corte", por_direcao(*corte, 1)), ("volta", por_direcao(*corte, -1)), ("final", por_direcao(*final, 0))):
        o[nome] = [q for d in L for q in d]
    par = lambda x1, x2, y: (recorte("armas", x1, y, 176)[:-1], recorte("armas", x2, y, 176)[:-1])
    for nome, (e, d), sentido in (("adaga", par(88, 264, 88), 0), ("lanca", par(440, 616, 88), 0), ("varrida", par(88, 264, 264), 1), ("marreta", par(440, 616, 264), 1), ("disparo", par(88, 264, 440), 0)):
        o[nome] = [q for k in por_direcao(e, d, sentido) for q in k]
    o["disparo"] = tingir(o["disparo"], VERDE, ACO)                    # flecha e virote saem em tom de aço, como as lâminas
    o["preparo"] = quadros("especial_carga"); o["queda"] = quadros("especial_queda")[:20]; o["especial_espada"] = quadros("especial_espada")[1:14]; o["dardo"] = recorte("orbes", 36, 56, 40); o["orbe"] = recorte("orbes", 140, 56, 112); o["impacto"] = esvair(quadros("impacto")[:9], 2, 2); o["circulo"] = quadros("circulo")[1:]
    o["acerto"] = recorte("acertos", 48, 72, 96)[:6]; o["garra"] = recorte("acertos", 148, 72, 144)[:7]; o["tremor"] = recorte("acertos", 312, 72, 160, 144)
    for t in ("agua", "magia"):
        o["acerto_" + t] = tingir(o["acerto"], BRASA, TINTAS[t])
    import nivel; o["nivel_atras"], o["nivel_frente"] = nivel.quadros()
    import carga, feiticos, grao                                       # feiticos usa este módulo: importa só na hora
    o["orbe"], o["circulo"] = grao.assentar(o["orbe"], grao.ORBE), carga.runas_no_circulo(grao.assentar(o["circulo"], grao.ORBE))
    for n, tons in (("acerto_agua", grao.MARE), ("acerto_magia", grao.ARCANO)):
        o[n] = grao.assentar(o[n], tons)
    import ataques
    o.update(feiticos.novos()); o.update(carga.todas()); o.update(marcas()); o.update(ataques.todos())
    import rastros                                                      # as armas no mesmo traço da magia
    o.update({n: [rastros.rasgar(q, n in rastros.RETO) for q in o[n]] for n in rastros.GIRO + rastros.RETO}); return o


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
