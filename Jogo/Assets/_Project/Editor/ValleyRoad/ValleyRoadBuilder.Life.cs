using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.Items;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.Sound;
using EnchantedVale.Story;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.EditorTools
{
    /// <summary>O que se mexe sozinho ou reage a quem passa. Desenhos em Arte/pixellab/vida_vale.py e vida_gruta.py.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string LifeArt = Root + "/Art/Environments/Life";
        static readonly string[] Birds = { "pardal", "azulao", "coleiro" };
        static readonly HashSet<string> SoftPlants = new() { "capim1", "capim2", "capim3", "samambaia", "taboa", "flores1", "flores2", "flores3", "flores4" };
        static readonly HashSet<string> TallTrees = new() { "arvore1", "arvore2", "arvore3", "arvore4", "arvore8" };

        static Sprite[] LifeFrames(string art, float pivotX = 0.5f, float? pivotY = null) =>
            Directory.GetFiles(LifeArt, art + "_??.png").Select(f => f.Replace('\\', '/')).OrderBy(f => f, StringComparer.Ordinal).Select(f => ArtImporter.ImportSingle(f, pivotX, pivotY)).ToArray();

        static SpriteRenderer LifeSprite(Transform parent, string name, Sprite sprite, int order, Vector3 position, bool shines = false)
        {
            var part = NewSprite(name, sprite, order);
            part.transform.SetParent(parent, false);
            // sempre em pixel inteiro: fora da grade, o desenho treme quando a câmera anda
            part.transform.position = new Vector3(Mathf.Round(position.x * Ppu) / Ppu, Mathf.Round(position.y * Ppu) / Ppu);
            if (shines) part.sharedMaterial = unlit;
            return part;
        }

        static void SetNumbers(Component target, params (string field, float value)[] values)
        {
            var data = new SerializedObject(target);
            foreach (var (field, value) in values) data.FindProperty(field).floatValue = value;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        // ---------------------------------------------------------------- lado de fora
        static Rect[] Outdoors()
        {
            var village = LoadLayout(VillageLayoutPath);
            return new[] { new Rect(0f, 0f, layout.width / Ppu, layout.height / Ppu), new Rect(VillageOrigin, new Vector2(village.width, village.height) / Ppu) };
        }

        /// <summary>Depois de tudo montado: procura na cena as plantas, as sombras e os lampiões.</summary>
        static void BuildLife(PlayerController hero, GameTime time)
        {
            var root = new GameObject("Life").transform;
            var outdoors = Outdoors();
            bool IsOutside(Component c) => outdoors.Any(o => o.Contains((Vector2)c.transform.position));

            var undergrowth = root.gameObject.AddComponent<Undergrowth>();
            SetReferences(undergrowth, ("hero", hero));
            SetList(undergrowth, "plants", UnityEngine.Object.FindObjectsByType<SpriteLoop>(FindObjectsSortMode.None).Where(l => SoftPlants.Contains(l.name)));

            var sun = root.gameObject.AddComponent<SunShadows>();
            SetReferences(sun, ("time", time));
            SetList(sun, "shadows", UnityEngine.Object.FindObjectsByType<SpriteRenderer>(FindObjectsSortMode.None).Where(s => s.name == "Shadow" && IsOutside(s)));

            var clouds = root.gameObject.AddComponent<CloudShadows>();
            SetReferences(clouds, ("time", time));
            SetList(clouds, "clouds", LifeFrames("nuvem").Select(s => LifeSprite(root, "Cloud Shadow", s, 40, Vector3.zero, true)));
            // na mata não se vê o céu
            SetRects(clouds, outdoors.Concat(RegionAreas().Where((_, i) => Regions[i].id != "mata")).ToArray());
            BuildAir(root, time, outdoors);

            foreach (var lamp in UnityEngine.Object.FindObjectsByType<Light2D>(FindObjectsSortMode.None).Where(l => l.name == "Lamp" && l.transform.parent.name == "lampiao")) AddMoth(lamp.transform);

            var people = root.gameObject.AddComponent<Smalltalk>();
            SetList(people, "people", UnityEngine.Object.FindObjectsByType<NpcExpression>(FindObjectsSortMode.None).Where(e => e.name is not ("Lina" or "Morgana" or "Jonas")).OrderBy(e => e.name, StringComparer.Ordinal));

            BuildGrounds(root, hero, time, LoadLayout(LayoutPath), Vector2.zero, 5);
            BuildGrounds(root, hero, time, LoadLayout(VillageLayoutPath), VillageOrigin, 9);
            BuildCinema(hero);
        }

        static void SetList(Component target, string field, IEnumerable<UnityEngine.Object> values)
        {
            var data = new SerializedObject(target);
            SetArray(data.FindProperty(field), values.ToArray());
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static void SetRects(Component target, Rect[] areas)
        {
            var data = new SerializedObject(target);
            var list = data.FindProperty("outdoors");
            list.arraySize = areas.Length;
            for (int i = 0; i < areas.Length; i++) list.GetArrayElementAtIndex(i).rectValue = areas[i];
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Borboletas e folhas de dia, vaga-lumes à noite.</summary>
        static void BuildAir(Transform root, GameTime time, Rect[] outdoors)
        {
            FillAir(root, time, outdoors, Air("Butterfly", LifeFrames("borboleta"), 3, 5, 11f, 1.1f, 1.8f, Vector2.zero, 0f), Air("Leaf", LifeFrames("folha"), 3, 7, 7f, 0.35f, 1f, new Vector2(0.75f, -0.42f), 0.1f), Air("Firefly", Fireflies(), 1, 14, 5f, 0.6f, 1.6f, Vector2.zero, 1f, blinks: true));
        }

        struct AirKind { public string Name; public Sprite[] Frames; public int Variants, Count; public float Fps, Speed, Wander, Darkness; public Vector2 Drift; public bool Blinks, Always; }

        static AirKind Air(string name, Sprite[] frames, int variants, int count, float fps, float speed, float wander, Vector2 drift, float darkness, bool blinks = false, bool always = false) =>
            new() { Name = name, Frames = frames, Variants = variants, Count = count, Fps = fps, Speed = speed, Wander = wander, Drift = drift, Darkness = darkness, Blinks = blinks, Always = always };

        static Sprite[] Fireflies() => Directory.GetFiles(TitleArt, "vagalume_??.png").Select(f => f.Replace('\\', '/')).OrderBy(f => f, StringComparer.Ordinal).Select(f => ArtImporter.ImportSingle(f)).ToArray();

        static void FillAir(Transform root, GameTime time, Rect[] outdoors, params AirKind[] kinds)
        {
            var air = root.gameObject.AddComponent<AmbientLife>();
            SetReferences(air, ("time", time), ("lit", lit), ("unlit", unlit));
            SetRects(air, outdoors);
            var data = new SerializedObject(air);
            var list = data.FindProperty("kinds");
            list.arraySize = kinds.Length;
            for (int i = 0; i < kinds.Length; i++)
            {
                var item = list.GetArrayElementAtIndex(i);
                item.FindPropertyRelative("name").stringValue = kinds[i].Name;
                SetArray(item.FindPropertyRelative("frames"), kinds[i].Frames.ToArray<UnityEngine.Object>());
                item.FindPropertyRelative("variants").intValue = kinds[i].Variants;
                item.FindPropertyRelative("count").intValue = kinds[i].Count;
                item.FindPropertyRelative("fps").floatValue = kinds[i].Fps;
                item.FindPropertyRelative("speed").floatValue = kinds[i].Speed;
                item.FindPropertyRelative("wander").floatValue = kinds[i].Wander;
                item.FindPropertyRelative("drift").vector2Value = kinds[i].Drift;
                item.FindPropertyRelative("darkness").floatValue = kinds[i].Darkness;
                item.FindPropertyRelative("blinks").boolValue = kinds[i].Blinks;
                item.FindPropertyRelative("always").boolValue = kinds[i].Always;
            }
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static void AddMoth(Transform lamp)
        {
            var frames = Directory.GetFiles(TitleArt, "mariposa_??.png").Select(f => f.Replace('\\', '/')).OrderBy(f => f, StringComparer.Ordinal).Select(f => ArtImporter.ImportSingle(f)).ToArray();
            var moth = LifeSprite(lamp, "Moth", frames[0], 6, lamp.position + Vector3.up * 0.2f, true);
            Animate(moth.gameObject, frames, 12f);
            moth.gameObject.AddComponent<Orbit>();
            SetReferences(moth.gameObject.AddComponent<NightGlow>(), ("sprite", moth));
        }

        /// <summary>Passarinhos em clareiras e raios de sol ao pé das árvores altas. O sorteio é sempre o mesmo.</summary>
        static void BuildGrounds(Transform root, PlayerController hero, GameTime time, Layout map, Vector2 corner, int seed)
        {
            var random = new System.Random(seed);
            Vector2 World(float px, float py) => corner + new Vector2(px, map.height - py) / Ppu;
            var things = map.objects.Where(o => !SoftPlants.Contains(o.name)).ToArray();
            bool IsClear(float px, float py) => things.All(o => Mathf.Abs(o.x - px) > 40f || Mathf.Abs(o.baseY - 20f - py) > 44f);
            bool IsGrass(float px, float py)
            {
                int tile = map.tiles[(int)(py / map.tile) * map.columns + (int)(px / map.tile)];
                return tile == map.fullGrass || tile is 16 or 17;
            }
            bool IsDry(float px, float py) => map.waterSolids == null || map.waterSolids.All(w => px < w.x - 30f || px > w.x + w.width + 30f || py < w.y - 30f || py > w.y + w.height + 30f);

            var flocks = new List<Vector2>();
            for (int i = 0; i < 4000 && flocks.Count < map.width / 150; i++)
            {
                float px = random.Next(200, map.width - 200), py = random.Next(180, map.height - 160);
                if (!IsClear(px, py) || !IsGrass(px, py) || !IsDry(px, py) || flocks.Any(f => Vector2.Distance(f, new Vector2(px, py)) < 260f)) continue;
                flocks.Add(new Vector2(px, py));
                int size = 1 + random.Next(3), kind = random.Next(Birds.Length);
                for (int k = 0; k < size; k++) AddFlier(root, Birds[kind], World(px + random.Next(-22, 23), py + random.Next(-14, 15)), time, 0, 2.1f, 3.4f, true, k % 2 == 1);
            }

            var rays = LifeFrames("raio", 0.3f, 10f);
            var lit_ = new List<Vector2>();
            foreach (var tree in map.objects.Where(o => TallTrees.Contains(o.name)).OrderBy(_ => random.Next()))
            {
                var place = new Vector2(tree.x + 34f, tree.baseY + 26f);
                if (place.y > map.height - 60f || lit_.Any(p => Vector2.Distance(p, place) < 290f)) continue;
                bool morning = lit_.Count % 2 == 0;
                lit_.Add(place);
                var ray = LifeSprite(root, "Sun Beam", rays[lit_.Count % rays.Length], 32, World(place.x, place.y), true);
                ray.flipX = !morning;
                var beam = ray.gameObject.AddComponent<SunBeam>();
                SetReferences(beam, ("time", time));
                SetNumbers(beam, ("hour", morning ? 8f : 16.9f), ("spread", 2.4f));
                if (lit_.Count >= 16) break;
            }
        }

        static void AddFlier(Transform parent, string art, Vector2 place, GameTime time, int order, float fear, float alert, bool byDay, bool mirrored)
        {
            bool bird = byDay;
            var rest = bird ? LifeFrames("ave_" + art, 0.5f, 1f) : LifeFrames("morcego").Take(2).ToArray();
            var fly = bird ? LifeFrames("ave_" + art + "_voo") : LifeFrames("morcego").Skip(2).ToArray();
            var body = LifeSprite(parent, bird ? "Bird" : "Bat", rest[0], order, place);
            body.flipX = mirrored;
            var flier = body.gameObject.AddComponent<Skittish>();
            SetReferences(flier, ("time", time));
            SetList(flier, "rest", rest);
            SetList(flier, "fly", fly);
            SetNumbers(flier, ("fear", fear), ("alert", alert), ("speed", bird ? 5.2f : 4.4f));
            var data = new SerializedObject(flier);
            data.FindProperty("onlyByDay").boolValue = byDay;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        // ---------------------------------------------------------------- grutas
        static readonly Color MushroomLight = new(0.3f, 0.95f, 0.85f);

        static void BuildCaveLife(Transform root, CaveLayout cave, GameTime time)
        {
            foreach (var spot in cave.life)
            {
                var place = PointIn(cave, spot.x, spot.baseY);
                if (spot.name.StartsWith("cogluz")) AddGlowingMushrooms(root, spot.name, place);
                else if (spot.name == "morcego") AddFlier(root, "morcego", place, time, 6, 2.3f, 3.8f, false, false);
                else if (spot.name == "goteira") Animate(LifeSprite(root, "Drip", LifeFrames("goteira", 0.5f, 10f)[0], 0, place).gameObject, LifeFrames("goteira", 0.5f, 10f).Concat(Enumerable.Repeat(ArtImporter.ImportSingle(LifeArt + "/goteira_15.png", 0.5f, 10f), 22)).ToArray(), 14f);
                else if (spot.name == "reflexo")
                {
                    var frames = LifeFrames("reflexo");
                    Animate(LifeSprite(root, "Pool Shimmer", frames[0], -99, place, true).gameObject, frames, 7f);
                    Glow(root, "Pool Light", place, new Color(0.35f, 0.72f, 0.85f), 0.7f, 3.6f).gameObject.AddComponent<FireFlicker>();
                }
                else if (spot.name == "cintila") Animate(LifeSprite(root, "Glint", LifeFrames("cintila")[0], 3, place, true).gameObject, LifeFrames("cintila"), 11f);
            }
            var mask = new GameObject("Mist Mask").AddComponent<SpriteMask>();
            mask.transform.SetParent(root, false);
            mask.transform.position = PointIn(cave, cave.width / 2f, cave.height / 2f);
            mask.sprite = ArtImporter.ImportSingle($"{CaveArt}/{cave.name}_mascara.png");
            var mists = LifeFrames("nevoa");
            for (int i = 0; i < 4; i++)
            {
                var mist = LifeSprite(root, "Mist", mists[i % mists.Length], 14, PointIn(cave, cave.width / 2f - 160f, cave.height * (0.26f + 0.2f * i)));
                mist.drawMode = SpriteDrawMode.Tiled;
                mist.size = new Vector2(cave.width / Ppu + 20f, 3f);
                mist.maskInteraction = SpriteMaskInteraction.VisibleInsideMask;
                SetNumbers(mist.gameObject.AddComponent<Drift>(), ("speed", (i % 2 == 0 ? 0.22f : 0.34f)), ("span", 10f));
            }
        }

        static void AddGlowingMushrooms(Transform root, string art, Vector3 place)
        {
            var frames = LifeFrames(art, 0.5f, 5f);
            var plant = LifeSprite(root, "Glowing Mushrooms", frames[0], 0, place, true);
            var sparks = LifeFrames("esporos_luz", 0.5f, 6f);
            var dust = LifeSprite(plant.transform, "Spores", sparks[0], 7, place + Vector3.up * 0.2f, true);
            Animate(dust.gameObject, sparks, 9f);
            dust.enabled = false;
            var glow = Glow(plant.transform, "Mushroom Light", place + Vector3.up * 0.4f, MushroomLight, 1f, 3.4f);
            var near = plant.gameObject.AddComponent<NearGlow>();
            SetReferences(near, ("glow", glow), ("sparks", dust));
            SetList(near, "frames", frames);
        }

        /// <summary>Quem está de pé junto à parede barra a luz que o herói carrega: a sombra corre pela pedra quando ele anda.</summary>
        static void AddCaster(SpriteRenderer thing)
        {
            var size = thing.sprite.rect.size / Ppu;
            float half = size.x * 0.32f, top = size.y * 0.86f;
            var caster = new GameObject("Shadow Caster");
            caster.transform.SetParent(thing.transform, false);
            var shape = new SerializedObject(caster.AddComponent<ShadowCaster2D>());
            var path = shape.FindProperty("m_ShapePath");
            var points = new[] { new Vector3(-half, 0f), new Vector3(half, 0f), new Vector3(half * 0.8f, top), new Vector3(-half * 0.8f, top) };
            path.arraySize = points.Length;
            for (int i = 0; i < points.Length; i++) path.GetArrayElementAtIndex(i).vector3Value = points[i];
            shape.FindProperty("m_ShapePathHash").intValue = thing.name.GetHashCode() | 1;
            shape.FindProperty("m_SelfShadows").boolValue = false;
            shape.ApplyModifiedPropertiesWithoutUndo();
        }

        // ---------------------------------------------------------------- cenas de chegada
        // quem aparece com retrato, ou só com voz, nas cenas. Os retratos estão em Arte/pixellab/retratos.py
        static readonly (string key, string shown, Color color, float voice)[] SceneFaces =
        {
            ("lina", "", new(0.98f, 0.62f, 0.36f), 0f), ("dalva", "", new(0.62f, 0.84f, 0.80f), 0f), ("cecilia", "", new(0.62f, 0.86f, 0.52f), 0f), ("garrick", "", new(0.90f, 0.52f, 0.44f), 0f), ("morgana", "", new(0.78f, 0.58f, 0.96f), 0f),
            ("edith", "", new(0.90f, 0.54f, 0.52f), 0f), ("ambrose", "", new(0.84f, 0.82f, 0.78f), 0f), ("rowan", "", new(0.96f, 0.48f, 0.42f), 0f), ("thorne", "", new(0.94f, 0.78f, 0.42f), 0f), ("miguel", "", new(0.54f, 0.78f, 0.92f), 0f),
            ("marina", "", new(0.52f, 0.84f, 0.78f), 0f), ("maelis", "", new(0.62f, 0.76f, 0.86f), 0f), ("clara", "", new(0.96f, 0.80f, 0.46f), 0f), ("sebastiao", "", new(0.86f, 0.82f, 0.74f), 0f), ("nyra", "", new(0.98f, 0.70f, 0.38f), 0f),
            ("otavio", "", new(0.58f, 0.78f, 0.82f), 0f), ("caio", "", new(0.62f, 0.82f, 0.62f), 0f), ("hazel", "", new(0.88f, 0.54f, 0.62f), 0f), ("bento", "", new(0.94f, 0.80f, 0.48f), 0f), ("wren", "", new(0.62f, 0.70f, 0.94f), 0f),
            ("tomas", "", new(0.94f, 0.60f, 0.42f), 0f), ("livia", "", new(0.76f, 0.80f, 0.50f), 0f), ("rosa", "", new(0.96f, 0.64f, 0.52f), 0f), ("teresa", "", new(0.58f, 0.82f, 0.80f), 0f), ("eleanor", "", new(0.58f, 0.70f, 0.94f), 0f),
            ("orvell", "", new(0.72f, 0.82f, 0.52f), 0f), ("davi", "", new(0.90f, 0.66f, 0.42f), 0f), ("vessa", "", new(0.94f, 0.54f, 0.46f), 0f), ("ysla", "", new(0.74f, 0.68f, 0.94f), 0f), ("naevra", "", new(0.60f, 0.78f, 0.72f), 0f), ("jonas", "", new(0.90f, 0.60f, 0.60f), 0f),
            ("estranha", "", new(0.66f, 0.86f, 0.90f), 0f), ("fellen", "Fellen", new(0.94f, 0.46f, 0.42f), 1.02f), ("voz", "Voz da Marina", new(0.52f, 0.84f, 0.78f), 1.18f), ("borius", "Borius", new(0.78f, 0.76f, 1f), 0.62f), ("dhormyn", "Dhormyn", new(0.92f, 0.60f, 0.42f), 0.56f), ("fyxes", "Fyxes", new(0.96f, 0.50f, 0.38f), 1.06f), ("aluzius", "Aluzius", new(0.52f, 0.94f, 0.68f), 1.3f), ("metrius", "Metrius", new(0.62f, 0.89f, 0.94f), 1.2f), ("menino", "Um menino", new(0.93f, 0.82f, 0.60f), 1.5f), ("riscada", "...", new(0.70f, 0.66f, 0.62f), 1.62f), ("ninguem", " ", new(0.7f, 0.66f, 0.62f), 0.9f),
            ("sonho", "Lina", new(0.98f, 0.62f, 0.36f), 1.62f), ("letra_redonda", "Letra redonda", new(0.78f, 0.62f, 0.90f), 1.35f), ("letra_miuda", "Letra miúda", new(0.62f, 0.74f, 0.86f), 0.95f), ("letra_torta", "Letra torta", new(0.94f, 0.60f, 0.54f), 1.5f), ("letra_pai", "Letra apertada", new(0.72f, 0.78f, 0.62f), 0.86f),
        };

        static SceneDirector BuildDirector(PlayerController hero, GameObject hud)
        {
            var script = AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "/UI/Hud/Cenas.txt");
            SceneScript.Parse(script.text); // erro de roteiro aparece aqui, e não no meio do jogo
            var director = hud.AddComponent<SceneDirector>();
            SetReferences(director, ("script", script), ("player", hero), ("view", UnityEngine.Object.FindFirstObjectByType<CameraFollow>()), ("time", UnityEngine.Object.FindFirstObjectByType<GameTime>()), ("bag", UnityEngine.Object.FindFirstObjectByType<SaveManager>()));
            var data = new SerializedObject(director);
            var spaces = data.FindProperty("spaces");
            var known = new (string key, Vector2 corner, float unit)[] { ("v", new Vector2(0f, layout.height / Ppu), 1f), ("c", RoomOrigin + new Vector2(0f, RoomSize.y / Ppu), 1f / Ppu), ("a", VillageOrigin + new Vector2(0f, LoadLayout(VillageLayoutPath).height / Ppu), 1f), ("g", CavePlaces["gruta"] + new Vector2(0f, LoadCaves().First(c => c.name == "gruta").height / Ppu), 1f / Ppu), ("m", CornerOf(System.Array.FindIndex(Regions, r => r.id == "mata")) + new Vector2(0f, Regions.First(r => r.id == "mata").height / Ppu), 1f / Ppu), ("k", PlaceCorner("capela") + new Vector2(0f, LoadPlace("capela").height / Ppu), 1f / Ppu), ("h", PlaceCorner("casas") + new Vector2(0f, LoadPlace("casas").height / Ppu), 1f / Ppu), ("j", PlaceCorner("jardins") + new Vector2(0f, LoadPlace("jardins").height / Ppu), 1f / Ppu), ("q", PlaceCorner("arquivo") + new Vector2(0f, LoadPlace("arquivo").height / Ppu), 1f / Ppu), ("e", PlaceCorner("espelhos") + new Vector2(0f, LoadPlace("espelhos").height / Ppu), 1f / Ppu), ("o", PlaceCorner("porto") + new Vector2(0f, LoadPlace("porto").height / Ppu), 1f / Ppu), ("n", PlaceCorner("lagocasas") + new Vector2(0f, LoadPlace("lagocasas").height / Ppu), 1f / Ppu), ("i", PlaceCorner("clinica") + new Vector2(0f, LoadPlace("clinica").height / Ppu), 1f / Ppu), ("s", PlaceCorner("serraria") + new Vector2(0f, LoadPlace("serraria").height / Ppu), 1f / Ppu), ("l", CornerOf(System.Array.FindIndex(Regions, r => r.id == "lago")) + new Vector2(0f, Regions.First(r => r.id == "lago").height / Ppu), 1f / Ppu), ("b", CornerOf(System.Array.FindIndex(Regions, r => r.id == "bosque")) + new Vector2(0f, Regions.First(r => r.id == "bosque").height / Ppu), 1f / Ppu), ("r", PlaceCorner("oficinas") + new Vector2(0f, LoadPlace("oficinas").height / Ppu), 1f / Ppu), ("f", PlaceCorner("quartel") + new Vector2(0f, LoadPlace("quartel").height / Ppu), 1f / Ppu), ("u", PlaceCorner("mercado") + new Vector2(0f, LoadPlace("mercado").height / Ppu), 1f / Ppu), ("t", PlaceCorner("mosteiro") + new Vector2(0f, LoadPlace("mosteiro").height / Ppu), 1f / Ppu), ("w", PlaceCorner("coracao") + new Vector2(0f, LoadPlace("coracao").height / Ppu), 1f / Ppu) };
            spaces.arraySize = known.Length;
            for (int i = 0; i < known.Length; i++)
            {
                var item = spaces.GetArrayElementAtIndex(i);
                item.FindPropertyRelative("key").stringValue = known[i].key;
                item.FindPropertyRelative("corner").vector2Value = known[i].corner;
                item.FindPropertyRelative("unit").floatValue = known[i].unit;
            }
            var faces = data.FindProperty("faces");
            faces.arraySize = SceneFaces.Length;
            for (int i = 0; i < SceneFaces.Length; i++)
            {
                var (key, shown, color, voice) = SceneFaces[i];
                var face = faces.GetArrayElementAtIndex(i);
                face.FindPropertyRelative("key").stringValue = key;
                face.FindPropertyRelative("shownName").stringValue = shown;
                face.FindPropertyRelative("color").colorValue = color;
                face.FindPropertyRelative("voice").floatValue = voice;
                var art = $"{Root}/Art/UI/Portraits/{key}.png";
                face.FindPropertyRelative("portrait").objectReferenceValue = File.Exists(art) ? ArtImporter.ImportSingle(art) : null;
                SetArray(face.FindPropertyRelative("moods"), File.Exists(art) ? SceneStage.Moods.Select(m => (UnityEngine.Object)ArtImporter.ImportSingle($"{Root}/Art/UI/Portraits/{key}_{m}.png")).ToArray() : Array.Empty<UnityEngine.Object>());
            }
            var pictures = data.FindProperty("pictures");
            var shots = Directory.GetFiles(Root + "/Art/UI/Portraits", "quadro_*_0.png").Select(f => Path.GetFileNameWithoutExtension(f)[7..^2]).ToArray();
            pictures.arraySize = shots.Length;
            for (int i = 0; i < shots.Length; i++)
            {
                pictures.GetArrayElementAtIndex(i).FindPropertyRelative("key").stringValue = shots[i];
                var frames = Directory.GetFiles(Root + "/Art/UI/Portraits", $"quadro_{shots[i]}_?.png").OrderBy(f => f, StringComparer.Ordinal).Select(f => (UnityEngine.Object)ArtImporter.ImportSingle(f.Replace('\\', '/'))).ToArray();
                SetArray(pictures.GetArrayElementAtIndex(i).FindPropertyRelative("frames"), frames);
            }
            SetArray(data.FindProperty("emotes"), Directory.GetFiles(Root + "/Art/UI/Emotes", "*.png").Select(f => (UnityEngine.Object)Emote(Path.GetFileNameWithoutExtension(f))).ToArray());
            data.ApplyModifiedPropertiesWithoutUndo();
            SetReferences(UnityEngine.Object.FindFirstObjectByType<Bed>(), ("director", director));
            // com febre, o Miguel não está na praça
            During(GameObject.Find("Miguel"), "Cena:febre", "Cena:cura", hides: true);
            var parcel = Spot(null, "encomenda", new Vector3(31.2f, layout.height / Ppu - 23.4f), new Vector2(30f, 14f));
            var box = NewSprite("Parcel", ArtImporter.ImportSingle(FarmingArt + "/icone_encomenda.png", 0.5f, 1f), 0);
            box.transform.SetParent(parcel.transform, false);
            SetReferences(AddDialogue(parcel, 28f, "Olhar"), ("dialogue", TextFor("encomenda")), ("box", UnityEngine.Object.FindFirstObjectByType<DialogueBox>()));
            During(parcel, "Cena:caixa_pedido", "CaixaNaMao");
            BuildFestival(hero, director);
            BuildLongNight(hero, director);
            BuildHideAndSeek(hero, director);
            BuildDayAfter(hero, director);
            BuildLinaDays();
            BuildLostBandstand(hero, director);
            BuildEdithAway(hero, director);
            BuildCaptureNight();
            var orders = GameObject.Find("Thorne").AddComponent<CarpenterOrders>();
            SetReferences(orders, ("director", director));
            var orderData = new SerializedObject(orders);
            orderData.FindProperty("bench").vector2Value = GameObject.Find("Thorne").transform.position;
            orderData.FindProperty("mark").stringValue = "Cena:telhado_pago";
            orderData.FindProperty("scene").stringValue = "bau_encomenda";
            orderData.ApplyModifiedPropertiesWithoutUndo();
            BuildQuests(hero, hud, director);
            BuildHappenings(hero, hud);
            BuildInnerLife(hero, hud);
            return director;
        }

        /// <summary>A Festa da Colheita: enfeites que aparecem no dia, o lugar de cada pessoa e a corda das crianças.</summary>
        static void BuildFestival(PlayerController hero, SceneDirector director)
        {
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            float top = VillageOrigin.y + LoadLayout(VillageLayoutPath).height / Ppu;
            Vector3 In(float x, float y) => Snap(new Vector3(VillageOrigin.x + x, top - y));
            Sprite[] Frames(string art, float bottom) => Directory.GetFiles(VillageArt, art + "_??.png").OrderBy(f => f, StringComparer.Ordinal).Select(f => ArtImporter.ImportSingle(f.Replace('\\', '/'), 0.5f, bottom)).ToArray();

            foreach (var (from, until) in new[] { ("dia_da_festa", "depois_da_festa"), ("FestaGrande", "Capitulo:8") })
            {
                var root = new GameObject("Festival").transform;
                SpriteRenderer Prop(string name, Sprite sprite, Vector3 place, int order = 0)
                {
                    var prop = NewSprite(name, sprite, order);
                    prop.transform.SetParent(root, false);
                    prop.transform.position = place;
                    return prop;
                }
                var bunting = Frames("bandeirinhas", 0f);
                foreach (var (x, y) in new[] { (38.8f, 37.4f), (45.2f, 37.4f), (42f, 45.6f) }) Animate(Prop("Bunting", bunting[0], In(x, y), 6).gameObject, bunting, 6f);
                foreach (float x in new[] { 38.55f, 45.45f }) AddBox(Prop("Pole", ArtImporter.ImportSingle(VillageArt + "/mastro.png", 0.5f, 2f), In(x, 47f)).gameObject, new Rect(-4f, 0f, 8f, 6f), 2f);
                AddBox(Prop("Pie Table", ArtImporter.ImportSingle(VillageArt + "/mesa_festa.png", 0.5f, 5f), In(45.1f, 41.7f)).gameObject, new Rect(-50f, 0f, 100f, 16f), 5f);
                var fire = Frames("fogueira", 6f);
                var bonfire = Prop("Bonfire", fire[0], In(39.1f, 42.6f));
                bonfire.sharedMaterial = unlit;
                Animate(bonfire.gameObject, fire, 9f);
                AddBox(bonfire.gameObject, new Rect(-20f, 0f, 40f, 12f), 6f);
                Glow(bonfire.transform, "Bonfire Light", bonfire.transform.position + Vector3.up * 0.7f, new Color(1f, 0.62f, 0.28f), 1.2f, 9f).gameObject.AddComponent<FireFlicker>();
                During(root.gameObject, from, until);
            }

            var turns = Frames("corda", 6f);
            var rope = NewSprite("Skipping Rope", turns[0], 0);
            var game = rope.gameObject.AddComponent<RopeGame>();
            SetList(game, "frames", turns);
            // na bigorna do Garrick: o anel que marca a batida, e o gancho que o Rowan deixou na parede
            var anvil = LoadLayout(VillageLayoutPath).objects.First(o => o.name == "bigorna");
            Sprite[] Iron(string name, int count) => Enumerable.Range(0, count).Select(i => ArtImporter.ImportSingle($"{VillageArt}/{name}_{i}.png")).ToArray();
            var ring = Iron("anel", 12);
            var iron = NewSprite("Hammer Game", ring[0], 9);
            iron.sharedMaterial = unlit;
            iron.transform.position = In(anvil.x / 32f, anvil.baseY / 32f - 0.9f);
            var smithing = iron.gameObject.AddComponent<HammerGame>();
            SetList(smithing, "ring", ring);
            SetList(smithing, "sparks", Iron("faisca", 5));
            var hook = NewSprite("Rowan Hook", ArtImporter.ImportSingle(VillageArt + "/gancho_la.png", 0.5f, 0f), 2);
            hook.transform.position = In(56.55f, 33.95f) + Vector3.up * 0.95f;
            During(hook.gameObject, "GanchoDoRowan", "GanchoTirado");
            SetReferences(director, ("rope", game), ("hammer", smithing), ("music", UnityEngine.Object.FindFirstObjectByType<MusicDirector>()));

            // fora do mapa até a cena chamar. Não tem rotina, nem entra na página de pessoas
            BuildNpc("Viajante", Root + "/Art/Characters/Viajante", "viajante", 1f, 1.15f, 62f, TextFor("viajante"), hero, new Vector3(-60f, -60f, 5f));

            BuildNpc("Estranha", Root + "/Art/Characters/Estranha", "estranha", 1f, 1.15f, 62f, TextFor("estranha"), hero, new Vector3(-60f, -64f, 5f));

            foreach (var (from, until) in new[] { ("Cena:festa", "Cena:oito_horas"), ("Cena:cap_chegada", "LinaLevada") })
            {
                var party = new GameObject("Festival Guests").AddComponent<Gathering>();
                SetReferences(party, ("player", hero), ("director", director), ("time", time));
                var data = new SerializedObject(party);
                data.FindProperty("from").stringValue = from;
                data.FindProperty("until").stringValue = until;
                data.FindProperty("excuse").stringValue = "A festa ainda não acabou.";
                var guests = new (string who, float x, float y, float lookX, float lookY)[]
                {
                    ("Dalva", 42.6f, 41.4f, 0f, -1f), ("Maelis", 44.3f, 42.8f, -0.4f, -1f), ("Cecilia", 44.4f, 38.6f, -0.3f, -1f), ("Garrick", 37.1f, 41.4f, 1f, 0f), ("Hazel", 36.4f, 42.3f, 1f, 0f), ("Rowan", 37.3f, 43.9f, 1f, 0.4f),
                    ("Marina", 40.4f, 41.1f, 0f, -1f), ("Otavio", 41.3f, 40.9f, 0f, -1f), ("Miguel", 40.35f, 44.1f, 1f, 0f), ("Clara", 43.65f, 44.1f, -1f, 0f), ("Lina", 40.4f, 45.8f, 0f, 1f), ("Wren", 39f, 46.2f, 0.6f, 1f), ("Tomas", 37.8f, 46f, 1f, 0.6f),
                    ("Sebastiao", 46.6f, 39.72f, 0f, -1f), ("Bento", 38.2f, 41f, 0.5f, -1f), ("Teresa", 44.9f, 40.2f, 0f, -1f), ("Caio", 36.6f, 45f, 1f, 0.4f), ("Edith", 48.3f, 40.6f, -1f, 0f), ("Ambrose", 49.4f, 40.9f, -1f, 0f), ("Thorne", 49.2f, 43f, -1f, 0f), ("Eleanor", 35.6f, 41.2f, 1f, 0f),
                };
                var spots = data.FindProperty("spots");
                spots.arraySize = guests.Length;
                for (int i = 0; i < guests.Length; i++)
                {
                    var spot = spots.GetArrayElementAtIndex(i);
                    spot.FindPropertyRelative("who").objectReferenceValue = GameObject.Find(guests[i].who).GetComponent<NpcController>();
                    spot.FindPropertyRelative("place").vector2Value = In(guests[i].x, guests[i].y);
                    spot.FindPropertyRelative("look").vector2Value = new Vector2(guests[i].lookX, guests[i].lookY);
                }
                data.ApplyModifiedPropertiesWithoutUndo();
            }
        }

        /// <summary>A madrugada da missão 11: o relógio para às três até a Lina aparecer.</summary>
        static void BuildLongNight(PlayerController hero, SceneDirector director)
        {
            var night = new GameObject("Long Night").AddComponent<Gathering>();
            SetReferences(night, ("player", hero), ("director", director), ("time", UnityEngine.Object.FindFirstObjectByType<GameTime>()));
            var data = new SerializedObject(night);
            data.FindProperty("from").stringValue = "Cena:cama_vazia";
            data.FindProperty("until").stringValue = "Cena:balanco_lina";
            data.FindProperty("excuse").stringValue = "A cama da Lina está vazia.";
            data.FindProperty("spots").arraySize = 1;
            var spot = data.FindProperty("spots").GetArrayElementAtIndex(0);
            float top = VillageOrigin.y + LoadLayout(VillageLayoutPath).height / Ppu;
            spot.FindPropertyRelative("who").objectReferenceValue = GameObject.Find("Lina").GetComponent<NpcController>();
            spot.FindPropertyRelative("place").vector2Value = new Vector2(VillageOrigin.x + 33.15f, top - 42.5f);
            spot.FindPropertyRelative("look").vector2Value = Vector2.left;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>
        /// A Lina passa o dia no vilarejo e volta para casa no fim da tarde, sempre longe do balanço. Começa depois das boas-vindas,
        /// e a marca LinaLevada interrompe tudo, no capítulo 7.
        /// </summary>
        static void BuildLinaDays()
        {
            var lina = GameObject.Find("Lina").GetComponent<NpcController>();
            float top = VillageOrigin.y + LoadLayout(VillageLayoutPath).height / Ppu;
            RoutineBlock Out(float hour, params (float x, float y, float wait)[] points) => new() { fromHour = hour, stops = points.Select(p => new PatrolStop { position = new Vector2(VillageOrigin.x + p.x, top - p.y), wait = p.wait }).ToArray() };
            // entra pela porta de casa, e a rua dela termina no portão do vilarejo
            var home = new RoutineBlock
            {
                fromHour = 16.5f, throughDoor = true, door = new Vector2(VillageOrigin.x + 42f, top - 51.4f),
                stops = new[] { (208f, 246f, 1f), (176f, 200f, 0f), (200f, 150f, 3f), (240f, 146f, 0f), (258f, 124f, 4f), (240f, 146f, 0f), (176f, 200f, 3.5f) }.Select(p => new PatrolStop { position = InRoom(p.Item1, p.Item2), wait = p.Item3 }).ToArray(),
            };
            SetReferences(lina, ("roads", UnityEngine.Object.FindFirstObjectByType<RoadMap>()), ("time", UnityEngine.Object.FindFirstObjectByType<GameTime>()));
            SetRoutine(lina, new[] { Out(9.5f, (40.2f, 41.6f, 9f), (43f, 41.8f, 6f)), Out(12f, (36.2f, 36.6f, 8f), (39f, 38.4f, 6f)), Out(14f, (43.2f, 30.2f, 9f), (40.8f, 29.9f, 6f)), home });
            var data = new SerializedObject(lina);
            data.FindProperty("routineFrom").stringValue = "Cena:pao_fim";
            data.FindProperty("routineUntil").stringValue = "LinaLevada";
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Capítulo 3: a Edith some do vilarejo e espera na sala das velas, e o Rowan sai sozinho atrás dela, pelo Bosque.</summary>
        static void BuildEdithAway(PlayerController hero, SceneDirector director)
        {
            var chapel = LoadPlace("capela");
            var candles = chapel.objects.First(o => o.name == "nichos");
            Away("Edith", "Cena:cap3_manha", "Cena:cap3_volta", InPlace(chapel, candles.x + 22f, candles.baseY + 62f), Vector2.up);
            int woods = System.Array.FindIndex(Regions, r => r.id == "bosque");
            Away("Rowan", "Cena:cap3_manha", "Cena:cap3_xale", CornerOf(woods) + new Vector2(3110f, Regions[woods].height - 250f) / Ppu, Vector2.up);

            // capítulo 5: o Garrick espera no círculo de pedras, e depois segura a entrada dos jardins
            var forest = Regions.First(r => r.id == "mata");
            var ring = forest.objects.First(o => o.name == "altar");
            Away("Garrick", "Cena:jardins_chamar", "Cena:jardins_porta", CornerOf(System.Array.IndexOf(Regions, forest)) + new Vector2(ring.x + 88f, forest.height - ring.baseY - 40f) / Ppu, Vector2.left);
            var gardens = LoadPlace("jardins");
            Away("Garrick", "Cena:jardins_porta", "Cena:jardins_tranca", InPlace(gardens, 676f, 1290f), Vector2.up);
            Away("Garrick", "Cena:jardins_tranca", "Cena:fogo", InPlace(gardens, 752f, 744f), Vector2.left);
            Away("Garrick", "Cena:silencio_chamar", "Cena:silencio_mesa", InPlace(gardens, 762f, 604f), Vector2.up);
            // o bolo torto, na praça, enquanto dura o aniversário
            var cake = NewSprite("Birthday Cake", ArtImporter.ImportSingle(VillageArt + "/bolo_torto.png", 0.5f, 4f), 0);
            var town = LoadLayout(VillageLayoutPath);
            cake.transform.position = Snap(VillageOrigin + new Vector2(44.6f, town.height / Ppu - 42.4f));
            AddBox(cake.gameObject, new Rect(-32f, 0f, 64f, 10f), 4f);
            During(cake.gameObject, "Cena:ani_thorne", "Cena:arq_entrega");
            // capítulo 6: a porta da clínica, a noite de plantão e o Rowan atrás do moinho
            Vector3 InTown(float x, float y) => Snap(VillageOrigin + new Vector2(x, town.height / Ppu - y));
            PlaceGate(new GameObject("Clinic Door").transform, "vila", "clinica", "frente", "Entrar", InTown(28.25f, 46.4f), new Vector2(36f, 16f), 62f, InTown(28.25f, 47.3f), Vector2.down, needs: "Capitulo:6");
            var ward = LoadPlace("clinica");
            Away("Marina", "Cena:pla_chegada", "Cena:pla_fim", InPlace(ward, 300f, 150f), Vector2.down);
            Away("Rowan", "Cena:tra_garrick", "Cena:tra_rowan", InTown(10.1f, 43.8f), Vector2.up);
            // capítulo 6, no Lago Fundo: a Marina na cerca, na vista e no degrau; o Otávio no rancho
            Vector3 ByLake(float x, float y) => Snap(CornerOf(System.Array.FindIndex(Regions, r => r.id == "lago")) + new Vector2(x, Regions.First(r => r.id == "lago").height - y) / Ppu);
            Away("Marina", "Cena:est_marina", "Cena:est_cerca", new Vector2(35.7f, 34f - 24.5f), Vector2.down);
            Away("Marina", "Cena:est_cerca", "Cena:est_vista", ByLake(1990f, 650f), Vector2.down);
            Away("Marina", "Cena:red_almoco", "Cena:por_fim", ByLake(1890f, 2560f), Vector2.right);
            Away("Otavio", "Cena:red_almoco", "Cena:por_fim", ByLake(1990f, 2560f), Vector2.left);
            // o jantar na praça: duas mesas juntas e lugar para todo mundo
            foreach (float x in new[] { 41.4f, 44.6f })
            {
                var board = NewSprite("Long Table", ArtImporter.ImportSingle(VillageArt + "/mesa_festa.png", 0.5f, 5f), 0);
                board.transform.position = InTown(x, 42.6f);
                AddBox(board.gameObject, new Rect(-50f, 0f, 100f, 16f), 5f);
                Glow(board.transform, "Table Lantern", board.transform.position + Vector3.up * 0.9f, new Color(1f, 0.74f, 0.42f), 1.35f, 6.5f).gameObject.AddComponent<FireFlicker>();
                During(board.gameObject, "Cena:mes_sopa", "Cena:mes_dezesseis");
            }
            Away("Marina", "Cena:por_fim", "Cena:ass_recado", InPlace(ward, 368f, 226f), Vector2.left);
            Away("Otavio", "Cena:por_fim", "Cena:ass_mesa", InPlace(ward, 300f, 238f), Vector2.up);
            Away("Otavio", "Cena:ass_mesa", "Cena:ass_recado", InTown(33f, 12.35f), Vector2.up);
            Away("Estranha", "Cena:por_frascos", "Cena:por_mulher", InPlace(LoadPlace("porto"), 576f, 1040f), Vector2.up);
            Away("Marina", "Cena:est_vista", "Cena:red_almoco", ByLake(1034f, 2322f), Vector2.down);
            Away("Otavio", "Cena:est_ponta", "Cena:red_almoco", ByLake(3190f, 1424f), Vector2.left);
            var hatch = NewSprite("Mill Hatch", ArtImporter.ImportSingle(PlacesArt + "/clinica/portinha.png", 0.5f, 0f), 1);
            hatch.transform.position = InTown(9.75f, 42.62f);
            // capítulo 4: a Morgana espera no átrio, e depois no jardim, até as raízes queimarem
            var houses = LoadPlace("casas");
            Away("Morgana", "Cena:cap4_atrio", "Cena:cap4_irma", InPlace(houses, 216f, 540f), Vector2.right);
            Away("Morgana", "Cena:cap4_irma", "Cena:cap4_saida", InPlace(houses, 3226f, 1180f), Vector2.down);
        }

        /// <summary>Entre duas marcas, a pessoa fica em outro lugar em vez de seguir a rotina.</summary>
        static void Away(string who, string from, string until, Vector2 place, Vector2 look)
        {
            var away = new GameObject(who + " Away").AddComponent<Gathering>();
            SetReferences(away, ("player", UnityEngine.Object.FindFirstObjectByType<PlayerController>()), ("director", UnityEngine.Object.FindFirstObjectByType<SceneDirector>()), ("time", UnityEngine.Object.FindFirstObjectByType<GameTime>()));
            var data = new SerializedObject(away);
            data.FindProperty("from").stringValue = from;
            data.FindProperty("until").stringValue = until;
            data.FindProperty("holdsClock").boolValue = false;
            data.FindProperty("spots").arraySize = 1;
            var spot = data.FindProperty("spots").GetArrayElementAtIndex(0);
            spot.FindPropertyRelative("who").objectReferenceValue = GameObject.Find(who).GetComponent<NpcController>();
            spot.FindPropertyRelative("place").vector2Value = place;
            spot.FindPropertyRelative("look").vector2Value = look;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Capítulo 2, missão 4: o coreto só existe na foto. No lugar dele, seis tocos embaixo do mato.</summary>
        static void BuildLostBandstand(PlayerController hero, SceneDirector director)
        {
            float top = VillageOrigin.y + LoadLayout(VillageLayoutPath).height / Ppu;
            Vector3 In(float x, float y) => Snap(new Vector3(VillageOrigin.x + x, top - y));
            var stumps = NewSprite("Bandstand Stumps", ArtImporter.ImportSingle(VillageArt + "/marcas_coreto.png", 0.5f, 8f), -84);
            stumps.transform.position = In(37.8f, 46.1f);
            SetReferences(AddDialogue(Spot(stumps.transform, "tocos", In(37.8f, 45.6f), new Vector2(60f, 18f)), 30f, "Olhar"), ("dialogue", TextFor("tocos")), ("box", UnityEngine.Object.FindFirstObjectByType<DialogueBox>()));
            stumps.transform.GetChild(0).position = In(37.8f, 45.6f);
            During(stumps.gameObject, "MarcasDoCoreto", "CoretoNovo");

            var match = new GameObject("Photo Match").AddComponent<PhotoMatch>();
            var ghost = NewSprite("Bandstand Ghost", ArtImporter.ImportSingle(VillageArt + "/coreto_foto.png", 0.5f, 6f), 18);
            ghost.sharedMaterial = unlit;
            ghost.transform.SetParent(match.transform, false);
            ghost.transform.position = In(37.8f, 46.2f);
            ghost.enabled = false;
            SetReferences(match, ("player", hero), ("director", director), ("ghost", ghost));
            var data = new SerializedObject(match);
            data.FindProperty("spot").vector2Value = In(37.8f, 48.4f);
            data.FindProperty("from").stringValue = "Coreto";
            data.FindProperty("found").stringValue = "FotoNoLugar";
            data.FindProperty("until").stringValue = "MarcasDoCoreto";
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Capítulo 2, missão 1: o balanço amanhece amarrado, e o Rowan espera ao lado dele com a chave.</summary>
        static void BuildDayAfter(PlayerController hero, SceneDirector director)
        {
            const string Tied = "BalancoPreso";
            var swing = GameObject.Find("balanco");
            var loose = Specs["balanco"];
            var spec = new ObjectSpec { Art = VillageArt, Solids = loose.Solids, PromptHeight = loose.PromptHeight, HidesHero = loose.HidesHero, Shadow = loose.Shadow, Frames = 1 };
            var tied = (GameObject)PrefabUtility.InstantiatePrefab(ObjectPrefab("balanco_preso", spec), swing.transform.parent);
            tied.transform.position = swing.transform.position;
            SetReferences(tied.GetComponent<DialogueTrigger>(), ("dialogue", TextFor("balanco_preso")), ("box", UnityEngine.Object.FindFirstObjectByType<DialogueBox>()));
            During(swing, Tied, "", hides: true);
            During(tied, Tied, "");

            var wait = new GameObject("Rowan Waits").AddComponent<Gathering>();
            SetReferences(wait, ("player", hero), ("director", director), ("time", UnityEngine.Object.FindFirstObjectByType<GameTime>()));
            var data = new SerializedObject(wait);
            data.FindProperty("from").stringValue = "Cena:cap2_garrick";
            data.FindProperty("until").stringValue = "Cena:cap2_rowan";
            data.FindProperty("holdsClock").boolValue = false;
            data.FindProperty("spots").arraySize = 1;
            var spot = data.FindProperty("spots").GetArrayElementAtIndex(0);
            float top = VillageOrigin.y + LoadLayout(VillageLayoutPath).height / Ppu;
            spot.FindPropertyRelative("who").objectReferenceValue = GameObject.Find("Rowan").GetComponent<NpcController>();
            spot.FindPropertyRelative("place").vector2Value = new Vector2(VillageOrigin.x + 33.5f, top - 43.1f);
            spot.FindPropertyRelative("look").vector2Value = Vector2.up;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Pega-pega: onde cada criança se esconde e onde espera depois de achada. Ninguém fica perto do balanço.</summary>
        static void BuildHideAndSeek(PlayerController hero, SceneDirector director)
        {
            const string From = "Cena:esconde_pedido", Until = "Cena:esconde_fim";
            float top = VillageOrigin.y + LoadLayout(VillageLayoutPath).height / Ppu;
            Vector2 In(float x, float y) => new(VillageOrigin.x + x, top - y);
            var children = new (string who, Vector2 hides, Vector2 look, Vector2 waits, string balloon, Sfx sound)[]
            {
                ("Clara", In(51.2f, 39.5f), Vector2.left, In(43.4f, 41.4f), "nota", Sfx.Talk), ("Miguel", In(37f, 33.75f), Vector2.down, In(42.6f, 41.7f), "exclama", Sfx.Talk),
                ("Wren", In(53.1f, 31.2f), Vector2.down, In(45.1f, 41.4f), "reticencias", Sfx.Page), ("Tomas", In(48.6f, 43f), Vector2.left, In(44.2f, 41.7f), "gota", Sfx.Talk),
            };
            var game = new GameObject("Hide And Seek");
            var places = game.AddComponent<Gathering>();
            SetReferences(places, ("player", hero), ("director", director), ("time", UnityEngine.Object.FindFirstObjectByType<GameTime>()));
            var data = new SerializedObject(places);
            data.FindProperty("from").stringValue = From;
            data.FindProperty("until").stringValue = Until;
            data.FindProperty("excuse").stringValue = "Ainda tem criança escondida na praça.";
            var noise = game.AddComponent<HidingNoise>();
            SetReferences(noise, ("player", hero), ("director", director));
            var sounds = new SerializedObject(noise);
            sounds.FindProperty("from").stringValue = From;
            sounds.FindProperty("until").stringValue = Until;
            var spots = data.FindProperty("spots");
            var hidden = sounds.FindProperty("children");
            spots.arraySize = hidden.arraySize = children.Length;
            for (int i = 0; i < children.Length; i++)
            {
                var (who, hides, look, waits, balloon, sound) = children[i];
                var npc = GameObject.Find(who).GetComponent<NpcController>();
                string found = "Cena:esconde_" + who.ToLowerInvariant();
                var spot = spots.GetArrayElementAtIndex(i);
                spot.FindPropertyRelative("who").objectReferenceValue = npc;
                spot.FindPropertyRelative("place").vector2Value = hides;
                spot.FindPropertyRelative("look").vector2Value = look;
                spot.FindPropertyRelative("moves").stringValue = found;
                spot.FindPropertyRelative("thenPlace").vector2Value = waits;
                spot.FindPropertyRelative("thenLook").vector2Value = Vector2.down;
                var child = hidden.GetArrayElementAtIndex(i);
                child.FindPropertyRelative("who").objectReferenceValue = npc;
                child.FindPropertyRelative("found").stringValue = found;
                child.FindPropertyRelative("balloon").objectReferenceValue = Emote(balloon);
                child.FindPropertyRelative("sound").intValue = (int)sound;
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            sounds.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Só existe entre duas marcas da história. Com hides, some durante esse trecho.</summary>
        static void During(GameObject who, string from, string until, bool hides = false)
        {
            var data = new SerializedObject(who.AddComponent<StoryProp>());
            data.FindProperty("from").stringValue = from;
            data.FindProperty("until").stringValue = until;
            data.FindProperty("hides").boolValue = data.FindProperty("alsoInTest").boolValue = hides;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>As missões, conferidas já na montagem: cena, item e lugar que não existem aparecem aqui, e não no meio do jogo.</summary>
        static void BuildQuests(PlayerController hero, GameObject hud, SceneDirector director)
        {
            var script = AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "/UI/Hud/Missoes.txt");
            var book = QuestBook.Parse(script.text);
            var scenes = SceneScript.Parse(AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "/UI/Hud/Cenas.txt").text);
            var items = AllItems().Cast<ItemData>().Select(i => i.Id).ToHashSet();
            var talks = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsInactive.Include, FindObjectsSortMode.None).Where(t => t.Dialogue != null).Select(t => t.Dialogue.Id).ToHashSet();
            // quem fala dentro de um lugar está em outra cena, montada depois desta
            foreach (var text in new[] { "oficinas_corrente", "oficinas_marcas", "quartel_cama", "quartel_cavalo", "mercado_lista", "mercado_brinquedos", "mosteiro_nichos", "mosteiro_altar", "mosteiro_sino", "capela_livro", "capela_nichos", "serraria_mesa", "casas_frasco", "arquivo_nascimentos", "arquivo_partidas", "arquivo_elfos", "arquivo_certidoes", "clinica_estante", "clinica_cama", "clinica_desenhos", "lc_mesa", "lc_riscos", "lc_lista", "porto_prateleira", "lc_retrato", "lc_trincos", "lc_cama", "lc_veu" }) talks.Add(TextFor(text).Id);
            foreach (var meeting in book.Meetings)
            {
                string wrong = meeting.Kind != MeetingKind.Dawn && !scenes.Has(meeting.Scene) ? "a cena " + meeting.Scene
                    : meeting.Kind is MeetingKind.Talk or MeetingKind.Always && !talks.Contains(meeting.Target) ? "a fala " + meeting.Target
                    : meeting.Kind == MeetingKind.Near && !director.TryPoint(meeting.Target, out _) && GameObject.Find(meeting.Target) == null ? "o lugar " + meeting.Target
                    : meeting.Items.FirstOrDefault(i => !items.Contains(i.item)).item;
                if (wrong != null) throw new ArgumentException($"Missoes.txt, linha {meeting.Line}: não existe {wrong}");
            }
            foreach (var step in scenes.Names.SelectMany(scenes.StepsOf))
                if (step.Kind is StepKind.Give or StepKind.Take && !items.Contains(step.Target)) throw new ArgumentException($"Cenas.txt, linha {step.Line}: não existe o item {step.Target}");
            var log = hud.AddComponent<QuestLog>();
            SetReferences(log, ("script", script), ("player", hero), ("director", director), ("time", UnityEngine.Object.FindFirstObjectByType<GameTime>()), ("places", UnityEngine.Object.FindFirstObjectByType<MusicDirector>()), ("catalog", AssetDatabase.LoadAssetAtPath<GameCatalog>(Root + "/ScriptableObjects/GameCatalog.asset")));
            SetReferences(hud.GetComponent<Hud>(), ("quests", log));

            Sprite Sign(string name) => ArtImporter.ImportSingle($"{Root}/Art/UI/sinal_{name}.png", 0.35f, 2f);
            var signs = new GameObject("Quest Signs").AddComponent<QuestSigns>();
            var pattern = NewSprite("Sign Pattern", Sign("historia"), 19);
            pattern.sharedMaterial = unlit;
            pattern.transform.SetParent(signs.transform, false);
            pattern.enabled = false;
            SetReferences(signs, ("log", log), ("director", director), ("player", hero), ("pattern", pattern), ("story", Sign("historia")), ("side", Sign("lado")));

            // os dois bancos da praça, para deixar o tempo passar
            float top = VillageOrigin.y + LoadLayout(VillageLayoutPath).height / Ppu;
            foreach (float x in new[] { 37.4f, 46.6f })
            {
                var bench = Spot(null, "Waiting Bench", Snap(new Vector3(VillageOrigin.x + x, top - 39.4f)), new Vector2(46f, 14f));
                SetReferences(bench.AddComponent<WaitingBench>(), ("time", UnityEngine.Object.FindFirstObjectByType<GameTime>()), ("fader", UnityEngine.Object.FindFirstObjectByType<ScreenFader>()), ("director", director), ("prompt", AddPrompt(bench, 36f)));
            }
        }

        static void BuildCinema(PlayerController hero)
        {
            var hud = UnityEngine.Object.FindFirstObjectByType<Hud>();
            var cinema = hud.gameObject.AddComponent<Cinema>();
            SetReferences(cinema, ("player", hero), ("places", UnityEngine.Object.FindFirstObjectByType<MusicDirector>()), ("view", UnityEngine.Object.FindFirstObjectByType<CameraFollow>()));
            SetReferences(cinema, ("director", BuildDirector(hero, hud.gameObject)), ("time", UnityEngine.Object.FindFirstObjectByType<GameTime>()));
            var caves = LoadCaves();
            var village = LoadLayout(VillageLayoutPath);
            Vector2 InVillage(float column, float row) => VillageOrigin + new Vector2(column * village.tile, village.height - row * village.tile) / Ppu;
            var gate = layout.objects.First(o => o.name == "portao");
            var data = new SerializedObject(cinema);
            Scene(data.FindProperty("opening"), "vale", 7.5f, ToWorld(gate.x, gate.baseY + 40f), ToWorld((gate.x + 396f) / 2f + 120f, 560f));
            var arrivals = data.FindProperty("arrivals");
            arrivals.arraySize = 3 + Regions.Length;
            var areas = RegionAreas();
            for (int i = 0; i < areas.Length; i++) Scene(arrivals.GetArrayElementAtIndex(3 + i), Regions[i].id, 5.5f, areas[i].center);
            Scene(arrivals.GetArrayElementAtIndex(0), "vila", 6f, InVillage(42f, 38.5f));
            Scene(arrivals.GetArrayElementAtIndex(1), "gruta", 5.5f, PointIn(caves[0], 548f, 480f));
            Scene(arrivals.GetArrayElementAtIndex(2), "ruina", 5.5f, PointIn(caves[1], 640f, 480f));
            data.ApplyModifiedPropertiesWithoutUndo();

            static void Scene(SerializedProperty target, string region, float seconds, params Vector2[] path)
            {
                target.FindPropertyRelative("region").stringValue = region;
                target.FindPropertyRelative("seconds").floatValue = seconds;
                var points = target.FindPropertyRelative("path");
                points.arraySize = path.Length;
                for (int i = 0; i < path.Length; i++) points.GetArrayElementAtIndex(i).vector2Value = path[i];
            }
        }
    }
}
