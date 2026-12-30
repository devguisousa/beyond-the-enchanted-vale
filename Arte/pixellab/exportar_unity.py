"""Leva a arte aprovada para o projeto da Unity (Jogo/Assets/_Project/Art).

Além das imagens, grava a disposição do mapa em JSON, lida pelo
construtor de cena do editor.
"""
import json
import os
import shutil
import sys
from PIL import Image

sys.dont_write_bytecode = True
import montar as m  # noqa: E402
import agua  # noqa: E402
import capela  # noqa: E402
import serraria  # noqa: E402
import casas_de_cura  # noqa: E402
import carvoaria  # noqa: E402
import ferraria  # noqa: E402
import clinica  # noqa: E402
import lago_casas  # noqa: E402
import porto  # noqa: E402
import espelhos  # noqa: E402
import jardins  # noqa: E402
import registro  # noqa: E402
import arquivo  # noqa: E402
import caverna  # noqa: E402
import combate  # noqa: E402
import criaturas  # noqa: E402
import efeitos  # noqa: E402
import evolucao  # noqa: E402
import acoes  # noqa: E402
import gestos  # noqa: E402
import golpes  # noqa: E402
import heroina  # noqa: E402
import horta  # noqa: E402
import interface  # noqa: E402
import interior  # noqa: E402
import lina  # noqa: E402
import mapa  # noqa: E402
import personalizar  # noqa: E402
import mapa_mundo  # noqa: E402
import moradores  # noqa: E402
import pecas  # noqa: E402
import regioes  # noqa: E402
import rosto  # noqa: E402
import salas  # noqa: E402
import tela_inicial  # noqa: E402
import vegetacao  # noqa: E402
import vila_casas as vila  # noqa: E402
import vila_mapa  # noqa: E402
import vida_gruta  # noqa: E402
import vida_vale  # noqa: E402

PROJ = os.path.join(m.AQUI, "..", "..", "Jogo", "Assets", "_Project")
ART = os.path.join(PROJ, "Art")
OBJETOS = ("casa", "arvore1", "arvore2", "muro", "cerca", "barril", "toco", "lampiao")
SEM_SOMBRA = ("flores1", "flores2", "flores3")
JANELA = (38, 136, 72, 156)          # vidros da casa, acima das flores (no recorte da casa)


def pasta(*p):
    d = os.path.join(ART, *p)
    os.makedirs(d, exist_ok=True)
    return d


def sombra(w, nome):
    """Sombra em massa única, com borda irregular, separada do objeto."""
    if nome.startswith("arvore"):
        rx, ry = w * .42, 15
    elif nome == "casa" or nome in vila.PREDIOS:
        rx, ry = w * .55, 14
    else:
        rx, ry = w * .5 + 3, 5 if w < 60 else 6
    im = Image.new("RGBA", (int(rx) * 2 + 8, int(ry) * 2 + 6), (0, 0, 0, 0))
    n = m.base.ruido(int(w) + 7, 5)
    cx, cy = im.width / 2, im.height / 2
    for y in range(im.height):
        for x in range(im.width):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + (n(x, y) - .5) * .35 < 1:
                im.putpixel((x, y), (12, 44, 44, 118))
    return im


def janela_acesa(casa):
    """Só os vidros, em cor de luz: aparece à noite por cima da casa."""
    o = Image.new("RGBA", casa.size, (0, 0, 0, 0))
    x0, y0, x1, y1 = JANELA
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = casa.getpixel((x, y))
            if a and b > r + 14 and b >= g - 4:
                k = min(1, (r + g + b) / 380)
                o.putpixel((x, y), (255, int(150 + 60 * k), int(60 + 60 * k), 255))
    return o


LETRAS = {"E": ("######", "##....", "##....", "#####.", "##....", "##....", "######")}


def tecla(letra):
    """Ícone de tecla de 16x16 px (medidas pares: com ímpar, o centro cai no meio de um pixel), mostrado sobre quem pode conversar."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    m.base.ret(im, 1, 0, 14, 16, (28, 44, 70, 255)); m.base.ret(im, 0, 1, 16, 14, (28, 44, 70, 255))
    m.base.ret(im, 1, 1, 14, 12, (244, 234, 210, 255)); m.base.ret(im, 1, 13, 14, 2, (174, 146, 110, 255))
    for j, l in enumerate(LETRAS[letra]):
        for i, c in enumerate(l):
            if c == "#":
                im.putpixel((5 + i, 3 + j), (28, 44, 70, 255))
    return im


def disposicoes():
    """Onde fica cada coisa no vale, no vilarejo e nas regiões, em JSON, para o construtor da cena."""
    # grade do chão: 0 a 15 = tile da folha; 16 = grama lisa; 17 = grama com tufos espelhada
    indice, T, aldeia = regioes.indice(), mapa.T, pasta("Environments", "Village"); aguas, caixas = vila_mapa.aguas()

    def disposicao(mod, dados):
        tiles = [16 if v == "liso" else 17 if v == "espelhado" else indice[k] for l in dados["linhas"] for k, v in l]
        return {"width": mod.COLUNAS * T, "height": mod.LINHAS * T, "tile": T, "columns": mod.COLUNAS, "rows": mod.LINHAS, "fullGrass": indice[(True,) * 4], "tiles": tiles,
                "objects": [{"name": n, "x": round(x * T), "baseY": round(y * T)} for n, x, y in dados["objetos"]]}

    mapa_vale = mapa.cena()
    ed = os.path.join(PROJ, "Editor", "ValleyRoad")
    os.makedirs(ed, exist_ok=True)
    json.dump(disposicao(mapa, mapa_vale), open(f"{ed}/valley_road_layout.json", "w"))
    aldeia_mapa = disposicao(vila_mapa, vila_mapa.cena())
    aldeia_mapa["buildings"] = [{"name": n, "wall": w, "door": d, "window": j or 0, "hasWindow": j is not None, "hasSmoke": f is not None, "smokeX": f[0] if f else 0, "smokeY": f[1] if f else 0,
                                 "height": Image.open(f"{aldeia}/{n}.png").height} for n, (w, d, j, f) in vila.DADOS.items()]
    aldeia_mapa["objects"] = [o for o in aldeia_mapa["objects"] if o["name"] != "lago"]
    aldeia_mapa["water"] = [{"art": n, "x": x, "y": y, "frames": len(q)} for n, q, x, y in aguas]
    aldeia_mapa["waterSolids"] = [{"x": x, "y": y, "width": w, "height": h} for x, y, w, h in caixas]
    json.dump(aldeia_mapa, open(f"{ed}/village_layout.json", "w")); regioes.arte(pasta("Environments", "Regions")); regioes.exportar(ed, pasta("Environments", "Regions")); return ed


def main():
    heroina.folha().save(f"{m.SAIDA}/heroina.png")
    # os arquivos em png/ guardam os olhos originais, que servem de guia; os do jogo saem pintados e com as partes marcadas
    guia = Image.open(f"{m.SAIDA}/heroi.png").convert("RGBA"); personalizar.exportar(pasta("Characters", "Hero"), pasta("UI"), pasta("Characters", "Hero"))
    for arma in ("flecha", "virote", "faca"):
        for k in range(16):
            golpes.projetil(arma, k).save(f"{pasta('Characters', 'Hero')}/{arma}_{k:02}.png")
    lina.folha().save(f"{m.SAIDA}/lina.png")
    shutil.copy(f"{m.SAIDA}/lina.png", pasta("Characters", "Lina"))
    rosto.piscar(Image.open(f"{m.SAIDA}/lina.png"), guia, len(lina.FILEIRAS)).save(f"{pasta('Characters', 'Lina')}/lina_piscar.png")
    sombra(14, "lina").save(f"{pasta('Characters', 'Lina')}/lina_sombra.png")
    Image.open(f"{m.SAIDA}/lina.png").crop((25, 25, 53, 53)).save(f"{pasta('Characters', 'Lina')}/lina_rosto.png")
    interior.exportar(f"{m.SAIDA}/interior")
    interior.exportar(pasta("Environments", "FamilyHouseInterior"))
    sombra(20, "heroi").save(f"{pasta('Characters', 'Hero')}/heroi_sombra.png")
    mor = pasta("Characters", "Morgana")
    shutil.copy(f"{m.SAIDA}/morgana.png", mor)
    sombra(18, "morgana").save(f"{mor}/morgana_sombra.png")
    # rosto provisório para o diálogo: recorte do próprio sprite, até existir um retrato
    Image.open(f"{m.SAIDA}/morgana.png").convert("RGBA").crop((26, 15, 54, 43)).save(f"{mor}/morgana_rosto.png")
    tecla("E").save(f"{pasta('UI')}/tecla_e.png")
    for n in moradores.QUEM:
        x, y = 26, {"cecilia": 11, "bento": 12, "sebastiao": 13, "rowan": 20, "livia": 21, "nyra": 20, "caio": 21, "clara": 24, "miguel": 22, "wren": 24, "tomas": 25}.get(n, 15)
        f, d = moradores.folha(n), pasta("Characters", n.capitalize())
        f.save(f"{m.SAIDA}/{n}.png"); f.save(f"{d}/{n}.png"); f.crop((x, y, x + 28, y + 28)).save(f"{d}/{n}_rosto.png")
        sombra(20, n).save(f"{d}/{n}_sombra.png")
        if n in gestos.GESTOS:                                          # o viajante não gesticula
            gestos.folha(n).save(f"{d}/{n}_gestos.png")
        if n in moradores.IRIS:
            moradores.piscar(n).save(f"{d}/{n}_piscar.png")
    interface.exportar(pasta("UI", "Frames"))
    for cheio in (True, False):
        gestos.coracao(cheio).save(f"{pasta('UI')}/coracao_{'cheio' if cheio else 'vazio'}.png")
    for n in gestos.BALOES:
        gestos.balao(n).save(f"{pasta('UI', 'Emotes')}/{n}.png")
    combate.exportar(pasta("Characters", "Monsters"), pasta("Farming"))
    for n in criaturas.FOLHAS:
        criaturas.grade(criaturas.com_dor(n)).save(f"{pasta('Characters', 'Monsters')}/{n}.png")
    folhas = [{"name": n, "width": w, "height": h, "feet": pes, "stride": criaturas.PASSADA.get(n, 32), "motions": [{"name": k, "first": a, "count": q} for k, (a, q) in criaturas.QUADROS[n].items()]} for n, (w, h, pes) in criaturas.CELULAS.items()]
    json.dump({"monsters": folhas}, open(f"{PROJ}/Editor/ValleyRoad/monster_sheets.json", "w"), indent=1)
    efeitos.exportar(pasta("Effects")); evolucao.exportar(pasta("Farming"), pasta("Characters", "Monsters"), pasta("UI", "Frames"))
    for n, w in (("slime", 24), ("fungo", 22), ("troll", 62), ("enraizado", 54), ("fantasma", 26), ("lobisomem", 48), ("afogado", 30), ("sineiro", 44), ("galhos", 60), ("zeladora", 40), ("metrius", 42), ("fellen", 74), ("dhormyn", 96), ("fyxes", 50), ("aluzius", 56), ("borius", 92)):
        sombra(w, n).save(f"{pasta('Characters', 'Monsters')}/{n}_sombra.png")
    aldeia = pasta("Environments", "Village")
    for n, im in (("gruta", caverna.entrada()), ("gruta_tapada", caverna.gruta(True))):
        im.save(f"{aldeia}/{n}.png"); sombra(im.width, "casa").save(f"{aldeia}/{n}_sombra.png")
    vila.exportar(f"{m.SAIDA}/vila"); vila.exportar(aldeia)
    for n in list(vila.PREDIOS) + [k for k in vila.OBJETOS if k not in vila_mapa.CHAO]:
        sombra(100 if n == "balanco" else Image.open(f"{aldeia}/{n}.png").width, "arvore" if n == "balanco" else n).save(f"{aldeia}/{n}_sombra.png")
    amb, chao = pasta("Environments", "Valley"), pasta("Tilesets", "GrassDirt")
    pecas.main()
    horta.exportar(f"{m.SAIDA}/horta")
    horta.exportar(pasta("Farming"))
    for n in OBJETOS + tuple(pecas.PECAS):
        im = Image.open(f"{m.SAIDA}/{n}.png").convert("RGBA")
        im.save(f"{amb}/{n}.png")
        if n not in SEM_SOMBRA:
            sombra(im.width, n).save(f"{amb}/{n}_sombra.png")
        if n == "casa":
            janela_acesa(im).save(f"{amb}/casa_janela_acesa.png")
    vegetacao.exportar(f"{m.SAIDA}/plantas"); vegetacao.exportar(amb)
    for n in vegetacao.FIXAS:
        if n != "cogumelos":
            sombra({"arvore3": 74, "arvore8": 74, "arvore7": 50, "arvore4": 84}.get(n, Image.open(f"{amb}/{n}.png").width), n).save(f"{amb}/{n}_sombra.png")
    agua.ponte(vila_mapa.ponte_comp()).save(f"{aldeia}/ponte.png")
    aguas, caixas = vila_mapa.aguas()
    for n, quadros, _, _ in aguas:
        for k, q in enumerate(quadros):
            q.save(f"{aldeia}/{n}_{k}.png")
    shutil.copy(f"{m.SAIDA}/tileset_grama_terra.png", f"{chao}/grama_terra.png")
    shutil.copy(f"{m.SAIDA}/tile_grama_lisa.png", f"{chao}/grama_lisa.png")
    shutil.copy(f"{m.SAIDA}/manchas_grama.png", f"{chao}/manchas_grama.png")

    ed = disposicoes()
    salas.exportar(pasta("Environments", "Rooms"))
    caverna.exportar(pasta("Environments", "Cave"), f"{ed}/cave_layout.json")
    serraria.exportar(pasta("Environments", "Places", "serraria"), f"{ed}/Places/serraria.json")
    arquivo.exportar(); ferraria.exportar()
    serraria.caderno_do_pai().save(f"{pasta('UI', 'Portraits')}/quadro_pai_0.png"); serraria.manivela().crop((1, 1, 17, 17)).save(f"{pasta('Farming')}/icone_manivela.png")
    registro.exportar(pasta("Environments", "Places", "arquivo"), f"{ed}/Places/arquivo.json")
    espelhos.exportar(pasta("Environments", "Places", "espelhos"), f"{ed}/Places/espelhos.json")
    porto.exportar(pasta("Environments", "Places", "porto"), f"{ed}/Places/porto.json")
    lago_casas.exportar(pasta("Environments", "Places", "lagocasas"), f"{ed}/Places/lagocasas.json")
    clinica.exportar(pasta("Environments", "Places", "clinica"), f"{ed}/Places/clinica.json")
    jardins.exportar(pasta("Environments", "Places", "jardins"), f"{ed}/Places/jardins.json")
    carvoaria.exportar(pasta("Environments", "Places", "carvoaria"), f"{ed}/Places/carvoaria.json")
    casas_de_cura.exportar(pasta("Environments", "Places", "casas"), f"{ed}/Places/casas.json")
    capela.exportar(pasta("Environments", "Places", "capela"), f"{ed}/Places/capela.json")
    json.dump({"rooms": [{"name": n, "width": w, "height": h, "furniture": [{"name": p, "x": x, "baseY": y, "width": a, "depth": d} for p, x, y, a, d in mob]} for n, (w, h, mob) in salas.MOBILIA.items()]}, open(f"{ed}/rooms_layout.json", "w"))
    tela_inicial.exportar(pasta("UI", "Title"))
    mapa_mundo.exportar(pasta("UI", "World"))
    vida_gruta.exportar(pasta("Environments", "Life")); vida_vale.exportar(pasta("Environments", "Life"))
    print("exportado:", sum(len(f) for _, _, f in os.walk(ART)), "imagens")


if __name__ == "__main__":
    main()
