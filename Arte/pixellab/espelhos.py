"""Do outro lado do espelho da casa da ponta: água rasa e preta, um círculo de espelhos e o degrau gasto no meio. É onde a Fellen luta.

Também desenha os rostos emprestados e o que cada um diz. FATOS manda na luta: em cada conjunto, a fala certa é a da marca que o jogador tem.
"""
import json
import math
import os
import random
import sys
from PIL import Image, ImageOps

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import moradores  # noqa: E402
import porto as po  # noqa: E402
import registro as rg  # noqa: E402
from ruinas import FERRO, LINHA, PEDRA, VELHO, b, c, contorno, elipse, pt, tela  # noqa: E402

W, H, TAU = 1024, 704, 2 * math.pi
CENTRO, RAIO = (512, 372), (424, 262)
# o canto de cima de cada olho no quadro parado, de frente. A armação é a mesma para todos
OLHOS = ((36, 26), (41, 26))

CHAO = [c(x) for x in ("#24465a", "#1a3547", "#122735", "#0c1b27", "#07111a", "#040a10")]

# quem: [(marca, fala)] quando a verdade depende da escolha; (None, certa, errada) quando todo mundo viveu o mesmo
FATOS = {
    "garrick": [[("Escolha:marmita=minha", "Você ficou com a marmita grande."), ("Escolha:marmita=troca", "Você trocou a marmita comigo."), ("Escolha:marmita=meio", "Você dividiu a marmita no meio.")],
                [("Escolha:orgulho=falar", "Você me mandou falar com o Rowan."), ("Escolha:orgulho=balde", "Você pendurou o balde no gancho."), ("Escolha:orgulho=primeira", "Você perguntou da minha primeira peça.")]],
    "morgana": [[("Escolha:preco=cerca", "Você consertou o meu cercado."), ("Escolha:preco=mata", "Você me trouxe os chapéus-de-lua."), ("Escolha:preco=pressa", "Você saiu me devendo.")],
                [("Escolha:segredo=pai", "Você me contou do seu pai."), ("Escolha:segredo=lina", "Você me contou da janela da Lina."), ("Escolha:segredo=vinda", "Você me contou por que veio.")]],
    "marina": [[("Escolha:contava=sim", "Você disse que contava."), ("Escolha:contava=depende", "Você disse que dependia."), ("Escolha:contava=fez", "Você perguntou se eu fiz.")], [("", "O chá tinha sal."), ("!", "O chá estava doce.")]],
    "otavio": [[("Escolha:raiva=duas", "Você disse que eram duas raivas."), ("Escolha:raiva=hoje", "Você disse que ninguém obrigou ela."), ("Escolha:raiva=irmao", "Você me cobrou do meu irmão.")], [("", "A chave estava no meu bolso."), ("!", "A chave estava no barco.")]],
    "cecilia": [[("", "Vinte e dois anos guardando pão pra Rosa."), ("!", "Dez anos guardando pão pra Dalva.")], [("", "O meu bilhete falava do pão."), ("!", "O meu bilhete falava do poço.")]],
}
# o que ela repete do que ouviu no porto
ISCA = {"verdade": "O seu pai cortava o sete no meio.", "mentira": "O seu avô tocava sanfona pra mim."}
AVISOS = {"comeco": "FICA. TODO MUNDO QUE VOCÊ GOSTA ESTÁ AQUI.", "volta": "VOCÊ VOLTOU. NINGUÉM VOLTA.", "escuta": "NÃO OLHA A CARA. ESCUTA.", "errou": "ELA ERROU. E VOCÊ TAMBÉM.", "certo": "É VOCÊ.", "nome": "QUAL ERA O MEU?"}


def fundo():
    im = Image.new("RGBA", (W, H), c("#030508")); px = im.load(); n, n2 = b.ruido(1701, 30), b.ruido(1702, 6); cx, cy = CENTRO
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - cx) / RAIO[0], (y - cy) / RAIO[1])
            if d > 1.12: continue
            onda = math.sin(d * 46 + 2.2 * n(x, y)) * (1 - d * .5); k = 1.1 + d * 3.7 - onda * .42 + (n(x, y * 1.6) - .5) * 1.7 + (n2(x * .6, y * 2) - .5) * .8
            px[x, y] = CHAO[max(0, min(5, int(k)))]
            if onda > .86 and n2(x * .4, y * 2.4) > .60 and d < .94: px[x, y] = c("#3f7a88") if d < .5 else c("#2a5666")
    return im


def moldura(k):
    """Espelhos altos, cada um de um jeito, todos de frente. Dentro, uma silhueta parada. 74x118."""
    im = tela(80, 124); t = tela(80, 124); r = random.Random(1710 + k); reto = k % 2
    f = (lambda x, y: max(abs(x - 40) / 30, abs(y - 60) / 52)) if reto else (lambda x, y: math.hypot((x - 40) / 31, (y - 60) / 54))
    for y in range(4, 120):
        for x in range(4, 76):
            d = f(x, y)
            if d < 1: pt(t, x, y, VELHO[0 if x + y < 74 else 1 if x + y < 116 else 2] if d > .84 else po.AGUA[4] if (x - y * .4) % 31 > 5 else po.AGUA[3])
    im.alpha_composite(contorno(t))
    for y in range(44, 108):                                            # a silhueta: alguém que você quase reconhece
        mw = 6 if y < 56 else 4 if y < 60 else min(13, 5 + (y - 60) * .7)
        for x in range(int(40 - mw), int(40 + mw) + 1):
            if f(x, y) < .82: pt(im, x, y, c("#0a141c"))
    if k in (1, 4):                                                     # dois estão rachados
        x, y = 40, 60
        for i in range(34): pt(im, x, y, po.AGUA[1]); x += r.choice((-1, 0, 1, 1)); y += r.choice((0, 1, 1))
    return im


def degrau():
    """A pedra da porta dela, sozinha no meio do nada, funda de um lado. 96x34."""
    im = tela(96, 36); t = tela(96, 36)
    for x in range(8, 88):
        d = 7 * math.exp(-((x - 42) / 13) ** 2)
        for y in range(int(6 + d), 30): pt(t, x, y, PEDRA[0 if y < 9 + d else 1 if y < 20 else 2])
    im.alpha_composite(contorno(t)); return im


def copia(nome):
    """O rosto emprestado: a pessoa inteira, mas sem cor de vivo, com dois buracos no lugar dos olhos e o preto escorrendo deles.

    O verdadeiro é igual: a cara não serve de prova.
    """
    if nome == "morgana": q = Image.open(f"{m.SAIDA}/morgana.png").convert("RGBA").crop((0, 0, 80, 80))
    else: q = moradores.folha(nome).crop((0, 0, 80, 80))
    p = q.load(); topo = next(y for y in range(80) if any(p[x, y][3] for x in range(80))); r = random.Random(len(nome) * 7)
    for y in range(80):
        for x in range(80):
            k = p[x, y]
            if k[3] and sum(k[:3]) > 60:
                v = sum(k[:3]) / 3; pele = k[0] > 150 and k[0] > k[2] + 30 and y < topo + 24; f = .62 if not pele else .80
                p[x, y] = tuple(int(min(255, (u * f + v * (1 - f)) * e)) for u, e in zip(k[:3], (.74, .88, .98) if not pele else (.86, .98, 1.06))) + (255,)
    for lado, (x, y) in enumerate(OLHOS):                                                  # olho fundo, com um ponto de brasa lá dentro
        for a in range(2):
            for b_ in range(3): p[x + a, y + b_] = (8, 6, 14, 255)
        p[x + 1 - lado, y + 1] = (226, 70, 44, 255)
        for t in range(6 - lado * 2):
            if p[x + lado, y + 3 + t][3]: p[x + lado, y + 3 + t] = (8, 6, 14, 255)
    for x in range(20, 60):                                             # a barra da roupa pinga e vira poça
        base = next((y for y in range(79, 20, -1) if p[x, y][3]), None)
        if base and r.random() < .16:
            for t in range(1, r.randrange(3, 6)):
                if base + t < 80: p[x, base + t] = po.AGUA[1 if t < 3 else 0]
    return q


def respingo(q):
    """A cópia desmancha: coluna de água que sobe e cai. 72x80."""
    im = tela(72, 80); r = random.Random(1730); g = q / 5
    for i in range(46):
        a, v = r.uniform(-1.1, 1.1), r.uniform(26, 62); x, y = 36 + math.sin(a) * v * g * 1.1, 70 - v * g * 1.5 + 74 * g * g * (.6 + r.random() * .5); s = max(1, int(5 * (1 - g) * r.uniform(.6, 1.2)))
        if y < 76: b.ret(im, int(x), int(y), s, s + 1, po.AGUA[r.choice((0, 1, 1, 2))])
    elipse(im, 36, 72, 10 + 22 * g, 3 + 4 * g, lambda i, j, e: po.AGUA[0] if .72 < e < 1 else None if q > 2 else po.AGUA[2]); return im


def lanca(q):
    """A água avisa em círculo (0 e 1) e sobe em ponta (2 a 4). 96x104."""
    im = tela(96, 104)
    if q < 2: elipse(im, 48, 82, 40, 18, lambda i, j, e: po.AGUA[0] if e > .90 else po.AGUA[1] if .62 < e < .70 and q else (po.AGUA[2][:3] + (120,))); return im
    alto = (0, 0, 46, 74, 30)[q]
    for dx, h, w in ((0, 1, 11), (-20, .62, 7), (21, .58, 7), (-9, .8, 7), (11, .76, 7)):
        for y in range(int(alto * h)):
            mw = w * (1 - y / (alto * h)) ** .8
            for x in range(int(-mw), int(mw) + 1): pt(im, 48 + dx + x, 84 - y, po.AGUA[0 if x < -mw * .4 else 1 if x < mw * .3 else 2])
    elipse(im, 48, 84, 36, 9, lambda i, j, e: po.AGUA[0] if e > .8 else po.AGUA[1] if e > .5 else None); return im


FITA = [c(x) for x in ("#1a0f1c", "#120a14", "#5a1a20", "#a83028")]


def tira(texto):
    """O que o rosto diz: letra de osso em uma faixa escura e estreita, com um fio vermelho. Papel claro tapava a cena e não era dela."""
    import textwrap
    linhas = textwrap.wrap(texto, max(14, len(texto) // 2 + 3)) if len(texto) > 19 else [texto]; q = rg.jd.frase("\n".join(linhas), False); w, h = q.width + 14, q.height + 4; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); n = b.ruido(len(texto) + 1490, 7); px, t = im.load(), q.load()
    for y in range(h):
        for x in range(w):
            u = min(x, w - 1 - x) - 5 * n(x * .3, y); e = min(y, h - 1 - y) - 1.6 * n(x * .5, 9)
            if u > 0 and e > 0: px[x, y] = FITA[0 if n(x, y) < .6 else 1][:3] + (232 if u > 6 else 190,)
            if u > 3 and 0 < e <= 1: px[x, y] = FITA[3 if n(x * .4, 3) > .5 else 2]
    for y in range(q.height):
        for x in range(q.width):
            k = t[x, y]
            if k[3] > 200 and sum(k[:3]) < 300: px[x + 7, y + 2] = (240, 230, 208, 255)
    return im


def vigia():
    """Ela, enorme, no escuro atrás dos espelhos, de asas abertas. Só a beira das asas pega luz, e os olhos. 520x300."""
    import monstro_fellen as mf
    g = mf.fellen(mf.muda(mf.BASE, dy=-5, alto=1, me=(66, 50), md=(134, 50), garra=1, olho=0, solto=.7)).crop((0, 0, 200, 138)); W_, H_ = 520, 359; a = g.getchannel("A").resize((W_, H_), Image.LANCZOS); cor = g.convert("RGB").resize((W_, H_), Image.LANCZOS).load(); al = a.load(); dentro = lambda x, y: 0 <= x < W_ and 0 <= y < H_ and al[x, y] > 128
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); px = im.load(); n = b.ruido(1761, 14); P = [c(x) for x in ("#7a1c22", "#430f18", "#260a12", "#14070e", "#0b0509")]
    for y in range(H_):
        for x in range(W_):
            if not dentro(x, y): continue
            k = cor[x, y]; pele = k[0] > k[1] * 1.7 and k[0] > 70; some = max(0, (y - 215) / 120)                       # embaixo, ela se desfaz no escuro
            if n(x, y) < some * 1.25: continue
            beira = not dentro(x, y - 2) or not dentro(x - 2, y - 1)
            px[x, y] = P[0] if beira and some < .3 else (P[2] if n(x * .6, y * .6) > .5 else P[3]) if pele else P[4] if not beira else P[1]
    cx, cy = int(100 * 2.6), int(42 * 2.6)
    for lado in (-1, 1):                                                # os olhos: a única coisa acesa
        for u in range(9):
            for v in range(4):
                if (u - 4) ** 2 / 20 + (v - 1.5) ** 2 / 4 < 1: px[cx + lado * (6 + u), cy + v - (u // 3)] = c("#ffd890") if 2 < u < 6 and v == 1 else c("#ff5a34") if 1 < u < 7 else c("#8e1a18")
    return im


def falas():
    """Uma tira de papel por frase, e a tabela que diz qual vale."""
    tiras, tabela = {}, []
    for quem, grupos in FATOS.items():
        for g, grupo in enumerate(grupos):
            for i, (marca, texto) in enumerate(grupo): n = f"fala_{quem}_{g}_{i}"; tiras[n] = tira(texto); tabela.append({"who": quem, "group": f"{quem}{g}", "mark": marca, "line": n})
    for k, texto in ISCA.items(): tiras[f"isca_{k}"] = tira(texto)
    for k, texto in AVISOS.items(): tiras[f"luta_{k}"] = rg.aviso(texto)
    return tiras, tabela


def reflexo():
    """O que a água mostra embaixo do herói: ela, de ponta-cabeça, em fiapos que tremem. O pivô fica em cima."""
    v = ImageOps.flip(vigia().crop((0, 0, 520, 250)).resize((270, 130), Image.LANCZOS)); p = v.load(); im = Image.new("RGBA", v.size, (0, 0, 0, 0)); q = im.load(); n = b.ruido(1771, 5)
    for y in range(v.height):
        d = int(round(2.4 * math.sin(y / 3.1) * (.4 + y / v.height)))
        for x in range(v.width):
            if 0 <= x - d < v.width and p[x - d, y][3] > 128 and n(x * .22, y * 1.7) < .80:
                k = p[x - d, y]; q[x, y] = (min(255, int(k[0] * 1.35)), int(k[1] * 1.2), int(k[2] * 1.3 + 6), 255)
    for lado in (-1, 1):                                                # os olhos passam pela água sem tremer
        for u in range(5): q[135 + lado * (3 + u), 73 + u // 3] = c("#ffd890") if u in (1, 2) else c("#ff5a34")
    return im


ESPELHOS = [(i, int(CENTRO[0] + RAIO[0] * .78 * math.cos(a)), int(CENTRO[1] + RAIO[1] * .70 * math.sin(a))) for i, a in enumerate(math.radians(g) for g in (200, 232, 258, 282, 308, 340))]


def exportar(pasta, dados):
    os.makedirs(pasta, exist_ok=True); fundo().save(f"{pasta}/espelhos_fundo.png"); degrau().save(f"{pasta}/degrau.png"); vigia().save(f"{pasta}/vigia.png"); reflexo().save(f"{pasta}/vigia_reflexo.png"); [moldura(k).save(f"{pasta}/moldura{k}.png") for k in range(6)]; [respingo(q).save(f"{pasta}/respingo_{q}.png") for q in range(6)]; [lanca(q).save(f"{pasta}/lanca_{q}.png") for q in range(5)]; [copia(n).save(f"{pasta}/copia_{n}.png") for n in FATOS]
    tiras, tabela = falas(); [q.save(f"{pasta}/{n}.png") for n, q in tiras.items()]; cel = 16; cx, cy = CENTRO
    from regioes import Regiao
    fora = [[math.hypot((i * cel + 8 - cx) / RAIO[0], (j * cel + 8 - cy) / RAIO[1]) > .93 for i in range(W // cel)] for j in range(H // cel)]; solidos = [dict(zip(("x", "y", "width", "height"), k)) for k in Regiao.juntar(fora, cel)]; lista = lambda q: [{"name": n, "x": x, "baseY": y} for n, x, y in q]
    json.dump({"name": "espelhos", "width": W, "height": H, "solids": solidos, "objects": lista([("degrau", cx, cy + 14)] + [(f"moldura{i}", x, y + 20) for i, x, y in ESPELHOS]), "marks": lista([("entrada", cx, cy + 190), ("centro", cx, cy), ("fellen", cx, cy - 110)]), "facts": tabela}, open(dados, "w"), ensure_ascii=False)


def previa(pasta, saida):
    im = Image.open(f"{pasta}/espelhos_fundo.png"); poe = lambda n, x, y: (lambda q: im.alpha_composite(q, (int(x - q.width / 2), int(y - q.height + 6))))(Image.open(f"{pasta}/{n}.png").convert("RGBA"))
    for i, x, y in ESPELHOS: poe(f"moldura{i}", x, y + 20)
    poe("degrau", CENTRO[0], CENTRO[1] + 14)
    for (n, fala), (dx, dy) in zip((("garrick", "fala_garrick_0_2"), ("morgana", "fala_morgana_0_0"), ("marina", "fala_marina_1_1"), ("otavio", "isca_verdade"), ("cecilia", "fala_cecilia_0_0")), ((-190, -40), (0, -104), (190, -40), (-150, 110), (150, 110))): poe(f"copia_{n}", CENTRO[0] + dx, CENTRO[1] + dy); poe(fala, CENTRO[0] + dx, CENTRO[1] + dy - 62)
    im.alpha_composite(Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA").crop((14, 10, 66, 70)), (486, 380)); im.convert("RGB").save(saida)


if __name__ == "__main__":
    exportar(sys.argv[1], sys.argv[2]); previa(sys.argv[1], sys.argv[3])
