using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using EnchantedVale.Story;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using Motion = EnchantedVale.Combat.Motion;

namespace EnchantedVale.EditorTools
{
    /// <summary>Grutas e as criaturas delas. Desenho, paredes e posições vêm de Arte/pixellab/caverna.py.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string CaveArt = Root + "/Art/Environments/Cave", MonsterArt = Root + "/Art/Characters/Monsters", EffectArt = Root + "/Art/Effects";
        const string CaveLayoutPath = Root + "/Editor/ValleyRoad/cave_layout.json";
        // canto de cada gruta na cena, longe dos mapas e entre si
        static readonly Dictionary<string, Vector2> CavePlaces = new() { ["gruta"] = new Vector2(220f, 0f), ["ruina"] = new Vector2(270f, 0f) };

        [Serializable] class CaveList { public CaveLayout[] caves; }
        [Serializable] class CaveLayout { public string name; public float width, height, exitX, exitY; public CaveBox[] solids; public CaveSpot[] objects, monsters, beams, life; }
        [Serializable] class CaveBox { public float x, y, width, height; }
        [Serializable] class CaveSpot { public string name; public float x, baseY; }

        static CaveLayout[] LoadCaves() => JsonUtility.FromJson<CaveList>(File.ReadAllText(CaveLayoutPath)).caves;
        static Rect[] CaveAreas() => LoadCaves().Select(AreaOf).ToArray();
        static Rect AreaOf(CaveLayout cave) => new(CavePlaces[cave.name], new Vector2(cave.width, cave.height) / Ppu);

        static Vector3 PointIn(CaveLayout cave, float x, float y)
        {
            var place = CavePlaces[cave.name];
            return new Vector3(place.x + x / Ppu, place.y + (cave.height - y) / Ppu);
        }

        static void BuildCaves(PlayerController hero, GameTime time, ScreenFader fader)
        {
            var library = Effects();
            var caves = LoadCaves();
            foreach (var cave in caves)
            {
                var root = new GameObject("Cave " + cave.name).transform;
                BuildCaveShell(root, cave);
                foreach (var o in cave.objects) BuildCaveObject(root, o.name, PointIn(cave, o.x, o.baseY), hero, time);
                BuildCaveLife(root, cave, time);
                for (int i = 0; i < cave.beams.Length; i++) BuildBeam(root, $"feixe_{cave.name}_{i}", PointIn(cave, cave.beams[i].x, cave.beams[i].baseY));
                for (int i = 0; i < cave.monsters.Length; i++) BuildMonster(root, cave.monsters[i].name, PointIn(cave, cave.monsters[i].x, cave.monsters[i].baseY), AreaOf(cave), hero, time, library, i);
            }

            // o brinquedo da missão 5, entre as velas do salão da esquerda
            var horse = Spot(GameObject.Find("Cave gruta").transform, "cavalinho", PointIn(caves[0], 209f, 392f), new Vector2(30f, 14f));
            var toy = NewSprite("Toy", ArtImporter.ImportSingle(FarmingArt + "/chao_cavalinho.png", 0.5f, 1f), 0);
            toy.transform.SetParent(horse.transform, false);
            SetReferences(AddDialogue(horse, 30f, "Olhar"), ("dialogue", TextFor("cavalinho")));
            During(horse, string.Empty, "Cavalinho");

            var mouth = layout.objects.First(o => o.name == "gruta");
            var (first, deep) = (caves[0], caves[1]);
            ConnectCave(null, "Cave Entrance", ToWorld(mouth.x, mouth.baseY - 4), new Vector2(34f, 14f), 68f, "Entrar na gruta", ToWorld(mouth.x, mouth.baseY + 14), first, "Sair da gruta", fader);
            // por enquanto, a ruína serve só para testar as criaturas grandes
            var stairs = first.objects.First(o => o.name == "escada");
            var top = PointIn(first, stairs.x, stairs.baseY);
            ConnectCave(null, "Ruin Stairs", top + Vector3.up * (13f / Ppu), new Vector2(46f, 40f), 44f, "Descer", top + Vector3.down * 0.7f, deep, "Subir", fader);
            foreach (var part in new[] { GameObject.Find("Ruin Stairs"), GameObject.Find("Cave gruta").transform.Find("escada").gameObject }) part.AddComponent<OnlyInTest>();

            SetReferences(hero.GetComponent<HeroCombat>(), ("time", time), ("fader", fader), ("wakePlace", GameObject.Find("House Inside Arrival").transform));
            var lamp = Glow(hero.transform, "Cave Lamp", hero.transform.position + Vector3.up * 0.8f, new Color(1f, 0.8f, 0.56f), 0.8f, 5.5f);
            lamp.shadowIntensity = 0.72f;
            lamp.shadowsEnabled = true;
            SetNumbers(lamp.gameObject.AddComponent<FireFlicker>(), ("amount", 0.05f));
            lamp.enabled = false;
        }

        static void BuildCaveShell(Transform root, CaveLayout cave)
        {
            var back = NewSprite("Background", ArtImporter.ImportSingle($"{CaveArt}/{cave.name}_fundo.png"), -100);
            back.transform.SetParent(root, false);
            back.transform.position = PointIn(cave, cave.width / 2f, cave.height / 2f);
            var walls = new GameObject("Walls");
            walls.transform.SetParent(root, false);
            foreach (var s in cave.solids)
            {
                var box = walls.AddComponent<BoxCollider2D>();
                box.size = new Vector2(s.width, s.height) / Ppu;
                box.offset = PointIn(cave, s.x + s.width / 2f, s.y + s.height / 2f);
            }
        }

        /// <summary>Liga uma passagem de fora à saída da gruta, nos dois sentidos.</summary>
        static void ConnectCave(Transform parent, string name, Vector3 place, Vector2 area, float promptHeight, string enter, Vector3 outsidePlace, CaveLayout cave, string leave, ScreenFader fader)
        {
            var outside = Marker(name + " Outside", outsidePlace);
            var inside = Marker(name + " Inside", PointIn(cave, cave.exitX, cave.exitY));
            Door(Spot(parent, name, place, area), enter, inside, Vector2.up, fader, promptHeight);
            var exit = PointIn(cave, cave.exitX, cave.exitY + 26f);
            var root = GameObject.Find("Cave " + cave.name).transform;
            Door(Spot(root, name + " Exit", exit, new Vector2(60f, 20f)), leave, outside, Vector2.down, fader, 4f);
            Glow(root, "Daylight", exit, new Color(1f, 0.86f, 0.62f), 0.8f, 4.5f);
        }

        /// <summary>Feixe que entra por uma fresta do teto e a mancha de luz no chão.</summary>
        /// <summary>Raios de sol que terminam na poça de luz pintada no chão, com poeira descendo dentro deles.</summary>
        static void BuildBeam(Transform root, string art, Vector3 ground)
        {
            const float poolX = 80f / 232f, poolY = 30f; // onde a poça fica no desenho
            var beam = NewSprite("Light Beam", ArtImporter.ImportSingle($"{CaveArt}/{art}.png", poolX, poolY), 15);
            var dust = Enumerable.Range(0, 12).Select(i => ArtImporter.ImportSingle($"{CaveArt}/poeira_{i:00}.png", poolX, poolY)).ToArray();
            var motes = NewSprite("Light Dust", dust[0], 16);
            foreach (var layer in new[] { beam, motes })
            {
                layer.sharedMaterial = unlit;
                layer.transform.SetParent(root, false);
                layer.transform.position = ground;
            }
            Animate(motes.gameObject, dust, 4f);
            Glow(root, "Beam Light", ground, new Color(1f, 0.82f, 0.54f), 1.15f, 6f);
        }

        static void BuildCaveObject(Transform root, string name, Vector3 position, PlayerController hero, GameTime time)
        {
            const float sortLine = 4f;
            bool candles = name == "velas";
            var sprite = NewSprite(name, ArtImporter.ImportSingle($"{CaveArt}/{name}{(candles ? "_0" : "")}.png", 0.5f, sortLine), name == "escada" ? -60 : 0);
            sprite.transform.SetParent(root, false);
            sprite.transform.position = position;
            if (candles)
            {
                Animate(sprite.gameObject, Enumerable.Range(0, 4).Select(i => ArtImporter.ImportSingle($"{CaveArt}/velas_{i}.png", 0.5f, sortLine)).ToArray(), 7f, 0f);
                Glow(sprite.transform, "Candle Light", position + Vector3.up * 0.5f, new Color(1f, 0.62f, 0.26f), 1.15f, 4.4f).gameObject.AddComponent<FireFlicker>();
                return;
            }
            if (name == "escada") return;
            float half = sprite.sprite.rect.width / 2f - 5f;
            AddBox(sprite.gameObject, new Rect(-half, 0f, half * 2f, 10f), sortLine);
            if (name.StartsWith("estatua") || name is "coluna1" or "coluna2" or "coluna3") AddCaster(sprite);
            if (name.StartsWith("minerio")) BuildNode(sprite.gameObject, name, hero, time);
            if (name == "bau") BuildChest(root, sprite, position, "CaveChest1", 40, MushroomItem(), 5);
        }

        static void BuildNode(GameObject rock, string name, PlayerController hero, GameTime time)
        {
            var (item, count, blows, experience) = name switch { "minerio_cobre" => (CopperOre(), 2, 4, 6), "minerio_ferro" => (IronOre(), 2, 6, 10), _ => (StoneItem(), 3, 3, 3) };
            var node = rock.AddComponent<ResourceNode>();
            SetReferences(node, ("item", item), ("hero", hero), ("time", time));
            var data = new SerializedObject(node);
            data.FindProperty("count").intValue = count;
            data.FindProperty("blows").intValue = blows;
            data.FindProperty("experience").intValue = experience;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Galhos e pedras soltas, para apanhar com a mão. Voltam depois de alguns dias, então o conserto do telhado nunca fica impossível.</summary>
        static void Gather(PlayerController hero, GameTime time, string art, ItemData item, params Vector3[] places) => Gather(null, null, hero, time, art, item, places);

        /// <param name="glow">Cor da luzinha de quem brilha no escuro.</param>
        static void Gather(Transform root, Color? glow, PlayerController hero, GameTime time, string art, ItemData item, params Vector3[] places)
        {
            foreach (var place in places)
            {
                var piece = NewSprite("chao_" + art, ArtImporter.ImportSingle($"{FarmingArt}/chao_{art}.png", 0.5f, 2f), 0);
                piece.transform.SetParent(root, false);
                piece.transform.position = Snap(place);
                if (glow is { } shine) Glow(piece.transform, "Shine", piece.transform.position + Vector3.up * 0.3f, shine, 0.8f, 2.2f);
                var reach = piece.gameObject.AddComponent<BoxCollider2D>();
                reach.isTrigger = true;
                reach.size = new Vector2(0.8f, 0.5f);
                var node = piece.gameObject.AddComponent<ResourceNode>();
                SetReferences(node, ("item", item), ("hero", hero), ("time", time), ("prompt", AddPrompt(piece.gameObject, 26f)));
                var data = new SerializedObject(node);
                data.FindProperty("count").intValue = 1;
                data.FindProperty("byHand").boolValue = true;
                data.ApplyModifiedPropertiesWithoutUndo();
            }
        }

        /// <param name="id">Estável: vai para o jogo salvo.</param>
        static void BuildChest(Transform root, SpriteRenderer sprite, Vector3 position, string id, int coins, ItemData item, int count)
        {
            var reach = Spot(root, "Chest", position + Vector3.down * (3f / Ppu), new Vector2(34f, 22f));
            var chest = reach.AddComponent<TreasureChest>();
            SetReferences(chest, ("item", item), ("image", sprite), ("opened", ArtImporter.ImportSingle(CaveArt + "/bau_aberto.png", 0.5f, 4f)), ("prompt", AddPrompt(reach, 46f)));
            var data = new SerializedObject(chest);
            data.FindProperty("id").stringValue = id;
            data.FindProperty("coins").intValue = coins;
            data.FindProperty("count").intValue = count;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        // ---------------------------------------------------------------- criaturas
        // nome, altura da barra de vida e tamanho do corpo no chão, em pixels
        static readonly Dictionary<string, (string label, float bar, float body)> Shapes = new()
        {
            ["slime"] = ("Slime", 27f, 20f), ["fungo"] = ("Living Fungus", 34f, 20f), ["troll"] = ("Troll", 104f, 42f),
            ["enraizado"] = ("Rooted", 104f, 34f), ["fantasma"] = ("Ghost", 92f, 20f), ["lobisomem"] = ("Werewolf", 82f, 28f), ["afogado"] = ("Drowned", 80f, 24f), ["sineiro"] = ("Bell Ringer", 112f, 34f), ["galhos"] = ("Branch Beast", 82f, 34f), ["zeladora"] = ("Caretaker", 108f, 24f), ["metrius"] = ("Metrius", 204f, 30f), ["fellen"] = ("Fellen", 150f, 30f),
            ["dhormyn"] = ("Dhormyn", 200f, 46f), ["fyxes"] = ("Fyxes", 236f, 34f), ["aluzius"] = ("Aluzius", 210f, 30f), ["borius"] = ("Borius", 226f, 44f),
        };

        // célula, pés, passada e onde começa cada movimento: gravado por Arte/pixellab/exportar_unity.py
        const string SheetsPath = Root + "/Editor/ValleyRoad/monster_sheets.json";
        [Serializable] class SheetList { public MonsterSheet[] monsters; }
        [Serializable] class MonsterSheet { public string name; public int width, height, feet; public float stride; public SheetMotion[] motions; }
        [Serializable] class SheetMotion { public string name; public int first, count; }

        static readonly Dictionary<string, Motion> MotionNames = new()
        {
            ["disfarce"] = Motion.Disguise, ["acordar"] = Motion.Wake, ["parado"] = Motion.Idle, ["andar"] = Motion.Walk, ["sumir"] = Motion.Vanish, ["aviso"] = Motion.Warn, ["aviso2"] = Motion.Warn2, ["golpe2"] = Motion.Strike2, ["aviso3"] = Motion.Warn3, ["golpe3"] = Motion.Strike3,
            ["golpe"] = Motion.Strike, ["salto"] = Motion.Strike, ["cansado"] = Motion.Tired, ["pouso"] = Motion.Tired, ["tonto"] = Motion.Dazed, ["morte"] = Motion.Death, ["dano"] = Motion.Pain,
        };

        static MonsterSheet SheetOf(string name) => JsonUtility.FromJson<SheetList>(File.ReadAllText(SheetsPath)).monsters.First(m => m.name == name);

        static void SetMotions(SerializedObject enemy, MonsterSheet sheet)
        {
            var list = enemy.FindProperty("motions");
            list.arraySize = Enum.GetValues(typeof(Motion)).Length;
            for (int i = 0; i < list.arraySize; i++) list.GetArrayElementAtIndex(i).FindPropertyRelative("count").intValue = 0;
            foreach (var motion in sheet.motions)
            {
                var range = list.GetArrayElementAtIndex((int)MotionNames[motion.name]);
                range.FindPropertyRelative("first").intValue = motion.first;
                range.FindPropertyRelative("count").intValue = motion.count;
            }
            enemy.FindProperty("stride").floatValue = sheet.stride;
        }

        static Enemy BuildMonster(Transform root, string name, Vector3 position, Rect area, PlayerController hero, GameTime time, EffectLibrary library, int index)
        {
            var shape = Shapes[name];
            var sheet = SheetOf(name);
            var frames = ArtImporter.ImportSheet($"{MonsterArt}/{name}.png", sheet.width, new Vector2(0.5f, sheet.feet / (float)sheet.height), sheet.height);
            var go = NewSprite(shape.label, frames[0], 0).gameObject;
            go.transform.SetParent(root, false);
            go.transform.position = position;
            var body = go.AddComponent<Rigidbody2D>();
            body.gravityScale = 0f;
            body.freezeRotation = true;
            body.interpolation = RigidbodyInterpolation2D.Interpolate;
            body.mass = shape.body / 20f;
            var feet = go.AddComponent<CapsuleCollider2D>();
            feet.direction = CapsuleDirection2D.Horizontal;
            feet.size = new Vector2(shape.body, shape.body * 0.5f) / Ppu;
            feet.offset = new Vector2(0f, 3f) / Ppu;
            feet.sharedMaterial = SlipperyMaterial();
            feet.isTrigger = name == "fantasma"; // atravessa paredes

            var shadow = NewSprite("Shadow", ArtImporter.ImportSingle($"{MonsterArt}/{name}_sombra.png"), -40);
            shadow.transform.SetParent(go.transform, false);
            shadow.transform.localPosition = new Vector3(3f, 1f) / Ppu;
            SpriteRenderer Bar(string art, float pivotX, float x, int order)
            {
                var bar = NewSprite(art, ArtImporter.ImportSingle($"{MonsterArt}/{art}.png", pivotX), order);
                bar.sharedMaterial = unlit;
                bar.transform.SetParent(go.transform, false);
                bar.transform.localPosition = new Vector3(x, shape.bar) / Ppu;
                bar.enabled = false;
                return bar;
            }
            var bar = Bar("barra", 0.5f, 0f, 8);
            var fill = Bar("barra_cheia", 0f, -10f, 9);

            SpriteRenderer Digit(float x)
            {
                var digit = NewSprite("Level Digit", library.digits[0], 9);
                digit.sharedMaterial = unlit;
                digit.transform.SetParent(go.transform, false);
                digit.transform.localPosition = new Vector3(x, shape.bar) / Ppu;
                digit.enabled = false;
                return digit;
            }

            Enemy enemy = name switch
            {
                "slime" => go.AddComponent<Slime>(), "fungo" => go.AddComponent<LivingFungus>(), "fantasma" => go.AddComponent<Ghost>(),
                "lobisomem" => go.AddComponent<Werewolf>(), "afogado" => go.AddComponent<Drowned>(), "sineiro" => go.AddComponent<BellRinger>(), "galhos" => go.AddComponent<BranchBeast>(), "zeladora" => go.AddComponent<Caretaker>(), "metrius" => go.AddComponent<Metrius>(), "fellen" => go.AddComponent<Fellen>(), "dhormyn" or "fyxes" or "aluzius" or "borius" => go.AddComponent<Warlord>(), _ => go.AddComponent<Brute>()
            };
            SetReferences(enemy, ("data", KindOf(name)), ("hero", hero), ("time", time), ("shadow", shadow), ("bar", bar), ("barFill", fill), ("effects", library));
            var data = new SerializedObject(enemy);
            SetArray(data.FindProperty("frames"), frames);
            SetMotions(data, sheet);
            data.FindProperty("area").rectValue = area;
            // os pequenos variam de nível, para a gruta não ser toda igual
            data.FindProperty("level").intValue = KindOf(name).Level + (name is "slime" or "fungo" ? index % 2 : 0);
            SetArray(data.FindProperty("levelDigits"), Digit(-21f), Digit(-17f), Digit(-13f));
            // um em cada três pequenos some à noite
            data.FindProperty("presence").enumValueIndex = (int)(name is "slime" or "fungo" && index % 3 == 2 ? Presence.Day : Presence.Always);
            if (name == "enraizado") data.FindProperty("disguised").boolValue = true;
            if (name == "troll")
            {
                data.FindProperty("shakesGround").boolValue = true;
                data.FindProperty("strikeDistance").floatValue = 2f;
                data.FindProperty("strikeForward").floatValue = 1.6f;
                data.FindProperty("strikeRadius").floatValue = 1.7f;
                data.FindProperty("windupSeconds").floatValue = 0.95f;
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            if (name == "fungo") AddSpores(go, enemy);
            return enemy;
        }

        static void AddSpores(GameObject go, Enemy fungus)
        {
            var frames = Enumerable.Range(0, 6).Select(i => ArtImporter.ImportSingle($"{MonsterArt}/esporos_{i}.png")).ToArray();
            var cloud = NewSprite("Spores", frames[0], 5);
            cloud.transform.SetParent(go.transform, false);
            cloud.transform.localPosition = new Vector3(0f, 14f) / Ppu;
            cloud.enabled = false;
            SetReferences(fungus, ("cloud", cloud));
            var data = new SerializedObject(fungus);
            SetArray(data.FindProperty("cloudFrames"), frames);
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static EnemyData KindOf(string name) => name switch
        {
            // lodo: a lâmina atravessa sem machucar muito, a água dilui
            "slime" => EnemyKind("Slime", (Sfx.SlimeMurmur, Sfx.SlimeWarn, Sfx.SlimeLeap, Sfx.SlimeVoice, Sfx.SlimeDeath, Sfx.None), "Slime", 1, 12, 44f, 10f, false, 2.2f, 4.2f, 7f, 0.35f, 5.5f, Feels((DamageKind.Water, 1.7f), (DamageKind.Physical, 0.75f)), (SlimeGoo(), 0.8f), (SlimeGoo(), 0.25f)),
            // carne de cogumelo: queima fácil e bebe a água
            "fungo" => EnemyKind("LivingFungus", (Sfx.FungusMurmur, Sfx.FungusWarn, Sfx.FungusBurst, Sfx.FungusVoice, Sfx.FungusDeath, Sfx.None), "Fungo vivo", 2, 18, 64f, 16f, true, 1.05f, 3.2f, 3.6f, 0.35f, 2.4f, Feels((DamageKind.Fire, 1.8f), (DamageKind.Water, 0.4f)), (MushroomItem(), 0.9f), (MushroomItem(), 0.35f)),
            // couro de pedra: a magia passa, a pancada nem tanto
            "troll" => EnemyKind("Troll", (Sfx.TrollMurmur, Sfx.TrollWarn, Sfx.TrollStrike, Sfx.TrollVoice, Sfx.TrollDeath, Sfx.HeavyStep), "Troll", 10, 130, 310f, 42f, true, 1.25f, 6f, 9f, 0.75f, 0f, Feels((DamageKind.Magic, 1.4f), (DamageKind.Physical, 0.65f)), (IronOre(), 1f), (IronOre(), 0.6f)),
            "enraizado" => EnemyKind("Rooted", (Sfx.RootMurmur, Sfx.RootWarn, Sfx.RootStrike, Sfx.RootVoice, Sfx.RootDeath, Sfx.HeavyStep), "Enraizado", 7, 80, 210f, 30f, true, 1.05f, 5f, 7f, 0.6f, 0f, Feels((DamageKind.Fire, 2f), (DamageKind.Water, 0.3f)), (StoneItem(), 0.7f)),
            // quase não tem corpo para acertar
            "fantasma" => EnemyKind("Ghost", (Sfx.GhostMurmur, Sfx.GhostWarn, Sfx.GhostCry, Sfx.GhostVoice, Sfx.GhostDeath, Sfx.None), "Mulher fantasma", 9, 75, 112f, 15f, false, 1.3f, 7f, 11f, 0.4f, 1.6f, Feels((DamageKind.Magic, 1.6f), (DamageKind.Physical, 0.4f))),
            // encharcado: o fogo mal pega, e a água é a casa dele
            "afogado" => EnemyKind("Drowned", (Sfx.Water, Sfx.Breath, Sfx.CastWater, Sfx.FungusVoice, Sfx.BubblePop, Sfx.None), "Afogado", 8, 72, 150f, 20f, false, 1.2f, 6.2f, 9f, 0.45f, 1.2f, Feels((DamageKind.Magic, 1.4f), (DamageKind.Fire, 0.6f), (DamageKind.Water, 0.2f)), (SlimeGoo(), 0.5f), (CopperOre(), 0.35f)),
            // mármore: a lâmina mal arranha, e o fogo racha
            "zeladora" => EnemyKind("Caretaker", (Sfx.GhostMurmur, Sfx.FarCreak, Sfx.Breath, Sfx.RockBreak, Sfx.RockBreak, Sfx.StepStone), "Zeladora", 8, 74, 170f, 14f, false, 1.75f, 5.5f, 14f, 0.45f, 0.1f, Feels((DamageKind.Physical, 0.35f), (DamageKind.Fire, 1.7f), (DamageKind.Magic, 0.7f))),
            // lenha seca: pega fogo fácil, e a água só a incha
            "galhos" => EnemyKind("BranchBeast", (Sfx.RootMurmur, Sfx.RootWarn, Sfx.TrollStrike, Sfx.RootVoice, Sfx.RootDeath, Sfx.HeavyStep), "Fera de galhos", 5, 46, 118f, 17f, false, 2.1f, 6f, 9f, 0.6f, 0.9f, Feels((DamageKind.Fire, 2f), (DamageKind.Water, 0.5f)), (WoodItem(), 1f), (WoodItem(), 0.6f)),
            // não ruge nem geme: o único barulho dele é papel
            "metrius" => EnemyKind("Metrius", (Sfx.None, Sfx.Page, Sfx.CastWater, Sfx.Rustle, Sfx.None, Sfx.None), "Metrius", 10, 420, 620f, 17f, false, 2f, 40f, 60f, 0.5f, 0f, Feels((DamageKind.Magic, 0.9f))),
            // a voz dela é a de quem canta baixo, longe
            "fellen" => EnemyKind("Fellen", (Sfx.None, Sfx.GhostCry, Sfx.GhostVoice, Sfx.GhostVoice, Sfx.None, Sfx.None), "Fellen", 13, 520, 900f, 20f, false, 2.3f, 40f, 60f, 0.5f, 0f, Feels((DamageKind.Fire, 1.15f), (DamageKind.Water, 0.4f))),
            "dhormyn" => EnemyKind("Dhormyn", (Sfx.None, Sfx.TrollWarn, Sfx.TrollStrike, Sfx.TrollVoice, Sfx.None, Sfx.HeavyStep), "Dhormyn", 15, 620, 1000f, 26f, false, 2f, 40f, 60f, 0.8f, 0f, Feels((DamageKind.Magic, 1.1f))),
            "fyxes" => EnemyKind("Fyxes", (Sfx.None, Sfx.Charge, Sfx.HeavySwing, Sfx.Block, Sfx.None, Sfx.None), "Fyxes", 16, 660, 950f, 24f, false, 3f, 40f, 60f, 0.5f, 0f, Feels((DamageKind.Fire, 0.4f), (DamageKind.Water, 1.2f))),
            "aluzius" => EnemyKind("Aluzius", (Sfx.None, Sfx.Whisper, Sfx.CastFire, Sfx.GhostVoice, Sfx.None, Sfx.None), "Aluzius", 17, 700, 950f, 22f, false, 2.4f, 40f, 60f, 0.5f, 0f, Feels((DamageKind.Water, 1.2f))),
            "borius" => EnemyKind("Borius", (Sfx.None, Sfx.Heartbeat, Sfx.HeavySwing, Sfx.GhostVoice, Sfx.None, Sfx.HeavyStep), "Borius", 20, 1200, 1900f, 26f, false, 2.6f, 40f, 60f, 0.8f, 0f, Feels((DamageKind.Fire, 1.1f))),
            // bronze por fora, ninguém por dentro
            "sineiro" => EnemyKind("BellRinger", (Sfx.FarCreak, Sfx.HeavySwing, Sfx.Slam, Sfx.Block, Sfx.FarBell, Sfx.HeavyStep), "Sineiro", 11, 170, 360f, 40f, true, 2.3f, 0f, 30f, 0.7f, 0f, Feels((DamageKind.Magic, 1.3f), (DamageKind.Physical, 0.7f)), (CopperBar(), 1f), (CopperBar(), 0.5f)),
            // o pelo pega fogo; a maldição que carrega já é magia
            _ => EnemyKind("Werewolf", (Sfx.WolfMurmur, Sfx.WolfWarn, Sfx.WolfBite, Sfx.WolfVoice, Sfx.WolfDeath, Sfx.None), "Lobisomem", 8, 90, 168f, 23f, false, 4.5f, 7.5f, 13f, 0.5f, 3f, Feels((DamageKind.Fire, 1.6f), (DamageKind.Magic, 0.5f))),
        };

        static (DamageKind kind, float factor)[] Feels(params (DamageKind kind, float factor)[] affinities) => affinities;

        static EnemyData EnemyKind(string file, (Sfx murmur, Sfx warn, Sfx attack, Sfx voice, Sfx death, Sfx step) sounds, string displayName, int level, int experience, float health, float damage, bool heavy, float speed, float sight, float territory, float radius, float recoil, (DamageKind kind, float factor)[] affinities, params (ItemData item, float chance)[] drops)
        {
            var asset = LoadOrCreate<EnemyData>($"{Root}/ScriptableObjects/Enemies/{file}.asset");
            var data = new SerializedObject(asset);
            data.FindProperty("displayName").stringValue = displayName;
            data.FindProperty("murmur").enumValueIndex = (int)sounds.murmur;
            data.FindProperty("warn").enumValueIndex = (int)sounds.warn;
            data.FindProperty("step").enumValueIndex = (int)sounds.step;
            data.FindProperty("voice").enumValueIndex = (int)sounds.voice;
            data.FindProperty("attack").enumValueIndex = (int)sounds.attack;
            data.FindProperty("death").enumValueIndex = (int)sounds.death;
            data.FindProperty("level").intValue = level;
            data.FindProperty("experience").intValue = experience;
            data.FindProperty("health").floatValue = health;
            data.FindProperty("damage").floatValue = damage;
            data.FindProperty("heavy").boolValue = heavy;
            data.FindProperty("speed").floatValue = speed;
            data.FindProperty("sight").floatValue = sight;
            data.FindProperty("territory").floatValue = territory;
            data.FindProperty("radius").floatValue = radius;
            data.FindProperty("recoil").floatValue = recoil;
            var feels = data.FindProperty("affinities");
            feels.arraySize = affinities.Length;
            for (int i = 0; i < affinities.Length; i++)
            {
                feels.GetArrayElementAtIndex(i).FindPropertyRelative("kind").enumValueIndex = (int)affinities[i].kind;
                feels.GetArrayElementAtIndex(i).FindPropertyRelative("factor").floatValue = affinities[i].factor;
            }
            var list = data.FindProperty("drops");
            list.arraySize = drops.Length;
            for (int i = 0; i < drops.Length; i++)
            {
                list.GetArrayElementAtIndex(i).FindPropertyRelative("item").objectReferenceValue = drops[i].item;
                list.GetArrayElementAtIndex(i).FindPropertyRelative("chance").floatValue = drops[i].chance;
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(asset);
            return asset;
        }

        // ---------------------------------------------------------------- efeitos
        const float ScarFps = 9f;
        // brasa, runa e poça ainda brilham um pouco; a rachadura, não
        static readonly Color[] ScarLights = { Color.black, new(0.5f, 0.26f, 0.75f), new(0.8f, 0.36f, 0.16f), new(0.18f, 0.42f, 0.6f) };

        static EffectLibrary Effects()
        {
            var library = LoadOrCreate<EffectLibrary>(Root + "/ScriptableObjects/Effects.asset");
            var data = new SerializedObject(library);
            data.FindProperty("material").objectReferenceValue = unlit;
            var fire = new Color(1f, 0.5f, 0.24f);
            var violet = new Color(0.72f, 0.4f, 1f);
            Clip("slash", "corte", 26f, fire, 3.6f);
            Clip("backSlash", "volta", 26f, fire, 3.6f);
            Clip("finisher", "final", 22f, fire, 4.4f);
            Clip("swordSpecial", "especial_espada", 17f, fire, 7f);
            var steel = new Color(1f, 0.82f, 0.5f);
            Clip("dagger", "adaga", 30f, new Color(0.4f, 0.9f, 0.86f), 2.6f);
            Clip("thrust", "lanca", 24f, steel, 3.2f);
            Clip("sweep", "varrida", 24f, steel, 3.8f);
            Clip("smash", "marreta", 20f, fire, 4.4f);
            Clip("shot", "disparo", 26f, Color.black, 0f);
            Clip("gather", "preparo", 18f, fire, 4.5f);
            Clip("fall", "queda", 18f, fire, 9f);
            Clip("levelUpBehind", "nivel_atras", 17f, new Color(1f, 0.86f, 0.46f), 5.5f);
            Clip("levelUpFront", "nivel_frente", 17f, Color.black, 0f);
            data.FindProperty("criticalMark").objectReferenceValue = ArtImporter.ImportSingle(MonsterArt + "/sinal_critico.png");
            SetArray(data.FindProperty("digits"), Enumerable.Range(0, 10).Select(i => ArtImporter.ImportSingle($"{MonsterArt}/nivel_{i}.png")).ToArray<UnityEngine.Object>());
            Clip("arrow", "flecha", 1f, Color.black, 0f, HeroArt);
            Clip("quarrel", "virote", 1f, Color.black, 0f, HeroArt);
            Clip("knife", "faca", 1f, Color.black, 0f, HeroArt);
            Magic("arcane", "", violet, "acerto_magia");
            Magic("ember", "_fogo", fire, "acerto");
            Magic("tide", "_agua", new Color(0.36f, 0.76f, 1f), "acerto_agua");
            var kinds = new[] { "fisico", "magia", "fogo", "agua" }; // na ordem de DamageKind
            SetArray(data.FindProperty("weakMarks"), kinds.Select(k => ArtImporter.ImportSingle($"{MonsterArt}/sinal_{k}_fraco.png")).ToArray<UnityEngine.Object>());
            SetArray(data.FindProperty("resistMarks"), kinds.Select(k => ArtImporter.ImportSingle($"{MonsterArt}/sinal_{k}_resiste.png")).ToArray<UnityEngine.Object>());
            Clip("bolt", "dardo", 16f, violet, 2.8f);
            Clip("orb", "orbe", 16f, violet, 4.6f);
            Clip("runeCircle", "circulo", 18f, violet, 6f);
            var sea = new Color(0.36f, 0.76f, 1f);
            Clip("splinter", "estilhaco", 16f, fire, 2.6f);
            Clip("bird", "ave", 16f, fire, 4.4f);
            Clip("wallRise", "muralha_nasce", 18f, fire, 4f);
            Clip("wall", "muralha", 14f, fire, 4.6f);
            Clip("wallFade", "muralha_apaga", 16f, fire, 3f);
            Clip("meteor", "meteoro", 20f, fire, 5.5f);
            Clip("giantMeteor", "gigante", 20f, fire, 9f);
            Clip("moon", "lua", 16f, sea, 3.4f);
            Clip("bubble", "bolha", 12f, sea, 3f);
            Clip("bubbleBurst", "bolha_estoura", 18f, sea, 4.4f);
            Clip("whirlRise", "redemoinho_nasce", 18f, sea, 4f);
            Clip("whirl", "redemoinho", 14f, sea, 5f);
            Clip("whirlFade", "redemoinho_seca", 16f, sea, 3f);
            Clip("leviathan", "leviata", 16f, sea, 8f);
            Clip("eclipse", "eclipse", 18f, new Color(1f, 0.52f, 0.62f), 9f);
            Clip("hit", "acerto", 24f, fire, 2f);
            Clip("claw", "garra", 24f, Color.black, 0f);
            Clip("tremor", "tremor", 16f, new Color(1f, 0.55f, 0.3f), 3f);
            var none = Color.black;
            foreach (var (field, art, fps, light, radius) in new[]
            {
                ("goo", "gosma", 12f, none, 0f), ("gooSplash", "gosma_chao", 9f, none, 0f), ("spore", "esporo", 9f, new Color(0.7f, 0.68f, 0.34f), 1.4f), ("sporePop", "esporo_some", 14f, none, 0f),
                ("sprout", "broto", 15f, none, 0f), ("root", "raiz", 15f, none, 0f), ("hands", "mao", 15f, new Color(0.3f, 0.42f, 0.5f), 1.8f), ("rock", "pedra", 14f, none, 0f), ("rockBreak", "pedra_racha", 16f, none, 0f),
                ("thorn", "espinho", 1f, none, 0f), ("howl", "uivo", 15f, none, 0f), ("wail", "lamento", 13f, new Color(0.4f, 0.62f, 0.72f), 4f), ("targetMark", "alvo", 14f, none, 0f),
            }) Clip(field, "criatura_" + art, fps, light, radius);
            data.FindProperty("scars").arraySize = kinds.Length;
            for (int i = 0; i < kinds.Length; i++)
            {
                Clip($"scars.Array.data[{i}].large", "marca_" + kinds[i], ScarFps, ScarLights[i], 3.2f);
                Clip($"scars.Array.data[{i}].small", "marquinha_" + kinds[i], ScarFps, ScarLights[i] * 0.7f, 1.8f);
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(library);
            return library;

            void Magic(string set, string tint, Color light, string hit)
            {
                Clip(set + ".release", "clarao" + tint, 22f, light, 2.8f);
                Clip(set + ".trail", "rastro" + tint, 18f, Color.black, 0f);
                Clip(set + ".impact", "impacto" + tint, 20f, light, 4.6f);
                Clip(set + ".gatherGround", "junta_chao" + tint, 24f, light, 3f);
                Clip(set + ".gatherCrystal", "junta_cristal" + tint, 24f, light, 2.4f);
                Clip(set + ".readyGround", "carga_chao" + tint, 16f, light, 4.6f);
                Clip(set + ".readyCrystal", "carga_cristal" + tint, 16f, light, 3.2f);
                Clip(set + ".readyBurst", "pronto_chao" + tint, 20f, light, 5.4f);
                Clip(set + ".hit", hit, 24f, light, 2f);
            }

            void Clip(string field, string art, float fps, Color light, float radius, string folder = EffectArt)
            {
                var files = Directory.GetFiles(folder, art + "_??.png").Select(f => f.Replace('\\', '/')).OrderBy(f => f, StringComparer.Ordinal);
                var clip = data.FindProperty(field);
                // altura do chão no desenho, para os efeitos que nascem dele
                float? pivot = art is "criatura_broto" or "criatura_raiz" or "criatura_mao" ? 8f : art == "criatura_gosma_chao" ? 12f : art == "criatura_pedra_racha" ? 14f : art == "circulo" || art.StartsWith("redemoinho") ? 68f : art.StartsWith("muralha") ? 22f : art == "meteoro" ? 68f : art == "gigante" ? 94f : art == "leviata" ? 54f : art.Contains("_chao") ? 44f : art.StartsWith("nivel") ? 44f : art == "preparo" ? 58f : art == "queda" ? 104f : art == "especial_espada" ? 108f : null;
                SetArray(clip.FindPropertyRelative("frames"), files.Select(f => ArtImporter.ImportSingle(f, 0.5f, pivot)).ToArray<UnityEngine.Object>());
                clip.FindPropertyRelative("fps").floatValue = fps;
                clip.FindPropertyRelative("light").colorValue = light;
                clip.FindPropertyRelative("lightRadius").floatValue = radius;
            }
        }

        // ---------------------------------------------------------------- itens
        static ItemData OldSword() => Weapon(Item("old_sword", "Espada velha", "espada", ItemKind.Weapon, "A lâmina tem uns dentes, mas ainda corta. Já aguentou coisa pior.", 1), WeaponStyle.Sword, DamageKind.Physical, 12f, 1.35f, 0f, 0.42f);
        static ItemData OldStaff() => Weapon(Item("old_staff", "Cajado torto", "cajado", ItemKind.Staff, "Um galho com um cristal preso. Às vezes, ele esquenta sozinho.", 1), WeaponStyle.Staff, DamageKind.Magic, 11f, 0f, 0f, 0.42f);

        /// <summary>
        /// As outras armas, uma de cada tipo. O último número é o degrau: 1, o que se tem no começo e nunca quebra; 2, cobre e madeira; 3, ferro.
        /// Subir um degrau sempre rende mais dano por segundo. No mesmo degrau, a mais lenta bate mais forte por golpe.
        /// Só arco, besta e magia gastam energia.
        /// </summary>
        static ItemData[] MoreWeapons() => new[]
        {
            Weapon(Item("twin_daggers", "Adagas gêmeas", "adagas", ItemKind.Weapon, "Leves e rápidas. É preciso chegar bem perto.", 1), WeaponStyle.Daggers, DamageKind.Physical, 14f, 1.05f, 0f, 0.3f, 130, 3),
            Weapon(Item("hunting_spear", "Lança de caça", "lanca", ItemKind.Weapon, "Alcança longe, mas só o que está bem na frente.", 1), WeaponStyle.Spear, DamageKind.Physical, 18f, 2.1f, 0f, 0.5f, 100, 2),
            Weapon(Item("war_hammer", "Marreta de guerra", "martelo", ItemKind.Weapon, "Demora a subir. Quando desce, não tem conversa.", 1), WeaponStyle.Hammer, DamageKind.Physical, 40f, 1.55f, 0f, 0.82f, 80, 3),
            Weapon(Item("yew_bow", "Arco de teixo", "arco", ItemKind.Weapon, "A corda é nova. O resto, nem tanto.", 1), WeaponStyle.Bow, DamageKind.Physical, 19f, 0f, 3f, 0.6f, 90, 2),
            Weapon(Item("iron_crossbow", "Besta de ferro", "besta", ItemKind.Weapon, "Um tiro forte, que atravessa. Depois, é recarregar.", 1), WeaponStyle.Crossbow, DamageKind.Physical, 42f, 0f, 5f, 1f, 70, 3),
            Weapon(Item("throwing_knives", "Facas de arremesso", "facas", ItemKind.Weapon, "Voam pouco, mas saem uma atrás da outra.", 1), WeaponStyle.Knives, DamageKind.Physical, 13f, 0f, 0f, 0.34f, 140, 2),
            Weapon(Item("ember_grimoire", "Grimório das brasas", "grimorio", ItemKind.Staff, "As páginas são quentes. Magia de fogo.", 1), WeaponStyle.EmberGrimoire, DamageKind.Fire, 15f, 0f, 0f, 0.48f, 0, 2),
            Weapon(Item("tide_grimoire", "Grimório das marés", "grimorio_agua", ItemKind.Staff, "Nunca seca por completo. Magia de água.", 1), WeaponStyle.TideGrimoire, DamageKind.Water, 15f, 0f, 0f, 0.48f, 0, 2),
        };
        static ItemData StoneItem() => Item("stone", "Pedra", "pedra", ItemKind.Material, "Pesada e sem graça. O Thorne sempre quer mais.", sellPrice: 2);
        static ItemData CopperOre() => Item("copper_ore", "Minério de cobre", "cobre", ItemKind.Material, "Brilha um pouco no escuro. O Garrick sabe o que fazer.", sellPrice: 6);
        static ItemData IronOre() => Item("iron_ore", "Minério de ferro", "ferro", ItemKind.Material, "Duro de tirar da parede. Vale o esforço.", sellPrice: 11);
        static ItemData WoodenShield() => Weapon(Item("wooden_shield", "Escudo de madeira", "escudo", ItemKind.Shield, "Basta estar na mochila. Segure o botão direito para se defender.", 1), WeaponStyle.None, DamageKind.Physical, 0f, 0f, 0f, 0f);
        static ItemData SlimeGoo() => Item("slime_goo", "Gosma", "gosma", ItemKind.Material, "Gruda em tudo. O Orvell diz que serve para alguma coisa.", sellPrice: 4);
        static ItemData MushroomItem() => Food(Item("cave_mushroom", "Cogumelo da gruta", "cogumelo", ItemKind.Material, "Este não estava vivo. Provavelmente.", sellPrice: 7), 15);

        static ItemData Weapon(ItemData item, WeaponStyle style, DamageKind element, float damage, float reach, float energy, float seconds, int endurance = 0, int tier = 1)
        {
            var data = new SerializedObject(item);
            data.FindProperty("style").enumValueIndex = (int)style;
            data.FindProperty("element").enumValueIndex = (int)element;
            data.FindProperty("damage").floatValue = damage;
            data.FindProperty("reach").floatValue = reach;
            data.FindProperty("energyCost").floatValue = energy;
            data.FindProperty("swingSeconds").floatValue = seconds;
            data.FindProperty("endurance").intValue = endurance;
            data.FindProperty("tier").intValue = tier;
            data.ApplyModifiedPropertiesWithoutUndo();
            return item;
        }

        static ItemData Food(ItemData item, int healing)
        {
            var data = new SerializedObject(item);
            data.FindProperty("healing").intValue = healing;
            data.ApplyModifiedPropertiesWithoutUndo();
            return item;
        }
    }
}
