"""Prepara o som do jogo: corta, iguala e nomeia os efeitos livres, e gera por código o que falta.

Uso: python3 preparar.py <pasta com os pacotes baixados>
A origem de cada pacote está em CREDITOS.md. Os nomes dos efeitos são os do enum Sound, no código.
"""
import array
import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
import wave

TAXA = 44100
AQUI = os.path.dirname(os.path.abspath(__file__))
DESTINO = os.path.join(AQUI, "..", "..", "Jogo", "Assets", "_Project", "Audio")
A, S8, K, C = "art/RPG Sound Pack", "s80", "ken/OGG", "cre"
W = "swi/swishes/swish-%d.wav"
# nome -> (arquivos, volume relativo, segundos no máximo)
EFEITOS = {
    "Swing": ([W % i for i in (1, 2, 3, 4)], .5, .6), "HeavySwing": ([A + "/battle/swing.wav", A + "/battle/swing2.wav", A + "/battle/swing3.wav"], .65, .8),
    "Hit": ([S8 + f"/blade_0{i}.ogg" for i in (1, 2, 3)], .6, .7), "HeavyHit": ([S8 + f"/item_stone_0{i}.ogg" for i in (1, 2, 3)], .85, .8), "Critical": ([f"swc/sword_clash.{i}.ogg" for i in (8, 9)], .7, .9),
    "Block": ([S8 + f"/wood_0{i}.ogg" for i in (1, 2, 3)], .8, .6), "PerfectBlock": ([f"swc/sword_clash.{i}.ogg" for i in (1, 2, 3)], .8, 1.0),
    "Bow": ([W % 9, W % 10], .6, .5), "Crossbow": ([K + "/metalLatch.ogg"], .9, .6), "Knife": ([K + "/knifeSlice.ogg", K + "/knifeSlice2.ogg"], .55, .5),
    "Cast": ([A + "/battle/magic1.wav", A + "/battle/spell.wav"], .55, 1.4), "CastFire": ([S8 + f"/spell_fire_0{i}.ogg" for i in (1, 2, 3)], .6, 1.4), "CastWater": ([A + "/inventory/bubble2.wav", A + "/inventory/bubble3.wav"], .75, 1.2),
    "Impact": ([S8 + "/spell_01.ogg", S8 + "/spell_02.ogg"], .75, 1.6), "ImpactFire": ([S8 + f"/spell_fire_0{i}.ogg" for i in (4, 5, 6)], .85, 1.8), "ImpactWater": ([C + "/burble_01.ogg", C + "/burble_02.ogg"], .85, 1.4),
    "HeroHurt": ([A + "/inventory/cloth-heavy.wav", K + "/dropLeather.ogg"], .9, .5), "HeroFall": ([K + "/dropLeather.ogg"], 1, .8), "Dodge": ([K + f"/cloth{i}.ogg" for i in (1, 2, 3)], .5, .5),
    "Eat": ([C + f"/eat_0{i}.ogg" for i in (1, 2, 3, 4)], .5, .5), "StepGrass": ([f"foot/Fantozzi-footsteps/ogg/Fantozzi-Sand{i}.ogg" for i in ("L1", "R1", "L2", "R2", "L3", "R3")], .2, .4), "StepStone": ([f"foot/Fantozzi-footsteps/ogg/Fantozzi-Stone{i}.ogg" for i in ("L1", "R1", "L2", "R2", "L3", "R3")], .24, .4),
    "Mine": ([S8 + f"/metal_0{i}.ogg" for i in (1, 2, 3)], .55, .6), "RockBreak": ([S8 + f"/stones_0{i}.ogg" for i in (1, 2, 3, 4)], .85, 1.2), "Pick": ([S8 + f"/item_misc_0{i}.ogg" for i in (1, 2, 3)], .5, .6),
    "Coins": ([K + "/handleCoins.ogg", K + "/handleCoins2.ogg"], .6, .9), "Door": ([K + "/doorOpen_1.ogg", K + "/doorOpen_2.ogg"], .6, 1.0), "Click": ([K + "/metalClick.ogg"], .3, .2), "Page": ([K + f"/bookFlip{i}.ogg" for i in (1, 2, 3)], .5, .7), "Bag": ([K + "/handleSmallLeather.ogg", K + "/handleSmallLeather2.ogg"], .7, .6),
    "Forge": ([S8 + "/metal_01.ogg", "swc/sword_clash.5.ogg", S8 + "/metal_02.ogg"], .7, 1.0), "Smelt": ([S8 + "/spell_fire_07.ogg"], .6, 1.8), "Plant": ([S8 + "/item_misc_05.ogg", K + "/cloth4.ogg"], .5, .6), "Harvest": ([K + "/clothBelt.ogg", K + "/clothBelt2.ogg"], .6, .6),
    "Chest": ([K + "/creak2.ogg"], .7, 1.2), "Slam": ([S8 + "/stones_01.ogg", S8 + "/stones_03.ogg"], 1, 1.4), "Claw": ([W % 12, W % 13], .7, .6),
    "SlimeVoice": ([A + f"/NPC/slime/slime{i}.wav" for i in (1, 2, 3, 4)], .5, .9), "SlimeDeath": ([S8 + "/creature_slime_03.ogg", S8 + "/creature_slime_04.ogg"], .7, 1.2), "FungusVoice": ([C + "/weird_01.ogg", C + "/weird_02.ogg"], .5, .9), "FungusBurst": ([C + "/spit_01.ogg", C + "/spit_02.ogg", C + "/spit_03.ogg"], .75, .9), "FungusDeath": ([S8 + "/creature_die_01.ogg"], .6, 1.2),
    "TrollVoice": ([C + f"/troll_0{i}.ogg" for i in (1, 2, 3)], .8, 1.6), "TrollDeath": ([S8 + "/creature_roar_01.ogg"], .9, 2.2), "RootVoice": ([K + "/creak1.ogg", K + "/creak3.ogg"], .85, 1.2), "RootDeath": ([A + "/NPC/ogre/ogre3.wav"], .8, 1.8),
    "WolfVoice": ([S8 + "/creature_monster_01.ogg", S8 + "/creature_monster_02.ogg"], .7, 1.1), "WolfHowl": ([C + "/howl.ogg"], .7, 3), "WolfDeath": ([S8 + "/creature_hurt_01.ogg", S8 + "/creature_hurt_02.ogg"], .8, 1.4), "GhostVoice": ([A + f"/NPC/shade/shade{i}.wav" for i in (1, 2, 3, 4)], .55, 1.8), "GhostDeath": ([C + "/scream_01.ogg"], .5, 2),
}
MUSICAS = {
    "tema": ("explo/Exploration Theme/Exploration Theme.ogg", .5), "vale": ("jrpg4/Calm1 - A Place I Call Home.ogg", .42), "vila": ("jrpg2/Town1 - Home Town.ogg", .42), "noite": ("jrpg1/Exploration4 - Prairie Nights.ogg", .4), "interior": ("jrpg4/Calm6 - Innocence.ogg", .4),
    "caverna": ("cav2/a.ogg", .5), "ruina": ("cav/a.ogg", .5), "combate": ("bat2/a.ogg", .45), "gotas": ("cav3/a.ogg", .3),
}


def ler(arquivo):
    """Qualquer formato -> lista de amostras de -1 a 1, em mono."""
    with tempfile.TemporaryDirectory() as t:
        w = f"{t}/a.wav"; subprocess.run(["gst-launch-1.0", "-q", "filesrc", f"location={os.path.abspath(arquivo)}", "!", "decodebin", "!", "audioconvert", "!", "audioresample", "!", f"audio/x-raw,format=S16LE,channels=1,rate={TAXA}", "!", "wavenc", "!", "filesink", f"location={w}"], check=True, stderr=subprocess.DEVNULL)
        with wave.open(w) as f:
            a = array.array("h"); a.frombytes(f.readframes(f.getnframes()))
    return [v / 32768 for v in a]


def gravar(nome, s, volume):
    pico = max(1e-6, max(abs(v) for v in s)); a = array.array("h", (int(max(-1, min(1, v / pico * volume)) * 32000) for v in s))
    with wave.open(f"{DESTINO}/Sfx/{nome}.wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(TAXA); f.writeframes(a.tobytes())


def aparar(s, maximo):
    """Tira o silêncio do começo e do fim e encurta com uma saída suave."""
    limiar = max(abs(v) for v in s) * .02; i = next(k for k, v in enumerate(s) if abs(v) > limiar); j = next(k for k in range(len(s) - 1, -1, -1) if abs(s[k]) > limiar); s = s[max(0, i - 60):j + 1][:int(maximo * TAXA)]; n = min(len(s), int(.05 * TAXA))
    for k in range(n):
        s[-1 - k] *= k / n
    return s


# ------------------------------------------------------------------ gerados por código
def sino(freq, dur, forca=1.0):
    """Nota de sino: parciais que somem cada uma no seu tempo."""
    n = int(dur * TAXA); return [forca * min(1, i / 200) * sum(a * math.sin(2 * math.pi * freq * m * i / TAXA) * math.exp(-i / TAXA * d) for m, a, d in ((1, .6, 3.2), (2.01, .25, 5), (3.02, .12, 8), (5.4, .06, 13))) for i in range(n)]


def somar(partes, dur):
    s = [0.0] * int(dur * TAXA)
    for t, p in partes:
        k = int(t * TAXA)
        for i, v in enumerate(p):
            if k + i < len(s):
                s[k + i] += v
    return s


def subir_de_nivel():
    return somar([(i * .085, sino(f, 1.5, .8 + i * .05)) for i, f in enumerate((392, 493.9, 587.3, 784, 987.8, 1174.7))] + [(.5, sino(1568, 1.4, .4))], 2.1)


def em_volta(s, emenda):
    """Fecha o laço: mistura o fim com o começo, para não haver tranco."""
    n = int(emenda * TAXA); o = s[:-n]
    for i in range(n):
        k = i / n; o[i] = s[i] * k + s[len(s) - n + i] * (1 - k)
    return o


def ruido_filtrado(dur, corte, r):
    s, y, z = [], 0.0, 0.0
    for _ in range(int(dur * TAXA)):
        y += corte * (r.uniform(-1, 1) - y); z += corte * (y - z); s.append(z)
    return s


def carga():
    """Zumbido da magia: três vozes que batem entre si, com um fio agudo por cima. Em laço de 2 s."""
    dur = 2.0; n = int(dur * TAXA)                                     # frequências inteiras por segundo: o laço fecha sozinho
    return [.5 * math.sin(2 * math.pi * 110 * t) + .35 * math.sin(2 * math.pi * 110.5 * t) + .3 * math.sin(2 * math.pi * 165 * t + math.sin(2 * math.pi * 6 * t)) + .10 * math.sin(2 * math.pi * 880 * t) * (.5 + .5 * math.sin(2 * math.pi * 7 * t)) for t in (i / TAXA for i in range(n))]


def rio():
    r = random.Random(5); a, b_ = ruido_filtrado(9, .09, r), ruido_filtrado(9, .30, r); s = [v * 1.0 + w * .35 * (.6 + .4 * math.sin(i / TAXA * 1.7) * math.sin(i / TAXA * .9)) for i, (v, w) in enumerate(zip(a, b_))]
    return em_volta(s, 1)


def grilos():
    """Noite: três grilos em distâncias diferentes, cada um com o próprio compasso, e vento baixo."""
    r = random.Random(8); dur = 13; s = [v * .5 for v in ruido_filtrado(dur, .02, r)]; pico = max(abs(v) for v in s); s = [v / pico * .22 for v in s]
    for freq, forca, passo, pulsos in ((4300, .16, .92, 3), (4900, .08, 1.37, 4), (3850, .06, 2.1, 5)):
        t = r.uniform(0, .6)
        while t < dur - 1:
            if r.random() < .86:
                for p in range(pulsos):
                    k = int((t + p * .045) * TAXA); m = int(.032 * TAXA)
                    for i in range(m):
                        if k + i < len(s):
                            s[k + i] += forca * math.sin(math.pi * i / m) ** 2 * math.sin(2 * math.pi * freq * i / TAXA)
            t += passo * r.uniform(.94, 1.08)
    return em_volta(s, 1)


def passaros():
    """Dia: piados espaçados, de três pássaros, sobre um vento quase parado."""
    r = random.Random(3); dur = 25; s = ruido_filtrado(dur, .015, r); pico = max(abs(v) for v in s); s = [v / pico * .13 for v in s]; t = .6
    while t < dur - 2.2:
        base, forca = r.choice(((2600, .26), (3400, .16), (2100, .14))); notas = r.randint(2, 6)
        for q in range(notas):
            m = int(r.uniform(.05, .13) * TAXA); k = int(t * TAXA); f0 = base * r.uniform(.9, 1.18); f1 = f0 * r.choice((.8, 1.12, 1.3)); fase = 0.0
            for i in range(m):
                u = i / m; fase += 2 * math.pi * (f0 + (f1 - f0) * u) / TAXA
                if k + i < len(s):
                    s[k + i] += forca * math.sin(math.pi * u) ** 1.4 * (math.sin(fase) + .18 * math.sin(2 * fase))
            t += m / TAXA + r.uniform(.03, .11)
        t += r.uniform(.7, 3.1)
    return em_volta(s, 1)


def eclipse():
    """Vibração grave que cresce, some por um instante e explode."""
    r = random.Random(2); n = int(2.4 * TAXA); s = []; fase = y = 0.0
    for i in range(n):
        t = i / TAXA; y += .06 * (r.uniform(-1, 1) - y)
        if t < 1.1:
            fase += 2 * math.pi * (45 + 60 * (t / 1.1) ** 2) / TAXA; s.append((t / 1.1) ** 1.5 * (.6 * math.sin(fase) + .25 * math.sin(fase * 3.01) + y * .8))
        elif t < 1.2:
            s.append(0.0)
        else:
            u = t - 1.2; fase += 2 * math.pi * (30 + 70 * math.exp(-u * 6)) / TAXA; s.append(math.exp(-u * 2.6) * (1.1 * math.sin(fase) + y * 3.2))
    return s


def regar():
    r = random.Random(4); s = ruido_filtrado(.75, .42, r); n = len(s); return [v * math.sin(math.pi * i / n) ** .6 * (.65 + .35 * r.random()) for i, v in enumerate(s)]


GERADOS = {"LevelUp_1": (subir_de_nivel, .6), "Charge_1": (carga, .3), "Eclipse_1": (eclipse, .95), "Water_1": (regar, .45), "River_1": (rio, .5), "Night_1": (grilos, .5), "Birds_1": (passaros, .5)}


def principal(origem):
    os.makedirs(DESTINO + "/Sfx", exist_ok=True); os.makedirs(DESTINO + "/Music", exist_ok=True)
    for n, (arquivos, volume, maximo) in EFEITOS.items():
        for i, a in enumerate(arquivos):
            gravar(f"{n}_{i + 1}", aparar(ler(f"{origem}/{a}"), maximo), volume)
    for n, (f, volume) in GERADOS.items():
        gravar(n, f(), volume)
    import sombrio; sombrio.exportar(origem)                           # usa este módulo: importa só na hora
    volumes = {}
    for n, (a, alvo) in MUSICAS.items():
        shutil.copyfile(f"{origem}/{a}", f"{DESTINO}/Music/{n}.ogg"); s = ler(f"{origem}/{a}"); rms = math.sqrt(sum(v * v for v in s[::7]) / (len(s) / 7)); volumes[n] = round(min(1, alvo * .22 / max(rms, .01)), 3)
    json.dump(volumes, open(DESTINO + "/../Editor/ValleyRoad/music_volumes.json", "w"), indent=1); print(volumes)


if __name__ == "__main__":
    principal(sys.argv[1])
