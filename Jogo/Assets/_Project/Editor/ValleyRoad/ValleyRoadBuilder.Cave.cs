using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;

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
        [Serializable] class CaveLayout { public string name; public float width, height, exitX, exitY; public CaveBox[] solids; public CaveSpot[] objects, monsters, beams; }
        [Serializable] class CaveBox { public float x, y, width, height; }
        [Serializable] class CaveSpot { public string name; public float x, baseY; }

        static CaveLayout[] LoadCaves() => JsonUtility.FromJson<CaveList>(File.ReadAllText(CaveLayoutPath)).caves;
        static Rect[] CaveAreas() => LoadCaves().Select(c => new Rect(CavePlaces[c.name], new Vector2(c.width, c.height) / Ppu)).ToArray();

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
                foreach (var b in cave.beams) BuildBeam(root, PointIn(cave, b.x, b.baseY));
                for (int i = 0; i < cave.monsters.Length; i++) BuildMonster(root, cave.monsters[i].name, PointIn(cave, cave.monsters[i].x, cave.monsters[i].baseY), hero, time, library, i);
            }

            var mouth = layout.objects.First(o => o.name == "gruta");
            var (first, deep) = (caves[0], caves[1]);
            ConnectCave(null, "Cave Entrance", ToWorld(mouth.x, mouth.baseY - 4), new Vector2(34f, 14f), 60f, "Entrar na gruta", ToWorld(mouth.x, mouth.baseY + 14), first, "Sair da gruta", fader);
            // por enquanto, a ruína serve só para testar as criaturas grandes
            var stairs = first.objects.First(o => o.name == "escada");
            var top = PointIn(first, stairs.x, stairs.baseY);
            ConnectCave(null, "Ruin Stairs", top + Vector3.up * (13f / Ppu), new Vector2(46f, 40f), 44f, "Descer", top + Vector3.down * 0.7f, deep, "Subir", fader);

            SetReferences(hero.GetComponent<HeroCombat>(), ("time", time), ("fader", fader), ("wakePlace", GameObject.Find("House Inside Arrival").transform));
            var lamp = Glow(hero.transform, "Cave Lamp", hero.transform.position + Vector3.up * 0.8f, new Color(1f, 0.82f, 0.6f), 0.5f, 5f);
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
        static void BuildBeam(Transform root, Vector3 ground)
        {
            var beam = NewSprite("Light Beam", ArtImporter.ImportSingle(CaveArt + "/feixe.png"), 15);
            beam.sharedMaterial = unlit;
            beam.transform.SetParent(root, false);
            beam.transform.position = ground + new Vector3(35f, 100f) / Ppu;
            Glow(root, "Beam Light", ground, new Color(1f, 0.8f, 0.48f), 0.95f, 5f);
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
                Glow(sprite.transform, "Candle Light", position + Vector3.up * 0.5f, new Color(1f, 0.62f, 0.26f), 0.8f, 3.4f).gameObject.AddComponent<FireFlicker>();
                return;
            }
            if (name == "escada") return;
            float half = sprite.sprite.rect.width / 2f - 5f;
            AddBox(sprite.gameObject, new Rect(-half, 0f, half * 2f, 10f), sortLine);
            if (name.StartsWith("minerio")) BuildNode(sprite.gameObject, name, hero, time);
            if (name == "bau") BuildChest(root, sprite, position);
        }

        static void BuildNode(GameObject rock, string name, PlayerController hero, GameTime time)
        {
            var (item, count, blows) = name switch { "minerio_cobre" => (CopperOre(), 2, 4), "minerio_ferro" => (IronOre(), 2, 6), _ => (StoneItem(), 3, 3) };
            var node = rock.AddComponent<ResourceNode>();
            SetReferences(node, ("item", item), ("hero", hero), ("time", time));
            var data = new SerializedObject(node);
            data.FindProperty("count").intValue = count;
            data.FindProperty("blows").intValue = blows;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static void BuildChest(Transform root, SpriteRenderer sprite, Vector3 position)
        {
            var reach = Spot(root, "Chest", position + Vector3.down * (3f / Ppu), new Vector2(34f, 22f));
            var chest = reach.AddComponent<TreasureChest>();
            SetReferences(chest, ("item", MushroomItem()), ("image", sprite), ("opened", ArtImporter.ImportSingle(CaveArt + "/bau_aberto.png", 0.5f, 4f)), ("prompt", AddPrompt(reach, 46f)));
            var data = new SerializedObject(chest);
            data.FindProperty("id").stringValue = "CaveChest1";
            data.FindProperty("coins").intValue = 40;
            data.FindProperty("count").intValue = 5;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        // ---------------------------------------------------------------- criaturas
        // folha, célula, altura dos pés e da barra de vida, e tamanho do corpo no chão, em pixels
        static readonly Dictionary<string, (string label, int width, int height, float feet, float bar, float body)> Shapes = new()
        {
            ["slime"] = ("Slime", 48, 48, 5f, 27f, 20f), ["fungo"] = ("Living Fungus", 48, 48, 5f, 34f, 20f),
            ["troll"] = ("Troll", 152, 120, 7f, 100f, 42f), ["enraizado"] = ("Rooted", 96, 104, 6f, 100f, 34f),
            ["fantasma"] = ("Ghost", 104, 96, 6f, 88f, 20f), ["lobisomem"] = ("Werewolf", 96, 96, 7f, 82f, 28f),
        };

        static void BuildMonster(Transform root, string name, Vector3 position, PlayerController hero, GameTime time, EffectLibrary library, int index)
        {
            var shape = Shapes[name];
            var frames = ArtImporter.ImportSheet($"{MonsterArt}/{name}.png", shape.width, new Vector2(0.5f, shape.feet / shape.height), shape.height);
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

            Enemy enemy = name switch
            {
                "slime" => go.AddComponent<Slime>(), "fungo" => go.AddComponent<LivingFungus>(), "fantasma" => go.AddComponent<Ghost>(),
                "lobisomem" => go.AddComponent<Werewolf>(), _ => go.AddComponent<Brute>()
            };
            SetReferences(enemy, ("data", KindOf(name)), ("hero", hero), ("time", time), ("shadow", shadow), ("bar", bar), ("barFill", fill), ("effects", library));
            var data = new SerializedObject(enemy);
            SetArray(data.FindProperty("frames"), frames);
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
            "slime" => EnemyKind("Slime", "Slime", 32f, 10f, false, 2.1f, 4.2f, 7f, 0.35f, 5.5f, (SlimeGoo(), 0.8f), (SlimeGoo(), 0.25f)),
            "fungo" => EnemyKind("LivingFungus", "Fungo vivo", 46f, 16f, true, 1f, 3.2f, 3.6f, 0.35f, 2.4f, (MushroomItem(), 0.9f), (MushroomItem(), 0.35f)),
            "troll" => EnemyKind("Troll", "Troll", 220f, 34f, true, 1.25f, 6f, 9f, 0.75f, 0f, (IronOre(), 1f), (IronOre(), 0.6f)),
            "enraizado" => EnemyKind("Rooted", "Enraizado", 150f, 24f, true, 1.05f, 5f, 7f, 0.6f, 0f, (StoneItem(), 0.7f)),
            "fantasma" => EnemyKind("Ghost", "Mulher fantasma", 80f, 12f, false, 1.3f, 7f, 11f, 0.4f, 1.6f),
            _ => EnemyKind("Werewolf", "Lobisomem", 120f, 18f, false, 4.4f, 7.5f, 13f, 0.5f, 3f),
        };

        static EnemyData EnemyKind(string file, string displayName, float health, float damage, bool heavy, float speed, float sight, float territory, float radius, float recoil, params (ItemData item, float chance)[] drops)
        {
            var asset = LoadOrCreate<EnemyData>($"{Root}/ScriptableObjects/Enemies/{file}.asset");
            var data = new SerializedObject(asset);
            data.FindProperty("displayName").stringValue = displayName;
            data.FindProperty("health").floatValue = health;
            data.FindProperty("damage").floatValue = damage;
            data.FindProperty("heavy").boolValue = heavy;
            data.FindProperty("speed").floatValue = speed;
            data.FindProperty("sight").floatValue = sight;
            data.FindProperty("territory").floatValue = territory;
            data.FindProperty("radius").floatValue = radius;
            data.FindProperty("recoil").floatValue = recoil;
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
            Clip("bolt", "dardo", 16f, violet, 2.8f);
            Clip("orb", "orbe", 16f, violet, 4.6f);
            Clip("trail", "rastro", 16f, Color.black, 0f);
            Clip("impact", "impacto", 22f, violet, 4.6f);
            Clip("aura", "aura", 12f, violet, 3.4f);
            Clip("runeCircle", "circulo", 18f, violet, 6f);
            Clip("eclipse", "eclipse", 18f, new Color(1f, 0.52f, 0.62f), 9f);
            Clip("hit", "acerto", 24f, fire, 2f);
            Clip("claw", "garra", 24f, Color.black, 0f);
            Clip("tremor", "tremor", 16f, new Color(1f, 0.55f, 0.3f), 3f);
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(library);
            return library;

            void Clip(string field, string art, float fps, Color light, float radius)
            {
                var files = Directory.GetFiles(EffectArt, art + "_??.png").Select(f => f.Replace('\\', '/')).OrderBy(f => f, StringComparer.Ordinal);
                var clip = data.FindProperty(field);
                // o círculo tem o chão perto da base do desenho, e a aura, os pés
                float? pivot = art == "circulo" ? 68f : art == "aura" ? 12f : art == "especial_espada" ? 108f : null;
                SetArray(clip.FindPropertyRelative("frames"), files.Select(f => ArtImporter.ImportSingle(f, 0.5f, pivot)).ToArray<UnityEngine.Object>());
                clip.FindPropertyRelative("fps").floatValue = fps;
                clip.FindPropertyRelative("light").colorValue = light;
                clip.FindPropertyRelative("lightRadius").floatValue = radius;
            }
        }

        // ---------------------------------------------------------------- itens
        static ItemData OldSword() => Weapon(Item("old_sword", "Espada velha", "espada", ItemKind.Weapon, "A lâmina tem uns dentes, mas ainda corta.", 1), 12f, 1.35f, 11f, 0.34f);
        static ItemData OldStaff() => Weapon(Item("old_staff", "Cajado torto", "cajado", ItemKind.Staff, "Um galho com um cristal preso. Às vezes, ele esquenta sozinho.", 1), 11f, 0f, 0f, 0.3f);
        static ItemData StoneItem() => Item("stone", "Pedra", "pedra", ItemKind.Material, "Pesada e sem graça. O Thorne sempre quer mais.", sellPrice: 2);
        static ItemData CopperOre() => Item("copper_ore", "Minério de cobre", "cobre", ItemKind.Material, "Brilha um pouco no escuro. O Garrick sabe o que fazer.", sellPrice: 6);
        static ItemData IronOre() => Item("iron_ore", "Minério de ferro", "ferro", ItemKind.Material, "Duro de tirar da parede. Vale o esforço.", sellPrice: 11);
        static ItemData WoodenShield() => Item("wooden_shield", "Escudo de madeira", "escudo", ItemKind.Shield, "Basta estar na mochila. Segure o botão direito para se defender.", 1);
        static ItemData SlimeGoo() => Item("slime_goo", "Gosma", "gosma", ItemKind.Material, "Gruda em tudo. O Orvell diz que serve para alguma coisa.", sellPrice: 4);
        static ItemData MushroomItem() => Food(Item("cave_mushroom", "Cogumelo da gruta", "cogumelo", ItemKind.Material, "Este não estava vivo. Provavelmente.", sellPrice: 7), 15);

        static ItemData Weapon(ItemData item, float damage, float reach, float energy, float seconds)
        {
            var data = new SerializedObject(item);
            data.FindProperty("damage").floatValue = damage;
            data.FindProperty("reach").floatValue = reach;
            data.FindProperty("energyCost").floatValue = energy;
            data.FindProperty("swingSeconds").floatValue = seconds;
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
