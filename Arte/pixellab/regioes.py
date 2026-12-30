"""As regiões do mundo: clareiras ligadas por trilhas, com mata fechada no resto. Coordenadas em tiles de 32 px, origem no alto à esquerda.

Cada região é uma cena da Unity, carregada só quando o herói entra. Aqui se diz o que há em cada uma; o que cresce em volta é sorteado,
sempre do mesmo jeito. O gerador confere se todo lugar pode ser alcançado a pé.
"""
import colorsys
import json
import math
import os
import random
import sys
from collections import deque
from PIL import Image

sys.dont_write_bytecode = True
import agua  # noqa: E402
import lago  # noqa: E402,F401  (idem, para o Lago Fundo)
import bosque  # noqa: E402,F401  (põe as peças do Bosque na lista de ruinas)
import caverna as cv  # noqa: E402
import mapa  # noqa: E402
import mata  # noqa: E402,F401  (as peças da Mata Calada)
import montar as m  # noqa: E402
import ruinas  # noqa: E402

T = 32
PROJ = os.path.join(m.AQUI, "..", "..", "Jogo", "Assets", "_Project")
VALE, VILA = f"{PROJ}/Art/Environments/Valley", f"{PROJ}/Art/Environments/Village"
ARVORES = ("arvore1", "arvore2", "arvore3", "arvore4", "arvore5", "arvore6", "arvore7", "arvore8")
MOITAS = ("arbusto1", "arbusto2", "arbusto3", "arbusto4", "arbusto5")
PEDRAS = ("pedra1", "pedra2", "pedra3")
ESPINHOS = ("espinheiro1", "espinheiro2", "espinheiro3")
RASTEIRAS = ("capim1", "capim2", "capim3", "samambaia", "flores1", "flores2", "flores3", "flores4")
SOLTAS = ("cogumelos", "toco", "marco1", "marco2", "marco3", "placa", "lampiao", "cerca", "muro", "barril")

# lugares: (x, y, raio x, raio y). trilhas: de, para, meia largura; com "s", é passagem secreta, sem terra no chão
# saidas: para onde, lugar de onde sai, ponto na beira do mapa e lado
REGIOES = {
    "bosque": {
        "nome": "Bosque Dourado", "tam": (128, 88), "sem": 11, "bioma": "outono", "nivel": (3, 6), "mata": (("arvore2", 5), ("arvore1", 4), ("arvore5", 1), ("arvore7", 1)),
        "lugares": {"norte": (96, 18, 7, 4.6), "encruza": (84, 31, 6, 4), "ponte": (91.5, 38.4, 2.2, 3.4), "serraria": (104, 46, 10, 7), "margem": (79, 45.4, 7.5, 3.4), "pomar": (60, 21, 11, 7), "vau": (60, 33, 3, 2.6), "ponto": (61, 48, 6, 4), "nascente": (42.4, 14, 4.4, 4), "quebrada": (44.4, 20.6, 4, 2), "velho": (28, 19, 7, 6), "caca": (16.5, 9, 5, 3.6), "fogueira": (28, 41, 8, 5), "carvoaria": (43, 52, 9.5, 6), "colina": (84, 68, 10, 7), "fundo": (54, 74, 9, 6), "toca": (18, 70, 8, 6), "cedro": (112, 73, 8, 6.4), "segredo1": (116, 22, 4, 3), "segredo2": (8, 32, 4, 3), "segredo3": (70, 82, 4, 2.6)},
        "trilhas": [("norte", "encruza", 1), ("encruza", "ponte", 1), ("ponte", "serraria", 1), ("encruza", "pomar", .9), ("pomar", "vau", .7), ("vau", "ponto", .7), ("ponto", "margem", .6), ("margem", "serraria", .6), ("pomar", "quebrada", .7), ("quebrada", "velho", .7), ("velho", "caca", .5), ("velho", "fogueira", .7), ("fogueira", "carvoaria", .8), ("carvoaria", "ponto", .9), ("ponto", "colina", .8), ("colina", "serraria", .7), ("colina", "fundo", .8), ("fundo", "toca", .8), ("toca", "fogueira", .7), ("fundo", "carvoaria", "s"), ("colina", "cedro", .7), ("norte", "segredo1", "s"), ("velho", "segredo2", "s"), ("fundo", "segredo3", "s")],
        "saidas": [("vale", "norte", (96, 0), "norte"), ("mata", "velho", (22, 0), "norte")],
        # nasce nas pedras do noroeste, passa por baixo do pomar e vai girar a roda da serraria
        "riacho": {"linha": [(42.4, 13.2), (43, 17), (44.6, 21), (47, 26), (51.6, 30.4), (56, 32.6), (60, 33), (65, 33.6), (70, 36.6), (75, 40), (81, 40.6), (87, 38.8), (91.5, 38.4), (96, 37.8), (102, 36.4), (109, 36.6), (115, 39.2), (121, 40), (131, 39)], "meia": .92, "vaus": [(60, 33, 1.9)], "tronco": (44.6, 21.5), "pedras": [(50, 28.6, 1), (72.5, 37.4, 2), (83, 39.6, 1), (113, 37.6, 3)]},
        "objetos": [("norte", "tronco_gigante", 0, -5.5, "bosque_tronco"), ("norte", "tora_assento", -4, -.4), ("norte", "cogumelos", 5.4, -.6), ("norte", "cogumelos", 7.6, .6), ("serraria", "serraria", 0, -2.2, "bosque_serraria"), ("serraria", "roda_agua", 6.6, -7.6), ("serraria", "toras", -5, .6), ("serraria", "toras", 5.6, 1.2), ("serraria", "toras", -4, 3.4), ("serraria", "carroca", 4.6, 4), ("serraria", "toco", -7, -1.6),
                    ("pomar", "casa_tapada", 3, -2.6, "bosque_casa"), ("pomar", "arvore5", -7.4, -1), ("pomar", "arvore5", -3.4, -2.8), ("pomar", "arvore5", -5.2, 3.2), ("pomar", "arvore5", 8, 2.6), ("pomar", "cesta_macas", -4.4, .9, "bosque_macas"), ("pomar", "cesta_macas", -6.3, 1.4), ("pomar", "caixote", 5.4, 2.8), ("pomar", "feno", 7, -1), ("nascente", "nascente", 0, -.8, "bosque_nascente"), ("nascente", "samambaia", -2.6, .8), ("nascente", "samambaia", 2.8, 1.2),
                    ("quebrada", "ponte_caida", 0, -.7, "bosque_ponte"), ("ponte", "ponte_riacho", 0, 1.62), ("vau", "pedras_vau", 0, 0), ("ponto", "poco_tapado", 1.6, -1.2, "bosque_poco"), ("ponto", "banco", -3, -1.6), ("margem", "tora_assento", 1.6, -1.2, "bosque_margem"), ("margem", "toco", -4.6, .4),
                    ("fogueira", "fogueira", 0, .4), ("fogueira", "tora_assento", -2.6, -.9), ("fogueira", "tora_assento", 2.7, -.5), ("fogueira", "toco", .4, 2.6), ("carvoaria", "cabana_carvao", -4.4, -1.8), ("carvoaria", "carvoeira", 3.6, -.4, "bosque_carvoeira"), ("carvoaria", "toras", 7.2, 1.6), ("carvoaria", "carroca", .4, 3), ("carvoaria", "toco", -2.2, 1.9), ("carvoaria", "tora_assento", 2.4, 2.1),
                    ("fundo", "arvore_bonecas", -1, -1, "bosque_bonecas"), ("toca", "tenda", -2.6, -1.4, "bosque_tenda"), ("toca", "fogueira", 1.6, .4), ("colina", "banco", 0, -2), ("colina", "colmeias", 5, -1.6, "bosque_colmeias"), ("colina", "marco2", -5.4, .8), ("velho", "marco1", 0, -1), ("velho", "marco3", 3.6, .4), ("caca", "posto_caca", -.6, .6), ("encruza", "placa", 3.2, -1.6), ("encruza", "lampiao", -3.4, -1.4), ("ponte", "lampiao", 2.4, 2.9), ("cedro", "cedro_velho", 0, -.6, "bosque_cedro"), ("cedro", "tora_assento", -4.4, 1.4)],
        # saíram daqui para que cada cena marcante exista em uma região só (decisão 179). O texto de cada uma continua em Falas.txt
        "guardados": [("fundo", "cova", 4.4, 1.6, "bosque_cova"), ("toca", "gaiola", 3.6, -1.2, "bosque_gaiola"), ("fogueira", "plateia", 0, -2.8, "bosque_plateia"), ("colina", "lapide1", 5, -1.6), ("colina", "lapide3", 6.6, -1.4, "bosque_lapides"), ("colina", "lapide2", 5.8, .4), ("colina", "carruagem", -5, 1, "bosque_carruagem"), ("cedro", "porta_so", 0, -1.2, "bosque_porta"), ("cedro", "pegadas", -.2, 2.6), ("serraria", "pegadas", 2.5, 3)],
        "textos": [("encruza", "placa_bosque", 3.2, -1.6), ("velho", "tronco_velho", 0, -1), ("fogueira", "fogueira_fria", 0, .4), ("colina", "vista_bosque", 0, -2)],
        "monstros": [("slime", "pomar", 3), ("fungo", "velho", 3), ("slime", "fundo", 4), ("fungo", "toca", 4), ("slime", "cedro", 2), ("fungo", "colina", 2), ("slime", "ponto", 2)],
        "veios": [("minerio_pedra", "toca", 3, -2), ("minerio_pedra", "cedro", -5.4, -1.4), ("minerio_cobre", "toca", -4, 1), ("minerio_pedra", "velho", -5, 2)],
        "baus": [("segredo1", 45, "carrot_seeds", 4), ("segredo2", 60, "cave_mushroom", 4), ("segredo3", 80, "copper_ore", 6), ("serraria", 55, "copper_ore", 5, 7.4, -2), ("toca", 50, "cave_mushroom", 5, -5, .6)],
    },
    "colinas": {
        "nome": "Colinas do Vento", "tam": (136, 88), "sem": 23, "bioma": "vento", "nivel": (4, 8), "mata": (("arvore1", 3), ("arvore7", 3), ("arvore5", 2), ("arvore6", 1)),
        "lugares": {"oeste": (10, 44, 6, 5), "campina": (34, 40, 13, 9), "moinho1": (36, 14, 10, 7), "moinho2": (74, 18, 10, 7), "aprisco": (32, 70, 12, 7), "cume": (76, 48, 12, 8), "ruina": (76, 76, 11, 7), "moinho3": (110, 22, 9, 6), "leste": (122, 46, 7, 5), "vale_": (108, 70, 12, 8), "segredo1": (54, 6, 4, 2.8), "segredo2": (128, 78, 4, 3), "segredo3": (8, 80, 4, 3)},
        "trilhas": [("oeste", "campina", 1.1), ("campina", "moinho1", .9), ("campina", "aprisco", .9), ("campina", "cume", 1.1), ("moinho1", "moinho2", .8), ("moinho2", "cume", .9), ("moinho2", "moinho3", .9), ("cume", "leste", 1.1), ("cume", "ruina", .9), ("aprisco", "ruina", .8), ("ruina", "vale_", .8), ("vale_", "leste", .9), ("moinho3", "leste", .8), ("moinho1", "segredo1", "s"), ("vale_", "segredo2", "s"), ("aprisco", "segredo3", "s")],
        "saidas": [("vila", "oeste", (0, 44), "oeste"), ("campo", "leste", (136, 46), "leste")],
        "objetos": [("moinho1", "moinho", 0, -1), ("moinho2", "moinho", 1, -1), ("moinho3", "moinho", -1, -1), ("aprisco", "cerca", -6, -3), ("aprisco", "cerca", -2, -3.2), ("aprisco", "cerca", 6, -3), ("aprisco", "feno", 7, 1), ("aprisco", "feno", 8, 2.4), ("campina", "celeiro_velho", -5, -3.4, "colinas_celeiro"), ("campina", "casa_queimada", 6, -3.6, "colinas_queimada"), ("campina", "poco_tapado", 1.6, -2.4), ("moinho1", "lapide1", -5, 1), ("moinho1", "lapide1", -6.6, 1.2, "colinas_lapides"), ("moinho1", "lapide2", -5.8, 2.8), ("moinho2", "cova", -5.4, 1.4, "colinas_cova"), ("moinho3", "arvore_bonecas", 5, .6, "colinas_bonecas"), ("aprisco", "plateia", 0, 2.6, "colinas_plateia"), ("aprisco", "gaiola", -8, .4, "colinas_gaiola"), ("ruina", "altar", 0, .8, "colinas_altar"), ("vale_", "casa_tapada", -4, -2.8, "colinas_casa"), ("vale_", "mesa", 5, -1, "colinas_mesa"), ("vale_", "pegadas", -3.2, .6), ("leste", "carruagem", .6, 2.6, "colinas_carruagem"), ("cume", "anjo", 5.6, 1.4, "colinas_anjo"), ("cume", "porta_so", -7, 1.6, "colinas_porta"), ("ruina", "marco1", -4, -1), ("ruina", "marco2", 0, -2), ("ruina", "marco3", 4, -1), ("ruina", "marco1", 2, 2.4), ("cume", "banco", -3, -2), ("cume", "placa", 3.6, -2), ("leste", "placa", -3, -2), ("leste", "lampiao", 3, -2), ("vale_", "muro", -5, 4)],
        "textos": [("cume", "placa_colinas", 3.6, -2), ("ruina", "pedras_ruina", 0, -2), ("leste", "placa_campo", -3, -2), ("aprisco", "aprisco_vazio", -2, -3.2), ("cume", "vista_colinas", -3, -2)],
        "monstros": [("slime", "campina", 4), ("slime", "aprisco", 3), ("fungo", "ruina", 4), ("slime", "vale_", 5), ("fungo", "moinho3", 2), ("enraizado", "vale_", 1)],
        "veios": [("minerio_pedra", "ruina", -7, 1), ("minerio_cobre", "ruina", 7, 1), ("minerio_pedra", "cume", 9, 2), ("minerio_cobre", "vale_", 7, 2), ("minerio_ferro", "segredo2", 2, 0)],
        "baus": [("segredo1", 70, "kale_seeds", 5), ("segredo2", 110, "iron_ore", 5), ("segredo3", 60, "carrot", 6), ("campina", 70, "iron_ore", 3, -9.4, -2.6), ("vale_", 90, "iron_ore", 4, -8.6, -1)],
    },
    "mata": {
        "nome": "Mata Calada", "tam": (128, 96), "sem": 37, "bioma": "sombra", "nivel": (8, 14), "espaco": (2.9, 3.9), "trilha_larga": .24, "na_trilha": ("altar", "gruta", "mesa", "santuario", "sinos_mudos", "poco_raiz", "arco_raiz"), "relevo": {"quanto": .70, "alto": (46, 80)}, "luzes": ("cogumelos_luz1", "cogumelos_luz2"),
        "mata": (("arvore3", 5), ("arvore4", 2), ("arvore8", 4), ("arvore1", 3), ("arvore_ancia1", 1.1), ("arvore_ancia2", 1.1), ("rochedo1", .5), ("rochedo2", .5), ("tronco_musgo1", .4), ("tronco_musgo2", .4)),
        "miudos": (("folhico1", 5), ("folhico2", 6), ("folhico3", 4), ("raizes1", 1), ("raizes2", 1), ("raizes3", 1), ("lajes2", 1.6), ("ossos1", .5)),
        # os seis últimos lugares e as sete últimas trilhas são novos. Entram no fim para não mudar o desenho das trilhas que já existiam
        "lugares": {"entrada": (116, 50, 6, 4), "encruza": (94, 48, 5, 3.6), "circulo": (92, 24, 8, 6), "cabana": (54, 28, 11.5, 7.6), "arco": (72, 48, 6, 4), "brejo": (30, 56, 12.5, 8), "toca": (74, 72, 9, 5.6), "velha": (20, 24, 13, 9), "boca1": (106, 80, 5, 4), "boca2": (12, 80, 5, 4), "sul": (52, 86, 6, 5), "segredo1": (118, 14, 4, 3), "segredo2": (36, 8, 4, 3), "segredo3": (32, 88, 4, 3),
                    "arcada": (105, 45.4, 8.8, 3.8), "vigia": (112, 31, 6, 4.4), "aldeia": (43, 42, 10, 6.4), "lagoa": (89, 62, 7.8, 5.6), "segredo4": (60, 64, 4, 3)},
        "trilhas": [("entrada", "encruza", .9), ("encruza", "circulo", .8), ("encruza", "arco", .8), ("arco", "cabana", .7), ("circulo", "cabana", .6), ("arco", "toca", .7), ("encruza", "boca1", .7), ("arco", "brejo", .7), ("cabana", "velha", .6), ("velha", "brejo", .6), ("brejo", "boca2", .6), ("toca", "sul", .7), ("sul", "brejo", .6), ("toca", "boca1", .6), ("circulo", "segredo1", "s"), ("cabana", "segredo2", "s"), ("sul", "segredo3", "s"),
                    ("cabana", "aldeia", .6), ("aldeia", "brejo", .6), ("toca", "lagoa", .6), ("lagoa", "boca1", .55), ("entrada", "vigia", .55), ("vigia", "circulo", .55), ("toca", "segredo4", "s")],
        "saidas": [("vila", "entrada", (128, 50), "leste"), ("bosque", "sul", (52, 96), "sul")],
        "objetos": [# a entrada: a primeira coisa que se vê é quem ficou olhando a estrada
                    ("arcada", "colunata", 0, .2, "mata_arcada"), ("arcada", "lajes3", -3.4, 2.4), ("arcada", "lajes1", 4.4, 2.6), ("arcada", "coluna_deitada", -8.6, 1.6), ("entrada", "placa", -2.4, -1.6), ("entrada", "totem1", 2.8, -2.4, "mata_totem"), ("entrada", "totem2", 3.4, 2.6), ("encruza", "lampiao", 2.6, -1.6), ("encruza", "pegadas", -1.6, 1.8), ("encruza", "tronco_musgo1", -3.6, 2.4),
                    # o sítio da Morgana. O meio fica livre: é onde a história acontece
                    ("cabana", "cabana", 0, -2), ("cabana", "barril", 4.6, -1.6), ("cabana", "floreira", -3, .5), ("cabana", "floreira", 3.4, .4), ("cabana", "banco", 5.6, 1), ("cabana", "caixote", -4.8, -.9), ("cabana", "lampiao", 1.9, 1.6), ("cabana", "estufa", -9.4, -1.6, "mata_estufa"), ("cabana", "canteiro1", -9.4, 1.8, "mata_ervas"), ("cabana", "canteiro2", -8.8, 4), ("cabana", "canteiro3", -3.4, 7.2), ("cabana", "secador", 9.4, -2.9, "mata_secador"), ("cabana", "caldeirao", 7.6, .4), ("cabana", "cerca_galho", -8.4, 6.4), ("cabana", "cerca_galho", 9.4, 3.4), ("cabana", "totem2", 2.6, 5.4), ("cabana", "totem1", -1.6, 6.2),
                    ("circulo", "marco1", -4, -2), ("circulo", "marco2", 0, -3.4), ("circulo", "marco3", 4, -2), ("circulo", "marco3", -4.4, 1.6), ("circulo", "marco1", 4.4, 1.6), ("circulo", "marco2", 0, 3), ("circulo", "altar", 0, .2, "mata_altar"), ("circulo", "lajes1", .3, 1), ("circulo", "sinos_mudos", -6.4, .4, "mata_sinos"), ("circulo", "sinos_mudos", 6.6, -.4), ("circulo", "cogumelos_luz1", -5.4, -3.6), ("circulo", "cogumelos_luz2", 5.8, 3.4),
                    ("arco", "santuario", -2.4, -1.8, "mata_santuario"), ("arco", "coluna_solta1", 2.8, -2), ("arco", "coluna_solta2", 4.8, 0), ("arco", "coluna_deitada", 4, 2.6), ("arco", "lajes2", .6, .4),
                    # a aldeia que a mata engoliu
                    ("aldeia", "casa_raiz1", -6.4, -1.4, "mata_casa_pedra"), ("aldeia", "casa_raiz2", -.8, -3.2, "mata_casa_luz"), ("aldeia", "casa_raiz3", 7, -.8, "mata_casa_caida"), ("aldeia", "poco_raiz", -2.4, 2.2, "mata_poco"), ("aldeia", "cadeira_na_porta", 2.8, -2, "mata_cadeira"), ("aldeia", "lajes1", .2, .6), ("aldeia", "cerca_galho", 6.4, 3.4), ("aldeia", "cerca_galho", -7.4, 3), ("aldeia", "tronco_musgo2", 3.4, 4.2), ("aldeia", "coluna_solta2", -9, 1),
                    # o brejo, agora com água
                    ("brejo", "charco3", -7.4, 3.4), ("brejo", "charco1", 9, .6), ("brejo", "charco2", -8.8, -3.4), ("brejo", "charco2", 5.4, 5.6), ("brejo", "charco1", -1.8, 7), ("brejo", "casa_brejo", 9, 0, "mata_casa_brejo"), ("brejo", "passarela2", 9.6, 2.7), ("brejo", "mesa", -.4, -2, "mata_mesa"), ("brejo", "pegadas", -3.4, .6), ("brejo", "arvore_seca1", -10.4, -1), ("brejo", "arvore_seca3", 11.8, 3.8), ("brejo", "arvore_seca2", -4.2, -3.8), ("brejo", "salgueiro", -10.6, 5.4),
                    ("brejo", "taboa", -5.2, -4.4), ("brejo", "taboa", -11.4, -4.6), ("brejo", "taboa", -3.6, 5.2), ("brejo", "taboa", -9.4, 5.8), ("brejo", "taboa", 6, 1.8), ("brejo", "taboa", 12, 1), ("brejo", "taboa", 7.6, 6.6), ("brejo", "taboa", 3.6, 4.6), ("brejo", "taboa", 1.4, 8), ("brejo", "taboa", -4.6, 7.8), ("brejo", "cogumelos_luz2", 2.8, -5.4), ("brejo", "cogumelos_luz1", -6, 1),
                    ("toca", "toca_lobo", -4.8, -1.8, "mata_toca"), ("toca", "torre_caida", 4.4, -1.6, "mata_posto"), ("toca", "ossos2", -4.6, 1), ("toca", "ossos1", -1.8, -.4), ("toca", "toras", 7.6, 1.2), ("toca", "tronco_musgo1", -6.6, 2.2),
                    ("lagoa", "espelho_dagua", 0, -.2, "mata_tanque"), ("lagoa", "coluna_solta1", -6.6, -1.8), ("lagoa", "coluna_solta2", 6.6, -2), ("lagoa", "coluna_deitada", 6.8, 2.4), ("lagoa", "lajes3", 0, 2.4), ("lagoa", "cogumelos_luz1", -7, 1.8),
                    ("vigia", "torre_vigia", .8, -1.4, "mata_vigia"), ("vigia", "tronco_musgo2", 3.6, 1.8), ("vigia", "caixote", -2.8, -.4), ("vigia", "banco", -3.6, 1.6),
                    ("sul", "arco_raiz", 0, 6, "mata_raiz"), ("sul", "totem1", -3.4, -.8), ("sul", "tronco_musgo1", 5, -.4), ("sul", "cogumelos_luz2", 4.6, 1.4), ("segredo4", "cogumelos_luz1", -2, -.8), ("segredo4", "cogumelos_luz2", 2, -.6), ("segredo4", "cogumelos_luz2", -1.4, 1.6), ("segredo4", "cogumelos_luz1", 1.6, 1.5),
                    ("boca1", "gruta", 0, -1), ("boca1", "rochedo1", -3.8, 1.8), ("boca2", "gruta", 0, -1), ("boca2", "rochedo2", 4.8, -.2),
                    ("velha", "capela", 0, -2.6, "mata_capela"), ("velha", "arvore_ancia1", 10.6, 1.4, "mata_ancia"), ("velha", "muro", -8, 5), ("velha", "lapide1", -9.2, 1.1), ("velha", "lapide2", -8.3, 3.1), ("velha", "lapide3", -7.0, .8), ("velha", "lapide1", -6.3, 2.7), ("velha", "lapide2", -5.0, 1.3), ("velha", "lapide3", -4.3, 3.2), ("velha", "lapide3", 4.8, 1), ("velha", "lapide1", 6.4, 2.1, "mata_lapides"), ("velha", "lapide2", 5.2, 3.6), ("velha", "cerca_ferro", -7, -.6), ("velha", "cerca_ferro", 6.6, .1), ("velha", "folhico1", 9.6, 3), ("velha", "coluna_solta2", -11, 3.4)],
        # cada cena marcante em uma região só (decisão 179): estas ficaram com a Serra, o Campo, as Colinas e o Bosque. O texto continua em Falas.txt
        "guardados": [("arco", "porta_so", 0, -1.4, "mata_porta"), ("brejo", "gaiola", 6, -.6, "mata_gaiola"), ("brejo", "cova", 5.4, 3.4, "mata_cova"), ("velha", "cova", 9.6, 3.4), ("toca", "carruagem", -2, -1.2, "mata_carruagem"), ("sul", "arvore_bonecas", -3, -.4, "mata_bonecas"), ("sul", "anjo", 2.6, -1, "mata_anjo"), ("velha", "anjo", 3.4, 4.6, "mata_anjo2"), ("arco", "marco2", -3, -1), ("arco", "marco1", 3, -1)],
        "textos": [("entrada", "placa_mata", -2.4, -1.6), ("circulo", "circulo_pedras", 0, 3), ("boca1", "boca_fechada", 0, -1), ("boca2", "boca_fechada", 0, -1), ("cabana", "porta_mata", .6, -2), ("velha", "muro_velho", -8, 5)],
        "monstros": [("lobisomem", "toca", 3), ("enraizado", "circulo", 2), ("fungo", "brejo", 5), ("enraizado", "brejo", 1), ("fantasma", "velha", 2), ("lobisomem", "boca1", 1), ("enraizado", "sul", 1), ("fungo", "arco", 2), ("fungo", "lagoa", 2), ("fantasma", "aldeia", 1)],
        "veios": [("minerio_ferro", "boca1", 3.4, 1), ("minerio_ferro", "boca2", 3.4, 1), ("minerio_cobre", "velha", -2, 1.4), ("minerio_pedra", "toca", -7.4, .6), ("minerio_ferro", "segredo3", 2, 0)],
        "baus": [("segredo1", 140, "iron_bar", 2), ("segredo2", 120, "cave_mushroom", 8), ("segredo3", 160, "iron_ore", 6), ("velha", 180, "iron_bar", 3, -4.4, -2.2), ("toca", 110, "iron_ore", 5, 7.2, 2.6), ("segredo4", 90, "cave_mushroom", 6), ("aldeia", 130, "iron_bar", 2, 8.8, 1.2)],
    },
    "campo": {
        "nome": "Campo Raso", "tam": (136, 88), "sem": 53, "bioma": "cinza", "nivel": (15, 21), "trigo": ("trigal", "queimada"), "mata": (("arvore7", 4), ("arvore5", 2), ("arvore4", 1)),
        "lugares": {"oeste": (10, 46, 6, 5), "trigal": (38, 44, 15, 10), "forte": (78, 22, 17, 11), "acampamento": (76, 52, 11, 7), "trincheira": (40, 16, 12, 7), "poco": (42, 74, 10, 7), "ponte": (108, 46, 8, 6), "cemiterio": (113, 16, 13, 8), "queimada": (80, 76, 13, 7), "leste": (122, 72, 7, 5), "segredo1": (10, 12, 4, 3), "segredo2": (130, 34, 4, 3), "segredo3": (14, 80, 4, 3)},
        "trilhas": [("oeste", "trigal", 1.1), ("trigal", "trincheira", .9), ("trigal", "acampamento", 1), ("trigal", "poco", .9), ("trincheira", "forte", .9), ("acampamento", "forte", 1), ("acampamento", "ponte", 1), ("acampamento", "queimada", .9), ("poco", "queimada", .8), ("ponte", "cemiterio", .8), ("forte", "cemiterio", .8), ("ponte", "leste", .9), ("queimada", "leste", .8), ("trincheira", "segredo1", "s"), ("ponte", "segredo2", "s"), ("poco", "segredo3", "s")],
        "saidas": [("colinas", "oeste", (0, 46), "oeste")],
        "objetos": [("trigal", "espantalho", 0, -1), ("trigal", "espantalho", -9, 2), ("trigal", "espantalho", 9, 3), ("trigal", "carroca", 7, -5), ("forte", "torre", -11.4, -3.4, "campo_torre"), ("forte", "muralha", -7, -4.4), ("forte", "muralha_rota", -2, -4.4), ("forte", "muralha", 3, -4.4), ("forte", "torre", 7.8, -3.8), ("forte", "muralha", -6.6, 6), ("forte", "portao_forte", 0, 6, "campo_portao"), ("forte", "muralha_rota", 6.6, 6), ("forte", "tenda2", -7, 0, "campo_tenda"), ("forte", "forca", 3.6, .4, "campo_forca"), ("forte", "gaiola", 9, 1.6, "campo_gaiola"), ("forte", "barril", -3, -3.4), ("forte", "barril", -1.8, -3.2), ("forte", "caixote", 6, -2.6), ("acampamento", "tenda", -5, -1.6, "campo_acampamento"), ("acampamento", "tenda2", 0, -2.8), ("acampamento", "tenda", 6.4, 1.6), ("acampamento", "plateia", -3, 3.4, "campo_plateia"), ("trincheira", "casa_queimada", -4, -2, "campo_casa"), ("trincheira", "cova", 4, -1), ("trincheira", "cova", 6.6, 1.2, "campo_covas"), ("trincheira", "cova", 3, 2.4), ("trincheira", "pegadas", .4, 1), ("poco", "casa_tapada", -5.4, -2, "campo_tapada"), ("poco", "altar", 5.4, 1, "campo_altar"), ("ponte", "carruagem", 1, -1.6, "campo_carruagem"), ("trigal", "porta_so", -8, -4.6, "campo_porta"), ("acampamento", "toco", -1, .6), ("acampamento", "caixote", 4, -2), ("acampamento", "caixote", 5, -1), ("poco", "poco", 0, -1), ("cemiterio", "cripta", 0, -3, "campo_cripta"), ("cemiterio", "anjo", -3.4, -2.4, "campo_anjo"), ("cemiterio", "anjo", 3.4, -2.4), ("cemiterio", "cerca_ferro", -7, -3.2), ("cemiterio", "cerca_ferro", 7, -3.2), *[("cemiterio", f"lapide{1 + (i * 2 + j) % 3}", x + (j % 2) * .6, -.6 + j * 1.9) for i, x in enumerate((-9, -7, -5, 4, 6, 8)) for j in range(3) if (i * 3 + j) % 7], ("cemiterio", "cova", 0, 3.6, "campo_cova"), ("queimada", "casa_queimada", -5.6, -2.4, "campo_queimada"), ("queimada", "casa_queimada", 5.6, -2, "campo_queimada2"), ("queimada", "arvore_bonecas", 0, 3, "campo_bonecas"), ("queimada", "cerca", -8, 3), ("leste", "gruta", 0, -2), ("oeste", "placa", 2.6, -2)],
        "textos": [("oeste", "placa_raso", 2.6, -2), ("trigal", "espantalho_raso", 0, -1), ("forte", "forte_raso", -2, -4.4), ("poco", "poco_raso", 0, -1), ("cemiterio", "lapides_raso", 5, -.6), ("leste", "boca_fechada", 0, -2)],
        "monstros": [("lobisomem", "trigal", 2), ("fantasma", "cemiterio", 4), ("troll", "forte", 1), ("lobisomem", "queimada", 3), ("enraizado", "poco", 2), ("fantasma", "trincheira", 2), ("lobisomem", "leste", 1)],
        "veios": [("minerio_ferro", "forte", 11, 1), ("minerio_ferro", "queimada", -8, 2), ("minerio_ferro", "leste", 4, 2), ("minerio_cobre", "trincheira", 8, 1), ("minerio_pedra", "acampamento", -6, 2)],
        "baus": [("segredo1", 220, "iron_bar", 4), ("segredo2", 260, "iron_ore", 10), ("segredo3", 200, "pumpkin_seeds", 6), ("forte", 280, "iron_bar", 5, -4, -2.6), ("cemiterio", 240, "iron_ore", 9, 10.6, -1.6), ("queimada", 180, "iron_ore", 6, 9.4, 1)],
    },
    "serra": {
        "nome": "Serra Alta", "tam": (128, 96), "sem": 71, "bioma": "neve", "nivel": (18, 27), "mata": (("arvore3", 6), ("arvore4", 6), ("arvore8", 4)),
        "lugares": {"sul": (62, 86, 7, 5), "vila_velha": (60, 62, 14, 9), "mina": (28, 60, 11, 7), "mirante": (94, 66, 9, 6), "passo": (62, 38, 8, 6), "lago_": (92, 38, 10, 7), "pinheiral": (28, 32, 10, 6), "cume": (64, 14, 12, 6), "gruta1": (18, 78, 5, 4), "gruta2": (110, 20, 6, 4), "segredo1": (10, 14, 4, 3), "segredo2": (120, 56, 4, 3), "segredo3": (100, 88, 4, 3)},
        "trilhas": [("sul", "vila_velha", 1), ("vila_velha", "mina", .8), ("vila_velha", "mirante", .8), ("vila_velha", "passo", .9), ("mina", "gruta1", .7), ("mina", "pinheiral", .7), ("pinheiral", "passo", .7), ("passo", "lago_", .8), ("mirante", "lago_", .7), ("passo", "cume", .8), ("lago_", "gruta2", .7), ("cume", "gruta2", .6), ("pinheiral", "cume", .6), ("pinheiral", "segredo1", "s"), ("mirante", "segredo2", "s"), ("sul", "segredo3", "s")],
        "saidas": [("vila", "sul", (62, 96), "sul")],
        "objetos": [("vila_velha", "casa_neve", -7, -3), ("vila_velha", "casa_tapada", 0, -4.2, "serra_casa2"), ("vila_velha", "casa_neve", 7.4, -2.6, "serra_casa3"), ("vila_velha", "celeiro_velho", -8, 4.6, "serra_celeiro"), ("vila_velha", "poco_tapado", 1, 1, "serra_poco"), ("vila_velha", "mesa", 7, 3.4, "serra_mesa"), ("vila_velha", "barril", 3.4, -2), ("vila_velha", "lampiao", -2.4, .4), ("vila_velha", "pegadas", 3, 4.4, "serra_pegadas"), ("mina", "boca_mina", 0, -2.6, "serra_mina"), ("mina", "vagonete", -4, .4), ("mina", "vagonete", 4.4, 1.4, "serra_vagonete"), ("mina", "tenda", -6.6, 2.4), ("mina", "gaiola", 6.6, -1, "serra_gaiola"), ("mina", "caixote", 3.6, -2.4), ("pinheiral", "arvore_bonecas", -3, -1, "serra_bonecas"), ("pinheiral", "tenda2", 5, -.6, "serra_tenda"), ("lago_", "plateia", 0, 1, "serra_plateia"), ("lago_", "porta_so", -5.6, -1.4, "serra_porta"), ("mirante", "cova", 4.4, 1.6), ("mirante", "lapide3", -4, 0, "serra_lapide"), ("gruta1", "gruta", 0, -1), ("gruta2", "gruta", 0, -1), ("mirante", "banco", 0, -1), ("cume", "capela", -1, -1.4, "serra_capela"), ("cume", "anjo", -7, 1, "serra_anjo"), ("cume", "anjo", 5.4, 1), ("cume", "marco2", 8, -1), ("cume", "cova", 2.6, 3), ("sul", "placa", 3, -2), ("passo", "torre", -4.4, -1.4, "serra_torre"), ("passo", "muralha_rota", 3.8, -1.8)],
        "textos": [("sul", "placa_serra", 3, -2), ("vila_velha", "casa_serra", -7, -3), ("mina", "carrinho_serra", -4, .4), ("gruta1", "boca_fechada", 0, -1), ("gruta2", "boca_fechada", 0, -1), ("cume", "cume_serra", 8, -1), ("mirante", "vista_serra", 0, -1)],
        "monstros": [("troll", "mina", 2), ("troll", "passo", 1), ("lobisomem", "pinheiral", 4), ("troll", "gruta2", 1), ("fantasma", "vila_velha", 2), ("lobisomem", "lago_", 2), ("troll", "cume", 2)],
        "veios": [("minerio_ferro", "mina", -7, 1), ("minerio_ferro", "mina", 7, 1), ("minerio_ferro", "mina", 6, -2), ("minerio_cobre", "mina", -6, -2), ("minerio_ferro", "gruta1", 3.4, 1), ("minerio_ferro", "gruta2", 4, 1), ("minerio_pedra", "mirante", 5, 1), ("minerio_ferro", "cume", 9, 1)],
        "baus": [("segredo1", 300, "iron_bar", 6), ("segredo2", 260, "iron_ore", 12), ("segredo3", 240, "cave_mushroom", 12), ("mina", 260, "iron_bar", 4, 8, 2.6), ("cume", 320, "iron_bar", 6, -5, -.6), ("vila_velha", 200, "iron_ore", 8, 11, -1)],
    },
    # a água fica no meio e tudo se vê do outro lado: a casa de barcos aparece logo na chegada, e só se chega nela dando a volta
    "lago": {
        "nome": "Lago Fundo", "tam": (120, 88), "sem": 89, "bioma": "lago", "nivel": (10, 14), "mata": (("arvore_seca1", 4), ("arvore_seca2", 4), ("arvore_seca3", 3), ("arvore3", 1), ("arvore4", 1)), "espaco": 5.6,
        "lugares": {"adro": (17, 26, 13, 7), "chegada": (60, 7, 10, 5.4), "mirante": (60, 19, 9, 5), "praia": (60, 27.6, 5, 3), "norte": (83, 26, 10, 6), "vila": (31, 42, 15, 13), "rua": (15, 42.5, 12, 14.5), "secadouro": (20, 60, 13, 7), "ponta": (30, 73, 10, 6), "remos": (45, 77, 7, 5), "barcos": (62, 81, 11, 5), "farol": (80, 70, 8, 6), "estaleiro": (96, 58, 11, 6.4), "rancho": (98, 41, 12, 8), "pe_vila": (38.6, 49.6, 3, 2), "pe_rancho": (87, 45.4, 3, 2), "ilhota": (66, 46, 4.4, 3), "segredo1": (108, 16, 5, 4), "segredo2": (7, 78, 5, 4), "segredo3": (106, 78, 6, 4)},
        "trilhas": [("chegada", "mirante", 1.1), ("mirante", "praia", .9), ("mirante", "vila", 1), ("mirante", "norte", .9), ("norte", "rancho", .9), ("vila", "rua", .9), ("rua", "adro", .85), ("vila", "secadouro", .9), ("rua", "secadouro", .7), ("vila", "pe_vila", .8), ("rancho", "pe_rancho", .8), ("secadouro", "ponta", .85), ("ponta", "remos", .85), ("remos", "barcos", .85), ("barcos", "farol", .8), ("farol", "estaleiro", .8), ("estaleiro", "rancho", .8), ("norte", "segredo1", "s"), ("ponta", "segredo2", "s"), ("farol", "segredo3", "s")],
        "saidas": [("vale", "chegada", (60, 0), "norte")],
        # elipses (x, y, raio x, raio y), a ilha, os trapiches por onde se anda e o caminho que aparece quando a água baixa
        "lago": {"formas": [(62, 47, 21, 16), (62, 64, 8.4, 9.4)], "ilha": (66, 46, 5, 3.6), "cais": [(39.6, 49, 51.4, 50.6), (76.8, 44.6, 85.4, 46.2), (59.2, 29, 60.8, 35)], "baixio": [(50.6, 50), (54, 50.6), (58, 49), (62, 47), (66, 46), (70.4, 46.6), (74, 46), (77.8, 45.4)]},
        "objetos": [("chegada", "lampiao", -3.2, 1), ("chegada", "casa_ruina", 5.8, .6, "lago_guarita"), ("chegada", "arvore_seca2", -6.6, .6), ("mirante", "banco", -3.4, -1.6, "lago_vista"), ("mirante", "placa", 3.6, -2.2), ("mirante", "poca1", 5.6, 1.6), ("praia", "cais_barcos", 0, 4.5), ("praia", "barco_virado", -3.6, .4, "lago_virado"),
                    # a margem: as casas de quem vivia da água, a mais velha já dentro dela
                    ("vila", "casa_estaca3", 11, -6.5), ("vila", "casa_estaca1", -3.4, -6.4), ("vila", "casa_fechada", 6.4, .6, "lago_fechada"), ("vila", "casa_estaca2", -6.0, 6.4), ("vila", "poco", -7.4, -2.2), ("vila", "varal_capas", 2.8, 8.4, "lago_capas"), ("vila", "espinhel", 7.6, 4.4), ("vila", "barril", 1.2, -5.8), ("vila", "lampiao", 7.2, 5.3), ("vila", "barco_virado", 1.4, 12), ("vila", "poca2", 3, 3.6), ("vila", "arvore_seca2", -11.4, -9.2),
                    ("vila", "cais_vila", 14.5, 8), ("vila", "barco_afundado1", 13.4, 6.3, "lago_amarrado"), ("vila", "barco_afundado2", 18.4, 10.6), ("vila", "barco_afundado3", 22.2, 7.6), ("vila", "casa_afundada1", 21, 16.6), ("vila", "casa_afundada2", 28.4, 23), ("norte", "casa_afundada2", -6.6, 12.6),
                    # a rua de trás: comércio e moradia
                    ("adro", "igreja", -5, 1.6, "lago_igreja"), ("adro", "casarao", 6.4, 1, "lago_casarao"), ("adro", "arvore_seca3", 0, -3), ("adro", "arvore_seca1", -10.6, 1), ("adro", "poca2", -1, 3.4), ("adro", "muro", -9, 5),
                    ("rua", "taverna", -5.0, 3.3, "lago_taverna"), ("rua", "venda", -5, -5.5, "lago_venda"), ("rua", "casa_torta", -5.8, 10.5, "lago_torta"), ("rua", "fumeiro", 4.6, 7.9, "lago_fumeiro"), ("rua", "barril", -9.4, 3.5), ("rua", "caixote", -9.4, -5.5), ("rua", "lampiao", 2.4, 2.4), ("rua", "poca1", 1.4, -7.5),
                    ("secadouro", "salgadeira", 6.6, 0.1, "lago_salgadeira"), ("secadouro", "varal_peixe", -6.4, 2.4, "lago_varal"), ("secadouro", "varal_peixe", -2.6, 4.6), ("secadouro", "varal_peixe", 8.6, 4), ("secadouro", "barril", 11.3, 0.4), ("secadouro", "caixote", -9.4, .4), ("secadouro", "poca2", 5, 3.2),
                    ("ponta", "casa_ponta", 2.3, -2.0, "lago_ponta"), ("ponta", "rastro", 2, .8), ("ponta", "cerca", -6, 3), ("ponta", "salgueiro", 7.4, -.6), ("ponta", "arvore_seca1", -7, -1.6),
                    ("remos", "remos_fincados1", -2.6, -2.2, "lago_fincados"), ("remos", "remos_fincados2", 1.4, -3.4), ("remos", "remos_fincados2", 4, -1.6), ("remos", "remos_fincados1", -1.4, 3.4), ("remos", "estatua", 1.8, 2.9, "lago_estatua"), ("remos", "arvore_seca3", 5.6, 3.8),
                    ("barcos", "casa_barcos", -2.0, -2.8, "lago_barcos"), ("barcos", "caixote", 5.8, -1.0), ("barcos", "barril", 7.3, -1.4), ("barcos", "espinhel", -5.6, -2.0), ("barcos", "lampiao", -4, 2.6), ("barcos", "casa_torta", 9.4, 3.6), ("barcos", "poca1", 3, 3),
                    ("farol", "farol", -0.5, -2.9, "lago_farol"), ("farol", "casa_ruina", 8.0, -2.3), ("farol", "arvore_seca2", -4.6, -2.4), ("farol", "poca2", 2.6, 3.4), ("farol", "barco_virado", -2.2, 4.7),
                    ("estaleiro", "estaleiro", -5.6, -1.6, "lago_estaleiro"), ("estaleiro", "casa_fechada", 6.4, -1.4), ("estaleiro", "casa_torta", 1.4, 5.4), ("estaleiro", "toras", 6.4, 3.4), ("estaleiro", "caixote", -1.4, -3), ("estaleiro", "arvore_seca1", 10, 2.4),
                    ("norte", "casa_estaca2", -4.4, -3.8), ("norte", "casa_ruina", 4.4, -3.4), ("norte", "varal_capas", 5.7, 1.5), ("norte", "poca1", -5.6, 2.4), ("norte", "arvore_seca3", 9.4, -.8), ("norte", "barril", -.6, -3),
                    ("rancho", "rancho", 3.4, -2), ("rancho", "fogueira", -4, -.6), ("rancho", "tora_assento", -6.4, -1.8), ("rancho", "tora_assento", -0.7, -3.5), ("rancho", "varal_rede", 7.4, 2.4, "lago_varal_otavio"), ("rancho", "barco_margem", -9.2, 7.2), ("rancho", "cais_rancho", -17, 4.8), ("rancho", "caixote", 7.6, -1.8), ("rancho", "espinhel", 3.6, 2.2), ("rancho", "salgueiro", 9.6, -3.6), ("rancho", "salgueiro", -8.6, -4), ("ilhota", "salgueiro", .6, -.4)],
        "textos": [("mirante", "lago_placa", 3.6, -2.2)],
        "monstros": [("fungo", "secadouro", 3), ("afogado", "barcos", 2), ("afogado", "norte", 1), ("enraizado", "farol", 1), ("fantasma", "rua", 1), ("slime", "estaleiro", 2)],
        "veios": [("minerio_ferro", "segredo2", 2, 0), ("minerio_cobre", "ponta", -4.4, -3), ("minerio_pedra", "estaleiro", 9, -2.4)],
        "baus": [("segredo1", 130, "iron_ore", 6), ("segredo2", 150, "cave_mushroom", 8), ("segredo3", 170, "iron_bar", 3), ("ilhota", 260, "iron_bar", 5, -1.8, .9), ("rua", 90, "copper_ore", 6, -8.8, 6.6)],
    },
}
RAIO = {"carpintaria": 4.4, "cabana": 4.0, "casa_pedra": 4.0, "moinho": 3.2, "gruta": 2.4, "carroca": 1.5, "toras": 1.5, "cerca": 2.2, "muro": 2.1, "poco": 1.4, "feno": 1.1, "banco": 1.0}
GRANDES = ("carpintaria", "cabana", "casa_pedra", "moinho", "gruta")
RUINAS = {n: f for n, f in ruinas.FICHAS.items()}
# as grandes que podem nascer na mata: meia largura e altura, em tiles, para nunca cobrirem um caminho
PORTE = {"arvore_ancia1": (4.4, 9.4), "arvore_ancia2": (4.4, 9.4), "rochedo1": (2.2, 3.4), "rochedo2": (2.2, 3.4), "tronco_musgo1": (2.2, 1.6), "tronco_musgo2": (2.2, 1.6)}
RAIO.update({n: max([.6] + [w / 64 + .3 for _, _, w, _ in f[2]]) for n, f in RUINAS.items()})
RAIO.update({"espelho_dagua": 5.8, **{n: ruinas.desenhar(n)[0][0].width / 72 for n in mata.PLANAS if n.startswith(("charco", "passarela", "lajes"))}})   # em cima de água e de laje nada nasce


def curva(a, b, r, w):
    """Trilha torta entre dois pontos."""
    d = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(2, int(d / 9)); nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d; f, g = r.uniform(-.16, .16) * d, r.uniform(0, math.tau); P = []
    for i in range(n + 1):
        q = i / n; o = (f * math.sin(q * math.pi) + 1.6 * math.sin(q * 9 + g) * math.sin(q * math.pi)); P.append((a[0] + (b[0] - a[0]) * q + nx * o, a[1] + (b[1] - a[1]) * q + ny * o))
    return P, w


class Regiao:
    def __init__(s, id_):
        s.id, s.d = id_, REGIOES[id_]; s.C, s.L = s.d["tam"]; s.r = random.Random(s.d["sem"]); s.n1, s.n2 = m.base.ruido(s.d["sem"], 5), m.base.ruido(s.d["sem"] + 1, 2.3); lug = s.d["lugares"]
        s.trilhas = [curva(lug[a][:2], lug[b_][:2], s.r, .55 if w == "s" else w) + (w == "s",) for a, b_, w in s.d["trilhas"]]
        s.trilhas += [([lug[de][:2], (p[0], p[1])], 1.1, False) for _, de, p, _ in s.d["saidas"]]
        s.agua = agua.curva_suave([(x * T, y * T) for x, y in s.d["riacho"]["linha"]]) if "riacho" in s.d else []; s.perto_agua = {}; s.lago, s.rio_memo = s.d.get("lago"), {}
        for a, b_ in s.agua:
            s.perto_agua.setdefault((int(a // 128), int(b_ // 128)), []).append((a / T, b_ / T))
        s.segs = [(a, b_, w, sec) for P, w, sec in s.trilhas for a, b_ in zip(P, P[1:])]; s.memo = {}; s.faces = {}; s.morros = s.escarpas() if "relevo" in s.d else []

    def lugar(s, x, y):
        return min(((math.hypot((x - a) / rx, (y - b_) / ry) - 1) * min(rx, ry) for a, b_, rx, ry in s.d["lugares"].values()))

    def trilha(s, x, y, secretas=True):
        return min(mapa.dist_segmento((x, y), a, b_) - w for a, b_, w, sec in s.segs if secretas or not sec)

    def fora(s, x, y):
        """Distância até onde se anda: negativa é chão livre."""
        k = (round(x * 4), round(y * 4))
        if k not in s.memo:
            s.memo[k] = min(s.lugar(x, y) + (s.n1(x, y) - .5) * 2.2, s.trilha(x, y) - .7 + (s.n2(x, y) - .5) * .5)
            if s.lago:
                s.memo[k] = min(s.memo[k], max(s.rio(x, y) - 3.4 + (s.n2(x, y) - .5) * 1.6, -2.2))
        return s.memo[k]

    def rio(s, x, y):
        """Distância até a margem, em tiles: negativa é água. Longe dela, um número grande."""
        if s.lago:
            return -s.lamina(x, y)
        i, j = int(x // 4), int(y // 4); q = [math.hypot(x - a, y - b_) for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b_ in s.perto_agua.get((i + u, j + v), ())]
        return min(q) - s.d["riacho"]["meia"] if q else 99

    def lamina(s, x, y):
        """Quanto falta para a margem do lago, em tiles: positivo é dentro da água."""
        d = max((1 - math.hypot((x - a) / rx, (y - b_) / ry)) * min(rx, ry) for a, b_, rx, ry in s.lago["formas"]) + (s.n1(x * 1.7, y * 1.7) - .5) * 2.4 + (s.n2(x * 2.2, y * 2.2) - .5) * .5
        a, b_, rx, ry = s.lago["ilha"]; return min(d, (math.hypot((x - a) / rx, (y - b_) / ry) - 1) * min(rx, ry) + (s.n1(x * 2 + 40, y * 2) - .5) * 1.1)

    def no_cais(s, x, y):
        return bool(s.lago) and any(a <= x <= c_ and b_ <= y <= d for a, b_, c_, d in s.lago["cais"])

    def no_baixio(s, x, y):
        """O caminho entre a vila, a ilhota e o rancho, que só existe com a água baixa."""
        P = s.lago["baixio"] if s.lago else []; return any(mapa.dist_segmento((x, y), a, b_) < 1.05 for a, b_ in zip(P, P[1:]))

    def seco(s, x, y):
        """Onde a água não barra: fora dela, na ponte e no vau."""
        return s.rio(x, y) > .1 or s.no_cais(x, y) or any(abs(x - a) < l and abs(y - b_) < 2.6 for a, b_, l in s.passagens())

    def passagens(s):
        return [(a, b_, q - .55) for a, b_, q in s.d["riacho"]["vaus"]] + [(*s.d["lugares"]["ponte"][:2], .98)] if s.agua else []

    def terra(s, x, y):
        return s.rio(x, y) > .3 and s.trilha(x, y, False) + (s.n2(x, y) - .5) * .5 < s.d.get("trilha_larga", 0)

    def escarpas(s):
        """Onde o chão sobe: a beira de baixo da mata fechada, vista de frente, vira paredão. Devolve cada trecho como [(x, y do pé, altura)] em pixels."""
        q = s.d["relevo"]; P = 8; N, M = s.C * T // P, s.L * T // P; som, alt, rug = m.base.ruido(s.d["sem"] + 61, 9), m.base.ruido(s.d["sem"] + 62, 4.5), m.base.ruido(s.d["sem"] + 63, 1.3); abertos, prontos = [], []
        for i in range(N):
            x = (i + .5) * P / T; cheio = [s.fora(x, (j + .5) * P / T) > .74 for j in range(M)]; pes = []
            for j in range(14, M - 1):
                if cheio[j] and not cheio[j + 1] and all(cheio[j - k] for k in range(1, 13)) and som(x, j * P / T * 1.4) > 1 - q["quanto"] - .06 and 3 < x < s.C - 3 and all(math.dist((x, j * P / T), p) > 5 for _, _, p, _ in s.d["saidas"]): pes.append((j + 1) * P)
            novos = []
            for y in pes:
                a = min((t for t in abertos if abs(t[-1][1] - y) <= 26), key=lambda t: abs(t[-1][1] - y), default=None)
                if a is not None: abertos.remove(a)
                else: a = []
                a.append((i * P, y)); novos.append(a)
            prontos += abertos; abertos = novos
        o = []
        for t in prontos + abertos:
            if len(t) < 11: continue
            n = len(t); suave = [(x, sum(y for _, y in t[max(0, k - 3):k + 4]) / len(t[max(0, k - 3):k + 4])) for k, (x, _) in enumerate(t)]; F = []
            for k, (x, y) in enumerate(suave):
                ponta = min(1, (min(k, n - 1 - k) + .6) / 5.5) ** .8; h = (q["alto"][0] + (q["alto"][1] - q["alto"][0]) * alt(x / T, y / T)) * (.86 + .28 * rug(x / T, 7)) * ponta; F.append((x, y, h)); s.faces.setdefault(x // P, []).append((y - h, y))
            o.append(F)
        return o

    def na_escarpa(s, x, y, folga=8):
        return any(a - folga < y * T < z + folga for d in (-1, 0, 1) for a, z in s.faces.get(int(x * T) // 8 + d, ()))

    def tiles(s):
        r = random.Random(s.d["sem"] + 5); G = [[s.terra(i, j) for i in range(s.C + 1)] for j in range(s.L + 1)]; o = []
        for j in range(s.L):
            o.append([])
            for i in range(s.C):
                k = tuple(not G[j + b_][i + a] for a, b_ in ((0, 0), (1, 0), (0, 1), (1, 1))); o[-1].append((k, r.choices(("liso", "normal", "espelhado"), (6, 2, 2))[0] if all(k) else "normal"))
        return o

    def ponto(s, lugar, dx, dy):
        x, y = s.d["lugares"][lugar][:2]; return x + dx, y + dy

    def dentro(s, lugar, p):
        """Onde aparece quem chega por uma saída: alguns passos para dentro, sobre a trilha."""
        x, y = s.d["lugares"][lugar][:2]; d = math.hypot(x - p[0], y - p[1]); k = 4.2 / d; return p[0] + (x - p[0]) * k, p[1] + (y - p[1]) * k

    def fixos(s):
        return [(n, *s.ponto(l, dx, dy)) for l, n, dx, dy, *_ in s.d["objetos"]]

    def textos(s):
        return [(n, *s.ponto(l, dx, dy)) for l, n, dx, dy in s.d["textos"]] + [(t, *s.ponto(l, dx, dy)) for l, _, dx, dy, *q in s.d["objetos"] for t in q]

    def gerar(s):
        r = random.Random(s.d["sem"] + 9); F = s.fixos(); ocupado = [(x, y - .4, RAIO.get(n, .9)) for n, x, y in F]; o = list(F)
        veios = [(n, *s.ponto(l, dx, dy)) for n, l, dx, dy in s.d["veios"]]; baus = [(*s.ponto(l, *(onde or (0, -.4))), c_, i_, q) for l, c_, i_, q, *onde in s.d["baus"]]; ocupado += [(x, y, 1.2) for _, x, y in veios] + [(b_[0], b_[1], 1.4) for b_ in baus]
        livre = lambda x, y, q: all(math.hypot(x - a, (y - b_) * 1.3) > q + k * .8 for a, b_, k in ocupado)
        def tapa(x, y, alto):                                           # a copa não cobre por onde se anda
            return any(s.fora(x + dx, y - dy) < -.2 or s.rio(x + dx, y - dy) < .2 for dx in (-1.6, 0, 1.6) for dy in ([.8, 2, 3.2, 4.4] if alto else [.8, 1.8]))
        nomes, pesos = zip(*s.d["mata"]); celas = {}
        def cabe(x, y, e):
            i, j = int(x // 4), int(y // 4)
            return all(math.hypot(x - a, (y - b_) * 1.5) > e for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b_ in celas.get((i + u, j + v), ()))
        aberto = s.d["bioma"] in ("vento", "cinza"); mancha0 = m.base.ruido(s.d["sem"] + 31, 6)
        for _ in range(int(s.C * s.L * 3.2)):                          # mata fechada
            x, y = r.uniform(-1, s.C + 1), r.uniform(1, s.L + 4); f = s.fora(x, y)
            if s.lago and s.rio(x, y) < 11 and not (s.rio(x, y) > 5.5 and mancha0(x, y) > .72):
                continue
            esp = s.d.get("espaco", (2.5, 3.0)); esp = esp if isinstance(esp, (int, float)) else esp[f >= 6]
            if f < 1.0 or s.rio(x, y) < 1.1 or tapa(x, y, True) or not cabe(x, y, esp) or s.na_escarpa(x, y):
                continue
            nome = r.choices(nomes, pesos)[0]
            if nome in PORTE and (not all(s.fora(x + dx * PORTE[nome][0], y - dy * PORTE[nome][1]) > .5 for dx in (-1, -.5, 0, .5, 1) for dy in (0, .3, .6, .9)) or x < 6 or x > s.C - 6 or y < 10 or not livre(x, y, 2.4)): nome = nomes[0]
            o.append((nome, x, y)); celas.setdefault((int(x // 4), int(y // 4)), []).append((x, y))
        for _ in range(int(s.C * s.L * 1.6)):                          # a beira, onde árvore alta esconderia o caminho
            x, y = r.uniform(.5, s.C - .5), r.uniform(1.5, s.L - .3); f = s.fora(x, y)
            if not (.35 < f < 5.5 or f > 0 and s.rio(x, y) < 5.5) or s.rio(x, y) < .55 or not cabe(x, y, 1.45) or not livre(x, y, .9) or s.na_escarpa(x, y, 4):
                continue
            seco = s.lago and r.random() < .66
            n = r.choice(ESPINHOS) if seco else r.choices(MOITAS + PEDRAS + ("arvore7",), (6, 5, 5, 3, 4, 1, 1, 1, 0 if tapa(x, y, False) else 5))[0]; o.append((n, x, y)); celas.setdefault((int(x // 4), int(y // 4)), []).append((x, y))
        for _ in range(int(s.C * s.L * (.03 if aberto else .018))):    # moitas e pedras soltas nas clareiras
            x, y = r.uniform(1, s.C - 1), r.uniform(2, s.L - 1)
            if -4 < s.lugar(x, y) < -.8 and s.rio(x, y) > .7 and s.trilha(x, y) > 1.2 and livre(x, y, 1.1) and cabe(x, y, 2.2):
                o.append((r.choice(MOITAS[:3] + PEDRAS), x, y)); ocupado.append((x, y, .9)); celas.setdefault((int(x // 4), int(y // 4)), []).append((x, y))
        for _ in range(int(s.C * s.L * .09) if "miudos" in s.d else 0):  # o que se acumula no chão: folha podre, raiz, laje, osso
            x, y = r.uniform(3, s.C - 3), r.uniform(3, s.L - 3); f = s.fora(x, y); quais, quanto = zip(*s.d["miudos"])
            if -5 < f < 1.6 and s.trilha(x, y, False) > .9 and livre(x, y, .9) and not s.na_escarpa(x, y, 20) and all(math.hypot(x - a, (y - b_) * 1.4) > 3.2 for n, a, b_ in o if n in quais):
                nome = r.choices(quais, quanto)[0]; o.append((quais[0] if nome.startswith("raizes") and f < .3 else nome, x, y))   # raiz solta só na beira da mata
        for P_, _, sec in s.trilhas if "luzes" in s.d else ():          # nas passagens secretas, uma luz baixa a cada poucos passos
            if sec: [o.append((s.d["luzes"][k % 2], P_[k][0] + (1.1 if k % 2 else -1.1), P_[k][1])) for k in range(1, len(P_) - 1)]
        if "miudos" in s.d:                                             # musgo largo por baixo de tudo, e a moita amarela não nasce em mata fria
            o = [("arbusto2" if n == "arbusto3" else n, x, y) for n, x, y in o]
            for _ in range(int(s.C * s.L * .05)):
                x, y = r.uniform(3, s.C - 3), r.uniform(3, s.L - 3)
                if s.fora(x, y) < 3 and s.rio(x, y) > 2 and all(math.hypot(x - a, (y - b_) * 1.5) > 7 for n, a, b_ in o if n.startswith("musgo")): o.append((f"musgo{r.randint(1, 3)}", x, y))
        rala = {"neve": .05, "cinza": .16, "vento": .20}.get(s.d["bioma"], .13); mancha = m.base.ruido(s.d["sem"] + 30, 4)
        for _ in range(int(s.C * s.L * rala)):                         # capim e flores, em manchas
            x, y = r.uniform(.6, s.C - .6), r.uniform(1.2, s.L - .4)
            if (s.fora(x, y) < 1.2 or s.rio(x, y) < 3) and s.rio(x, y) > .35 and s.trilha(x, y, False) > .5 and mancha(x, y) > .42 and livre(x, y, .35):
                o.append((r.choices(RASTEIRAS, (7, 7, 5, 5 if s.d["bioma"] == "sombra" else 1, 2, 2, 2, 2) if s.d["bioma"] not in ("neve", "cinza") else (6, 7, 6, 0, 0, 0, 0, 0))[0], x, y))
        for _ in range(900 if s.lago else 0):                          # taboas em touceiras na beira, longe dos trapiches
            x, y = r.uniform(38, 87), r.uniform(28, 76)
            if -.9 < s.rio(x, y) < .8 and mancha(x, y) > .50 and not s.no_baixio(x, y) and livre(x, y, .5) and all(not (a - 1.4 < x < c_ + 1.4 and b_ - 1 < y < d + 1.8) for a, b_, c_, d in s.lago["cais"]) and all(math.hypot(x - a, y - b_) > .7 for n, a, b_ in o[-40:] if n == "taboa"):
                o.append(("taboa", x, y))
        for _ in range(420 if s.lago else 0):                          # a mata morreu de pé, dentro d'água
            x, y = r.uniform(1, s.C - 1), r.uniform(2, s.L - 1)
            if s.fora(x, y) > 1.6 and s.rio(x, y) > 3 and cabe(x, y, 1.7) and all(math.hypot(x - a, (y - b_) * 1.6) > 3.4 for n, a, b_ in o if n in ("poca1", "poca2")):
                o.append((r.choice(("poca1", "poca1", "poca2")), x, y)); [o.append(("taboa", x + dx, y + .2 * i)) for i, dx in enumerate((-1.3, 1.2)) if r.random() < .6]
        for l in s.d.get("trigo", ()):                                 # fileiras de trigo seco, com falhas
            a, b_, rx, ry = s.d["lugares"][l]
            for j in range(int(-ry * .8 / .7), int(ry * .8 / .7) + 1):
                for i in range(int(-rx * .8 / .62), int(rx * .8 / .62) + 1):
                    x, y = a + i * .62 + r.uniform(-.12, .12), b_ + j * .7 + r.uniform(-.1, .1)
                    if (i / (rx * .8 / .62)) ** 2 + (j / (ry * .8 / .7)) ** 2 < 1 and s.trilha(x, y) > .7 and mancha(x, y) > .34 and livre(x, y, .3):
                        o.append((r.choice(("capim1", "capim2", "capim2")), x, y))
        bichos = []
        for nome, l, q in s.d["monstros"]:
            a, b_, rx, ry = s.d["lugares"][l]; feitos = []
            for _ in range(400):
                t, e = r.uniform(0, math.tau), math.sqrt(r.random()) * .74; x, y = a + math.cos(t) * rx * e, b_ + math.sin(t) * ry * e
                if len(feitos) < q and s.fora(x, y) < -1 and s.rio(x, y) > 1 and livre(x, y, 1.0) and all(math.hypot(x - i, y - j) > 2.4 for i, j in feitos + [(u, v) for _, u, v in bichos]):
                    feitos.append((x, y))
            bichos += [(nome, *p) for p in feitos]
        bloqueio = s.paredes(); s.conferir(bloqueio, [(x, y) for _, x, y in bichos] + [(b_[0], b_[1] + 1.2) for b_ in baus] + [(x, y + 1) for _, x, y in veios]); 
        if s.morros:                                                    # o pé do paredão barra a passagem em caixas menores, para o herói não entrar na pedra
            bloqueio = bloqueio + s.juntar([[s.fora(i / 2 + .25, j / 2 + .25) <= 1.4 and any(a + 6 < j * 16 + 8 < z - 5 for d in (0, 1) for a, z in s.faces.get(i * 2 + d, ())) for i in range(s.C * 2)] for j in range(s.L * 2)], 16)
        return o, bichos, veios, baus, bloqueio

    def paredes(s):
        """Caixas que fecham a mata: linhas de tiles bloqueados, juntas quando se repetem embaixo."""
        mata = [[s.fora(i + .5, j + .5) > .9 and not (s.lago and (s.rio(i + .5, j + .5) < .1 or s.no_cais(i + .5, j + .5))) for i in range(s.C)] for j in range(s.L)]; s.B = [[mata[j][i] or not s.seco(i + .5, j + .5) for i in range(s.C)] for j in range(s.L)]
        tx, ty = s.d["riacho"]["tronco"] if s.agua else (0, 0); banda = lambda x, y: abs(x - tx) < 2.6 and abs(y - ty) < .5
        s.caixas_baixio = s.juntar([[s.no_baixio(i / 2 + .25, j / 2 + .25) and not s.seco(i / 2 + .25, j / 2 + .25) for i in range(s.C * 2)] for j in range(s.L * 2)], T // 2) if s.lago else []
        if s.lago:
            s.B_baixa = [[mata[j][i] or not (s.seco(i + .5, j + .5) or s.no_baixio(i + .5, j + .5)) for i in range(s.C)] for j in range(s.L)]; banda = s.no_baixio
        s.caixas_agua = s.juntar([[not mata[j // 2][i // 2] and not s.seco(i / 2 + .25, j / 2 + .25) and not banda(i / 2 + .25, j / 2 + .25) for i in range(s.C * 2)] for j in range(s.L * 2)], T // 2) if s.agua or s.lago else []
        return s.juntar(mata, T)

    @staticmethod
    def juntar(B, T):
        L, C = len(B), len(B[0]); abertas, prontas = {}, []
        for j in range(L + 1):
            linhas = set()
            if j < L:
                i = 0
                while i < C:
                    if B[j][i]:
                        k = i
                        while k < C and B[j][k]:
                            k += 1
                        linhas.add((i, k)); i = k
                    else:
                        i += 1
            for q in [q for q in abertas if q not in linhas]:
                prontas.append((q[0], abertas.pop(q), q[1], j))
            for q in linhas:
                abertas.setdefault(q, j)
        return [(x0 * T, y0 * T, (x1 - x0) * T, (y1 - y0) * T) for x0, y0, x1, y1 in prontas]

    def conferir(s, _, pontos):
        """Tudo precisa ser alcançado a pé. No lago, a ilhota só com a água baixa, e o resto sem depender disso."""
        solidos = {(int(x + dx), int(y - .3)) for n, x, y in s.fixos() if n not in RUINAS for dx in ((-RAIO[n] * .6, 0, RAIO[n] * .6) if n in GRANDES else (0,))} | {(i, j) for n, x, y in s.fixos() if n in RUINAS for a, d, w, h in RUINAS[n][2] for i in range(int(x + a / T + .3), int(x + (a + w) / T - .3) + 1) for j in range(int(y - (d + h) / T + .2), int(y - d / T - .1) + 1)}; x, y = s.d["lugares"][s.d["saidas"][0][1]][:2]; fila, visto = deque([(int(x), int(y))]), {(int(x), int(y))}
        def espalhar(B):
          while fila:
            i, j = fila.popleft()
            for u, v in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= u < s.C and 0 <= v < s.L and (u, v) not in visto and not B[v][u] and (u, v) not in solidos:
                    visto.add((u, v)); fila.append((u, v))
        espalhar(s.B); perto = lambda x, y: any((int(x) + a, int(y) + b_) in visto for a in (-1, 0, 1) for b_ in (-1, 0, 1)); alvos = [(n, q[0], q[1]) for n, q in s.d["lugares"].items()] + [("saída " + d, min(s.C - 1, p[0]), min(s.L - 1, p[1])) for d, _, p, _ in s.d["saidas"]] + [("ponto", x, y) for x, y in pontos] + ([("trapiche", (a + c_) / 2, (b_ + d) / 2) for a, b_, c_, d in s.lago["cais"]] + [(n, x, y + .9) for n, x, y in s.textos() if n not in ("lago_amarrado",)] if s.lago else [])
        ruins = [a for a in alvos if not perto(a[1], a[2])]
        if s.lago or "miudos" in s.d:
            caixa = lambda n: RUINAS[n][2] if n in RUINAS else [(-RAIO.get(n, .6) * T * .6, 0, RAIO.get(n, .6) * T * 1.2, 8)]
            em_cima = [(n, round(x, 1), round(y, 1)) for n, x, y in s.fixos() if s.lago or n in GRANDES or n in RUINAS for a, d, w, h in caixa(n) if min(s.trilha(x + (a + w * i / 4) / T, y - (d + h * k / 2) / T, False) for i in range(5) for k in range(3)) < (0 if s.lago else -.3)]
            em_cima = [q for q in em_cima if q[0] not in s.d.get("na_trilha", ())]
            assert not em_cima, ("em cima da trilha", sorted(set(em_cima)))
        if s.lago:
            na_ilha = lambda a: math.dist(a[1:], s.lago["ilha"][:2]) < 5.5
            assert ruins and all(map(na_ilha, ruins)), (s.id, ruins); fila.append((int(x), int(y))); visto.clear(); visto.add(fila[0]); espalhar(s.B_baixa); ruins = [a for a in alvos if not perto(a[1], a[2])]
        assert not ruins, (s.id, ruins)


def paredao(F, sem):
    """Rocha lascada com terra e raiz no alto, musgo escorrido e entulho no pé. Devolve (desenho, x, y)."""
    P = 8; x0, x1 = F[0][0] - 24, F[-1][0] + P + 24; y0 = int(min(y - h for _, y, h in F)) - 26; y1 = int(max(y for _, y, _ in F)) + 22; im = Image.new("RGBA", (x1 - x0, y1 - y0)); px = im.load(); n, f, g = m.base.ruido(sem, 5), m.base.ruido(sem + 1, 2.2), m.base.ruido(sem + 2, 15); pedra = cv.pedras(sem + 3, 34, 25); mi = cv.pedras(sem + 4, 13, 10); L_ = ruinas.LINHA
    GR = [m.base.c(k) for k in ("#8cbb73", "#7fb06c", "#69a062", "#4f8a5a", "#3b6b4c")]; TE = [m.base.c(k) for k in ("#7d6146", "#5f4a3a", "#43352f")]; perfil = {}
    for (xa, ya, ha), (xb, yb, hb) in zip(F, F[1:]):
        for i in range(P): u = i / P; perfil[xa + i - x0] = (ya + (yb - ya) * u - y0, ha + (hb - ha) * u)
    for x, (pe, h) in perfil.items():
        pe += (n(x * .5, 3) - .5) * 5; topo = pe - h; borda = 5 + 7 * n(x, 50) * min(1, h / 40)
        for y in range(int(topo - 5 - 3 * f(x, 90)), int(pe) + 1):
            if not 0 <= y < im.height: continue
            v = (y - topo) / max(1, h)
            if y < topo + borda * (1 + .8 * (f(x * 1.6, 8) > .62)): px[x, y] = GR[min(4, int(1.2 + (y - topo + 4) / 5 + (f(x, y) - .5) * 1.6))]; continue
            if y < topo + borda + 7 * n(x, 70): px[x, y] = TE[0 if f(x, y) > .7 else 1 if f(x, y) > .32 else 2]; continue
            tom, junta, dx, dy = pedra(x + 5 * (n(x, y) - .5), y * 1.05); t2, j2, _, _ = mi(x, y); k = 1.5 + (tom - .5) * 1.7 + v * .9 + dx * .045 + dy * .05 + (n(x, y) - .5) * .9 + (g(x, y) - .5) * .8 + (.5 if j2 < .9 and t2 > .4 else 0)
            px[x, y] = L_ if junta < 1.1 else cv.PEDRA[max(0, min(5, int(k + (1.4 if junta < 2.6 else 0))))]
            if v > .86 and f(x, y) > .5: px[x, y] = cv.PEDRA[5]
        px[x, min(im.height - 1, max(0, int(pe)))] = L_
        for d in range(1, 13):                                          # sombra no chão, em três degraus
            y = int(pe) + d
            if y < im.height and (d < 11 or f(x, d) > .5): px[x, y] = (12, 12, 26, 120 if d < 4 else 80 if d < 8 else 40)
    im = _musgo_do_paredao(im, sem); r_ = random.Random(sem); xs = sorted(perfil)
    for i in range(max(1, len(xs) // 90)):                              # raiz que desce, e pedra que rolou
        x = r_.choice(xs[8:-8] or xs); pe, h = perfil[x]
        if h > 34:
            t = ruinas.tela(im.width, im.height); mata.raiz(t, [(x, pe - h + 2), (x + r_.uniform(-7, 7), pe - h * .6), (x + r_.uniform(-12, 12), pe - h * r_.uniform(.05, .3))], r_.randrange(5, 9), sem + 20 + i, 1.4); im.alpha_composite(ruinas.contorno(t))
    for x in [xs[2], xs[-3]] + [r_.choice(xs) for _ in range(len(xs) // 120)]:
        pe, h = perfil[x]; a = r_.uniform(8, 17); cv.bloco_de_pedra(im, x + r_.uniform(-6, 6), pe - a * .25, a, a * .72, sem + 40 + x % 97)
    return im, x0, y0


def _musgo_do_paredao(im, sem):
    n, f = m.base.ruido(sem + 9, 8), m.base.ruido(sem + 10, 2.4); q = im.load(); o = im.copy().load()
    for y in range(im.height):
        for x in range(im.width):
            if o[x, y][3] == 255 and o[x, y] in cv.PEDRA and n(x, y * .45) + (f(x, y) - .5) * .35 > .74: q[x, y] = ruinas.MUSGO[1 if f(x, y) > .55 else 2]
    return im


def relevo(pasta_regioes, id_, s):
    """Grava os paredões da região, já na cor do bioma, em pedaços de no máximo 640 pixels."""
    P = f"{pasta_regioes}/{id_}"; o = []
    for a in os.listdir(P):
        if a.startswith("morro_"): os.remove(f"{P}/{a}")
    for k, F in enumerate(s.morros):
        im, x, y = paredao(F, s.d["sem"] * 100 + k * 13); im = recolorir(im, s.d["bioma"])
        for i in range(0, im.width, 640):
            z = im.crop((i, 0, min(im.width, i + 640), im.height)); cx = z.getbbox()
            if cx: nome = f"morro_{k}_{i // 640}"; z.crop(cx).save(f"{P}/{nome}.png"); o.append({"art": nome, "x": x + i + cx[0], "y": y + cx[1]})
    return o


def sem_mexer_na_agua(im, feito):
    """O bioma pinta a margem, e não a água."""
    A = {agua.FUNDO, agua.MEIO, agua.RASO, agua.CLARO, agua.ESPUMA, agua.SOMBRA}; p, q = im.convert("RGBA").load(), feito.load()
    for y in range(im.height):
        for x in range(im.width):
            if p[x, y] in A:
                q[x, y] = p[x, y]
    return feito


def riachos(pasta_regioes, id_):
    """Desenha o riacho em pedaços, cada um recortado no seu tamanho. Devolve [{art, x, y, frames}]."""
    s = Regiao(id_); d = s.d.get("riacho"); lista = []
    if s.lago:
        return lagoa(s, f"{pasta_regioes}/{id_}")
    if not d:
        return lista
    qs, x0, y0 = agua.riacho(s.agua, lambda t: d["meia"] * T * (.82 + .30 * min(1, t * 2.2) + .07 * math.sin(t * 31)), 7, [(a * T, b_ * T, q * T) for a, b_, q in d["vaus"]], [(a * T, b_ * T, t) for a, b_, t in d["pedras"]]); P = f"{pasta_regioes}/{id_}"
    for i, a in enumerate(range(0, qs[0].width, 256)):
        q = qs[0].crop((a, 0, min(qs[0].width, a + 256), qs[0].height)).getbbox()
        if x0 + a >= s.C * T or not q or q[3] - q[1] < 2:
            continue
        lista.append({"art": f"riacho{i}", "x": x0 + a, "y": y0 + q[1], "frames": len(qs)})
        for k, im in enumerate(qs):
            z = im.crop((a, q[1], min(im.width, a + 256), q[3])); sem_mexer_na_agua(z, recolorir(z, s.d["bioma"], True)).save(f"{P}/riacho{i}_{k}.png")
    return lista


def lagoa(s, P):
    """O lago em ladrilhos de 256, com quatro quadros: água parada se mexe pouco. Ladrilho vazio não é gravado."""
    F = s.lago["formas"]; x0, y0 = int(min(a - rx for a, _, rx, _ in F) - 2) * T, int(min(b_ - ry for _, b_, _, ry in F) - 2) * T; w, h = int(max(a + rx for a, _, rx, _ in F) + 3) * T - x0, int(max(b_ + ry for _, b_, _, ry in F) + 3) * T - y0; lista = []
    qs = agua.desenhar(w, h, lambda x, y: s.lamina((x + x0) / T, (y + y0) / T), None, s.d["sem"], [(int(a * T) - x0, int(b_ * T) - y0, t) for a, b_, t in s.lago.get("pedras", ())], 7, passo_quadro=2)
    n9 = m.base.ruido(s.d["sem"] + 50, 44); prof = {}
    def afundar(im, ox, oy):                                            # o meio é mais escuro, em duas faixas de borda dura
        p = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if p[x, y] == agua.FUNDO:
                    k = (ox + x) // 2, (oy + y) // 2
                    if k not in prof:
                        u, v = k[0] * 2 / T, k[1] * 2 / T; prof[k] = max((1 - math.hypot((u - a) / rx, (v - b_) / ry)) * min(rx, ry) for a, b_, rx, ry in ((60, 54, 17, 13), (62, 64, 7.4, 8))) + (n9(k[0] * 2, k[1] * 2) - .5) * 3.4
                    if prof[k] > .8:
                        p[x, y] = m.base.c("#0c1a24" if prof[k] > 5.6 else "#122733")
        return lago.turvar(im)
    for a in range(0, w, 256):
        for z in range(0, h, 256):
            cs = [q.crop((a, z, min(w, a + 256), min(h, z + 256))) for q in qs]
            if cs[0].getbbox():
                n = f"lago{len(lista)}"; lista.append({"art": n, "x": x0 + a, "y": y0 + z, "frames": len(cs)}); [afundar(sem_mexer_na_agua(q, recolorir(q, s.d["bioma"], True)), x0 + a, y0 + z).save(f"{P}/{n}_{k}.png") for k, q in enumerate(cs)]
    im, bx, by = lago.baixio([(a * T, b_ * T) for a, b_ in s.lago["baixio"]]); p = im.load()
    for y in range(im.height):                                          # o lodo para onde começa a grama da ilhota e das margens
        for x in range(im.width):
            if p[x, y][3] and s.lamina((x + bx) / T, (y + by) / T) < .06:
                p[x, y] = (0, 0, 0, 0)
    im.save(f"{P}/baixio.png"); return lista


# ------------------------------------------------------------------ biomas: a arte do vale, recolorida
ACESO = {*lago.AMBAR, *ruinas.FOGO}


def recolorir(im, bioma, chao=False, neve=1):
    im = im.convert("RGBA"); p = im.load(); w, h = im.size; memo = {}; a0 = im.copy().load()
    for y in range(h):
        for x in range(w):
            k = p[x, y]
            if not k[3]:
                continue
            if bioma == "lago" and k in ACESO:                          # fogo e vidro aceso guardam a cor
                continue
            verde_ = memo.get(k)
            if verde_ is None:
                H, S, V = colorsys.rgb_to_hsv(k[0] / 255, k[1] / 255, k[2] / 255); H *= 360; planta = 58 < H < 200 and S > .12; amarelo = 38 < H <= 58 and S > .3
                if bioma == "outono":
                    if planta: H, S, V = 18 + (H - 58) * -.02 + V * 26, min(1, S * .72 + .30), min(1, V * 1.12 + .04)
                    if chao and planta: H, S, V = 62 - V * 10, .42, V * .98
                elif bioma == "vento":
                    if planta: H, S, V = 72 + (H - 90) * .22, S * .86, min(1, V * 1.08 + .03)
                elif bioma == "sombra":
                    if planta: H, S, V = 168 + (H - 110) * .22, min(1, S * .74), V * (.66 if chao else .70)
                    elif chao: H, S, V = H - 4, S * .66, V * .56
                    else: S, V = S * .75, V * .80
                elif bioma == "cinza":
                    if planta: H, S, V = 42 + (H - 100) * .05, S * (.62 if chao else .48), V * (.92 if chao else .74)
                    else: S, V = S * .8, V * .90
                elif bioma == "lago":                                  # verde doente e terra encharcada
                    if planta: H, S, V = 128 + (H - 110) * .30, S * (.40 if chao else .46), V * (.54 if chao else .56)
                    elif chao: S, V = S * .48, V * .52
                    elif amarelo or 24 < H <= 38 and V > .62: S, V = S * .52, V * .70
                    else: S, V = S * .74, V * .84
                elif bioma == "neve":
                    if chao and planta: H, S, V = 212, .05 + (1 - V) * .30, min(1, .80 + V * .22)
                    elif planta: H, S, V = (205, .10 + (.9 - min(.9, V)) * .4, min(1, V * 1.28 + .16)) if V > .47 else (178, S * .60, V * .82)
                    else: S, V = S * (.34 if chao else .55), min(1, V * (1.04 if chao else .94))
                q = colorsys.hsv_to_rgb((H % 360) / 360, max(0, min(1, S)), max(0, min(1, V))); verde_ = memo[k] = tuple(round(c * 255) for c in q) + (k[3],)
            p[x, y] = verde_
    if bioma == "neve" and not chao:                                    # neve assentada em cima das coisas
        n = m.base.ruido(5, 3)
        for x in range(w):
            y0 = next((y for y in range(h) if a0[x, y][3]), None)
            if y0 is not None:
                for j in range(1, 2 + int(4 * neve * n(x, 3))):
                    if y0 + j < h and p[x, y0 + j][3]:
                        p[x, y0 + j] = (236, 242, 250, 255) if j < 3 * neve else (196, 212, 232, 255)
    return im


def arte(pasta_regioes, so=None):
    """Uma pasta por bioma, só com o que a região usa."""
    from exportar_unity import sombra as fazer_sombra
    for id_, d in REGIOES.items():
        if so and id_ not in so: continue
        P = f"{pasta_regioes}/{id_}"; os.makedirs(P, exist_ok=True); usados = {n for n, _ in d["mata"] if n not in RUINAS} | {n for _, n, *_ in d["objetos"] if n not in RUINAS} | set(MOITAS) | set(PEDRAS) | set(RASTEIRAS) | {"arvore7"} | ({"taboa"} if "lago" in d or any(n == "taboa" for _, n, *_ in d["objetos"]) else set())
        for n in sorted({n for _, n, *_ in d["objetos"] if n in RUINAS} | {n for n, _ in d["mata"] if n in RUINAS} | {n for n, _ in d.get("miudos", ())} | {f"musgo{q}" for q in (1, 2, 3) if "miudos" in d} | set(d.get("luzes", ())) | {"vulto"} | ({"taverna_luz", "chama", *ESPINHOS} if "lago" in d else set())):
            for q in (n, ruinas.MUDA.get(n), ruinas.APAGA.get(n)):
                if q:
                    ims, _ = ruinas.desenhar(q); [(sem_mexer_na_agua if q == "nascente" else lambda _, feito: feito)(im, im if q in mata.COM_COR else recolorir(im, d["bioma"], neve=3 if im.width > 120 and q not in ("mesa", "mesa_apagada", "plateia", "plateia2", "arvore_bonecas") else 1)).save(f"{P}/{q}{f'_{i}' if RUINAS[q][1] else ''}.png") for i, im in enumerate(ims)] if q not in lago.PLANAS else [im.save(f"{P}/{q}{f'_{i}' if RUINAS[q][1] else ''}.png") for i, im in enumerate(ims)]
            if n not in ("vulto", "pegadas", "cova", "ponte_riacho", "ponte_caida", "pedras_vau", "nascente", "cedro_velho") + lago.PLANAS + mata.PLANAS:
                fazer_sombra(ruinas.desenhar(n)[0][0].width * (.5 if n in ("arvore_bonecas", "arvore_ancia1", "arvore_ancia2", "arco_raiz", "salgueiro", "arvore_seca1", "arvore_seca2", "arvore_seca3") else .3 if n == "gaiola" else .94), "casa" if ruinas.desenhar(n)[0][0].width > 100 else n).save(f"{P}/{n}_sombra.png")
        for n in sorted(usados):
            origem = VALE if os.path.exists(f"{VALE}/{n}.png") or os.path.exists(f"{VALE}/{n}_0.png") else VILA
            for f in sorted(os.listdir(origem)):
                if f.endswith(".png") and (f == n + ".png" or f == n + "_sombra.png" or f == n + "_janela_acesa.png" or f.startswith(n + "_") and f[len(n) + 1:-4].isdigit()):
                    im = Image.open(f"{origem}/{f.replace('gruta', 'gruta_tapada')}")       # longe do vilarejo, as pedras caíram e fecharam a passagem
                    (im if "_sombra" in f or "_janela" in f else recolorir(im, d["bioma"])).save(f"{P}/{f}")
        if id_ == "bosque":
            [(im if n == "cabana_noite" else recolorir(im, d["bioma"])).save(f"{P}/{n}.png") for n, f in bosque.SOLTOS.items() for im in [f()[0]]]
        chao = f"{PROJ}/Art/Tilesets/GrassDirt"
        for f in ("grama_terra", "grama_lisa", "manchas_grama"):
            recolorir(Image.open(f"{chao}/{f}.png"), d["bioma"], True).save(f"{P}/{f}.png")
        if any(n == "moinho" for _, n, *_ in d["objetos"]):
            [Image.open(f"{VILA}/pas_{i}.png").save(f"{P}/pas_{i}.png") for i in range(12)]


def indice():
    o = {}
    for t in json.load(open(f"{m.ORI}/tileset/grama_terra.json"))["tileset_data"]["tiles"]:
        b_, c_ = t["bounding_box"], t["corners"]; o[tuple(c_[i] == "upper" for i in ("NW", "NE", "SW", "SE"))] = b_["y"] // T * 4 + b_["x"] // T
    return o


def exportar(pasta_dados, pasta_regioes, so=None):
    """so: refaz só essas regiões e mantém as outras como estão gravadas."""
    idx = indice(); lista = []; antes = {q["id"]: q for q in json.load(open(f"{pasta_dados}/regions_layout.json"))["regions"]} if so else {}
    for id_ in REGIOES:
        if so and id_ not in so: lista.append(antes[id_]); continue
        s = Regiao(id_); o, bichos, veios, baus, caixas = s.gerar(); d = s.d
        lista.append({"id": id_, "title": d["nome"], "width": s.C * T, "height": s.L * T, "tile": T, "columns": s.C, "rows": s.L, "fullGrass": idx[(True,) * 4], "minLevel": d["nivel"][0], "maxLevel": d["nivel"][1], "tiles": [16 if v == "liso" else 17 if v == "espelhado" else idx[k] for l in s.tiles() for k, v in l],
                      "objects": [{"name": n, "x": round(x * T), "baseY": round(y * T)} for n, x, y in sorted(o, key=lambda q: q[2])], "monsters": [{"name": n, "x": round(x * T), "baseY": round(y * T)} for n, x, y in bichos], "ores": [{"name": n, "x": round(x * T), "baseY": round(y * T)} for n, x, y in veios],
                      "chests": [{"x": round(x * T), "baseY": round(y * T), "coins": c_, "item": i_, "count": q} for x, y, c_, i_, q in baus], "texts": [{"name": n, "x": round(x * T), "baseY": round(y * T)} for n, x, y in s.textos()],
                      "solids": [{"x": x, "y": y, "width": w, "height": h} for x, y, w, h in caixas], "relief": relevo(pasta_regioes, id_, s) if s.morros else [], "gates": [{"to": para, "x": round(p[0] * T), "y": round(p[1] * T), "side": lado, "insideX": round(q_[0] * T), "insideY": round(q_[1] * T)} for para, l, p, lado in d["saidas"] for q_ in [s.dentro(l, p)]],
                      **({"water": riachos(pasta_regioes, id_), "waterSolids": [{"x": x, "y": y, "width": w, "height": h} for x, y, w, h in s.caixas_agua], "logX": round(d["riacho"]["tronco"][0] * T), "logY": round(d["riacho"]["tronco"][1] * T)} if s.agua else {}),
                      **({"water": riachos(pasta_regioes, id_), "waterSolids": [{"x": x, "y": y, "width": w, "height": h} for x, y, w, h in s.caixas_agua], "shoalSolids": [{"x": x, "y": y, "width": w, "height": h} for x, y, w, h in s.caixas_baixio], "shoalX": min(int(p[0] * T) for p in s.lago["baixio"]) - 46, "shoalY": min(int(p[1] * T) for p in s.lago["baixio"]) - 46} if s.lago else {})})
        print(id_, (s.C, s.L), "objetos", len(o), "bichos", len(bichos), "caixas", len(caixas))
    fichas = []
    for n, (_, quadros, solidos, cobre, luz) in RUINAS.items():
        ims, base = ruinas.desenhar(n); fichas.append({"name": n, "sort": ims[0].height - base, "frames": quadros, "covers": cobre, "height": ims[0].height, "width": ims[0].width, "solids": [dict(zip(("x", "y", "width", "height"), q)) for q in solidos], "lightX": luz[0] if luz else 0, "lightY": luz[1] if luz else 0, "light": luz[2] if luz else 0, "lightRadius": luz[3] if luz else 0, "tint": luz[4] if luz and len(luz) > 4 else "", "changesTo": ruinas.MUDA.get(n, ""), "snuffsTo": ruinas.APAGA.get(n, ""), "sound": ruinas.SOM.get(n, "")})
    json.dump({"regions": lista, "ruins": fichas}, open(f"{pasta_dados}/regions_layout.json", "w")); return lista


def previa(q, pasta_arte, arq, zoom=4):
    """O mapa inteiro da região, reduzido."""
    P = f"{pasta_arte}/{q['id']}"; ts = Image.open(f"{P}/grama_terra.png").convert("RGBA"); im = Image.new("RGBA", (q["width"], q["height"])); liso = Image.open(f"{P}/grama_lisa.png").convert("RGBA")
    for i, t in enumerate(q["tiles"]):
        k = q["fullGrass"] if t == 17 else t; im.paste(liso if t == 16 else ts.crop((k % 4 * T, k // 4 * T, k % 4 * T + T, k // 4 * T + T)), (i % q["columns"] * T, i // q["columns"] * T))
    for a in q.get("water", ()):
        z = Image.open(f"{P}/{a['art']}_0.png").convert("RGBA"); x, y = max(0, a["x"]), max(0, a["y"]); im.alpha_composite(z.crop((x - a["x"], y - a["y"], min(z.width, im.width - a["x"]), min(z.height, im.height - a["y"]))), (x, y))
    for a in q.get("relief", ()):
        z = Image.open(f"{P}/{a['art']}.png").convert("RGBA"); x, y = max(0, a["x"]), max(0, a["y"]); im.alpha_composite(z.crop((x - a["x"], y - a["y"], min(z.width, im.width - a["x"]), min(z.height, im.height - a["y"]))), (x, y))
    for o in sorted((o for o in q["objects"] if o["name"] in RUINAS and not RUINAS[o["name"]][2]), key=lambda o: 0) + [o for o in q["objects"] if not (o["name"] in RUINAS and not RUINAS[o["name"]][2])] + [{**b_, "name": "@" + b_["name"]} for b_ in q["monsters"]] + [{**b_, "name": "#"} for b_ in q["chests"]]:
        if o["name"][0] in "@#":
            p = Image.new("RGBA", (40, 40), (220, 40, 40, 255) if o["name"][0] == "@" else (255, 220, 60, 255))
        else:
            f = f"{P}/{o['name']}.png"; p = Image.open(f if os.path.exists(f) else f"{P}/{o['name']}_0.png").convert("RGBA")
        im.alpha_composite(p, (max(0, min(im.width - p.width, round(o["x"] - p.width / 2))), max(0, min(im.height - p.height, round(o["baseY"] - (ruinas.desenhar(o["name"])[1] if o["name"] in RUINAS else p.height)))))) if p.width <= im.width else None
    im.convert("RGB").resize((im.width // zoom, im.height // zoom), Image.LANCZOS).save(arq)
