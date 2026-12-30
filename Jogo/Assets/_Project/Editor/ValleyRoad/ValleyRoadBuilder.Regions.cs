using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.EditorTools
{
    /// <summary>
    /// As regiões do mundo, cada uma em uma cena. O que há nelas vem de Arte/pixellab/regioes.py.
    /// Nada aqui pode apontar para a cena principal: quem precisa do herói ou do relógio pede ao WorldAnchor.
    /// </summary>
    public static partial class ValleyRoadBuilder
    {
        const string RegionsPath = Root + "/Editor/ValleyRoad/regions_layout.json", RegionArt = Root + "/Art/Environments/Regions", RegionScenes = Root + "/Scenes/Regions", WorldArt = Root + "/Art/UI/World";
        const float FirstRegion = 600f, RegionStep = 300f;

        [Serializable] class RegionList { public RegionLayout[] regions; public Ruin[] ruins; }
        /// <summary>Uma construção de Arte/pixellab/ruinas.py. x e y a partir do meio da base, em pixels.</summary>
        [Serializable] class Ruin { public string name, changesTo, snuffsTo, sound, tint; public int frames; public float sort, covers, width, height, light, lightX, lightY, lightRadius; public Box[] solids; }
        [Serializable] class RegionLayout : Layout { public ReliefSpot[] relief; public string id, title; public int minLevel, maxLevel; public float logX, logY, shoalX, shoalY; public Placement[] monsters, ores, texts; public Box[] solids, shoalSolids; public ChestSpot[] chests; public GateSpot[] gates; }
        [Serializable] class ReliefSpot { public string art; public float x, y; }
        [Serializable] class ChestSpot { public float x, baseY; public int coins, count; public string item; }
        [Serializable] class GateSpot { public string to, side; public float x, y, insideX, insideY; }

        static RegionLayout[] regionList;
        static Dictionary<string, Ruin> ruins;
        static RegionLayout[] Regions
        {
            get
            {
                if (regionList != null) return regionList;
                var file = JsonUtility.FromJson<RegionList>(File.ReadAllText(RegionsPath));
                ruins = file.ruins.ToDictionary(r => r.name);
                return regionList = file.regions;
            }
        }
        static Vector2 CornerOf(int index) => new(FirstRegion + RegionStep * index, 0f);
        static Rect[] RegionAreas() => Regions.Select((r, i) => new Rect(CornerOf(i), new Vector2(r.width, r.height) / Ppu)).ToArray();

        // casas abandonadas: sem luz na janela
        static readonly HashSet<string> Abandoned = new() { "casa_pedra", "carpintaria" };

        // ---------------------------------------------------------------- na cena principal
        /// <summary>Os portões do vale e do vilarejo, e quem carrega as regiões.</summary>
        static void BuildRegionLinks(PlayerController hero, GameTime time, ScreenFader fader, SaveManager saves)
        {
            SetReferences(new GameObject("World Anchor").AddComponent<WorldAnchor>(), ("hero", hero), ("time", time), ("fader", fader));
            var village = LoadLayout(VillageLayoutPath);
            Vector2 InValley(float px, float py) => new Vector2(px, layout.height - py) / Ppu;
            Vector2 InVillage(float px, float py) => VillageOrigin + new Vector2(px, village.height - py) / Ppu;
            Gate(null, "vale", "bosque", InValley(246f, layout.height - 34f), new Vector2(120f, 16f), InValley(262f, layout.height - 130f), Vector2.up);
            Gate(null, "vale", "lago", InValley(1108f, layout.height - 34f), new Vector2(120f, 16f), InValley(1108f, layout.height - 130f), Vector2.up);
            OpenLakeRoad();
            Gate(null, "vila", "mata", InVillage(28f, 1134f), new Vector2(16f, 120f), InVillage(120f, 1136f), Vector2.right);
            Gate(null, "vila", "colinas", InVillage(village.width - 28f, 1150f), new Vector2(16f, 120f), InVillage(village.width - 120f, 1149f), Vector2.left);
            Gate(null, "vila", "serra", InVillage(1636f, 62f), new Vector2(120f, 16f), InVillage(1600f, 140f), Vector2.down);

            var loader = new GameObject("Region Loader").AddComponent<RegionLoader>();
            SetReferences(loader, ("player", hero), ("fader", fader), ("lighting", UnityEngine.Object.FindFirstObjectByType<DayLighting>()));
            var data = new SerializedObject(loader);
            var list = data.FindProperty("regions");
            var areas = RegionAreas().Select((area, i) => (Regions[i].id, area)).Concat(PlaceAreas()).ToArray();
            list.arraySize = areas.Length;
            for (int i = 0; i < areas.Length; i++)
            {
                list.GetArrayElementAtIndex(i).FindPropertyRelative("id").stringValue = areas[i].Item1;
                list.GetArrayElementAtIndex(i).FindPropertyRelative("area").rectValue = areas[i].Item2;
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            SetReferences(saves, ("regions", loader));
        }

        static void Gate(Transform parent, string here, string to, Vector2 place, Vector2 pixels, Vector2 arrival, Vector2 inward)
        {
            var spot = Spot(parent, $"Gate {here} {to}", place, pixels);
            var mark = Marker($"Arrival {here} {to}", arrival);
            if (parent != null) mark.SetParent(parent, true);
            var gate = spot.AddComponent<RegionGate>();
            SetReferences(gate, ("arrival", mark));
            var data = new SerializedObject(gate);
            data.FindProperty("here").stringValue = here;
            data.FindProperty("to").stringValue = to;
            data.FindProperty("inward").vector2Value = inward;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static readonly (string id, Vector2 name, Vector2 center)[] MapPlaces =
        {
            ("vale", new(172, 214), new(170, 190)), ("vila", new(288, 196), new(288, 172)), ("gruta", new(356, 116), new(312, 116)), ("mata", new(74, 184), new(76, 134)), ("bosque", new(104, 292), new(104, 254)),
            ("colinas", new(392, 188), new(392, 160)), ("campo", new(470, 244), new(470, 214)), ("serra", new(226, 84), new(226, 58)), ("lago", new(238, 308), new(238, 276)),
            ("charco", new(372, 306), new(372, 274)), ("costa", new(530, 212), new(556, 176)), ("mosteiro", new(440, 104), new(440, 70)),
        };

        /// <summary>As posições são as mesmas de Arte/pixellab/mapa_mundo.py.</summary>
        static void BuildWorldMap(PlayerController hero)
        {
            var map = UnityEngine.Object.FindFirstObjectByType<Hud>().gameObject.AddComponent<WorldMap>();
            SetReferences(map, ("player", hero), ("places", UnityEngine.Object.FindFirstObjectByType<MusicDirector>()), ("paper", ArtImporter.ImportSingle(WorldArt + "/mundo.png")), ("pin", ArtImporter.ImportSingle(WorldArt + "/mundo_alfinete.png")));
            var data = new SerializedObject(map);
            var list = data.FindProperty("regions");
            list.arraySize = MapPlaces.Length;
            for (int i = 0; i < MapPlaces.Length; i++)
            {
                var item = list.GetArrayElementAtIndex(i);
                item.FindPropertyRelative("id").stringValue = MapPlaces[i].id;
                item.FindPropertyRelative("ink").objectReferenceValue = ArtImporter.ImportSingle($"{WorldArt}/mundo_{MapPlaces[i].id}.png");
                item.FindPropertyRelative("center").vector2Value = MapPlaces[i].center;
                item.FindPropertyRelative("name").vector2Value = MapPlaces[i].name;
            }
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        // ---------------------------------------------------------------- uma cena por região
        static string[] BuildRegions()
        {
            EnsureFolder(RegionScenes);
            var paths = new List<string>();
            var (oldLayout, oldOrigin) = (layout, origin);
            for (int i = 0; i < Regions.Length; i++)
            {
                var region = Regions[i];
                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                layout = region;
                origin = CornerOf(i);
                // abrir outra cena descarrega o que nenhuma cena usa: a biblioteca é pedida de novo a cada região
                BuildRegion(region, RegionAreas()[i], Effects(), 40 + i);
                var path = $"{RegionScenes}/{RegionLoader.ScenePrefix}{region.id}.unity";
                EditorSceneManager.SaveScene(scene, path);
                paths.Add(path);
            }
            (layout, origin) = (oldLayout, oldOrigin);
            return paths.ToArray();
        }

        static void BuildRegion(RegionLayout region, Rect area, EffectLibrary library, int seed)
        {
            var root = new GameObject("Region " + region.id).transform;
            string art = $"{RegionArt}/{region.id}";
            BuildGround(art, art);
            BuildRelief(root, region, art);
            BuildRegionObjects(root, region, art);
            if (region.water is { Length: > 0 }) BuildWater(art, root);
            var walls = new GameObject("Walls");
            walls.transform.SetParent(root, false);
            foreach (var s in region.solids)
            {
                var box = walls.AddComponent<BoxCollider2D>();
                box.size = new Vector2(s.width, s.height) / Ppu;
                box.offset = ToWorld(s.x + s.width / 2f, s.y + s.height / 2f);
            }
            BuildBounds();

            var random = new System.Random(seed);
            for (int i = 0; i < region.monsters.Length; i++)
            {
                var enemy = BuildMonster(root, region.monsters[i].name, ToWorld(region.monsters[i].x, region.monsters[i].baseY), area, null, null, library, i);
                var data = new SerializedObject(enemy);
                data.FindProperty("level").intValue = random.Next(region.minLevel, region.maxLevel + 1);
                data.ApplyModifiedPropertiesWithoutUndo();
                // ninguém interrompe a conversa na porta da casa de barcos
                if (region.id == "lago" && Vector2.Distance(new Vector2(region.monsters[i].x, region.monsters[i].baseY), new Vector2(1940f, 2580f)) < 420f) During(enemy.gameObject, "Cena:red_almoco", "Cena:por_fim", hides: true);
                // na primeira visita, a trilha até a casa da Morgana está quieta. As criaturas dela acordam depois
                var monster = region.monsters[i];
                if (region.id == "mata" && Vector2.Distance(new Vector2(monster.x, monster.baseY), new Vector2(2283f, 1560f)) < 160f) During(enemy.gameObject, string.Empty, "Cena:cura", hides: true);
            }
            if (region.id == "bosque")
            {
                LinkSawmill(root, region);
                LinkWoods(root, region, art);
            }
            if (region.id == "lago") LinkLake(root, region, art);
            LinkFinalPlaces(root, region);
            if (region.id == "mata")
            {
                LinkChapel(root, region);
                LinkCureHouses(root, region);
                LinkGardens(root, region);
                Vector3 At(float x, float y) => ToWorld(x, y);
                Gather(root, new Color(0.45f, 0.75f, 1f), null, null, "lua", MoonCap(), At(2245f, 1339f), At(2009f, 1184f), At(1949f, 1016f), At(2396f, 1397f), At(2089f, 1498f));
                Gather(root, null, null, null, "galho", WoodItem(), At(1633f, 912f), At(1787f, 1013f), At(1673f, 1034f), At(1939f, 960f), At(2024f, 913f));
            }
            foreach (var ore in region.ores) BuildCaveObject(root, ore.name, Snap(ToWorld(ore.x, ore.baseY)), null, null);
            for (int i = 0; i < region.chests.Length; i++)
            {
                var chest = region.chests[i];
                var place = Snap(ToWorld(chest.x, chest.baseY));
                var sprite = LifeSprite(root, "bau", ArtImporter.ImportSingle(CaveArt + "/bau.png", 0.5f, 4f), 0, place);
                AddBox(sprite.gameObject, new Rect(-12f, 0f, 24f, 10f), 4f);
                BuildChest(root, sprite, place, $"Chest_{region.id}_{i + 1}", chest.coins, AllItems().Cast<ItemData>().First(x => x.Id == chest.item), chest.count);
            }
            // a porta da capela agora se abre: o texto dela fica na janela ao lado
            foreach (var text in region.texts) Examine(root, text.name, ToWorld(text.x + (text.name == "mata_capela" ? -72f : text.name == "bosque_serraria" ? -40f : text.name == "lago_barcos" ? 74f : text.name == "lago_ponta" ? 46f : text.name == "boca_fechada" && text.x < 1000f ? 62f : 0f), text.baseY - 4f), text.name.StartsWith("porta") || text.name.StartsWith("boca") || text.name.StartsWith("casa") ? 46f : 34f, 60f, text.name.StartsWith("placa") ? "Ler" : text.name.EndsWith("_porta") || text.name.Contains("_casa") || text.name.EndsWith("_tapada") ? "Bater" : "Examinar");
            foreach (var gate in region.gates)
            {
                bool wide = gate.side is "norte" or "sul";
                Vector2 inward = gate.side switch { "norte" => Vector2.down, "sul" => Vector2.up, "leste" => Vector2.left, _ => Vector2.right };
                // a beira do mapa tem parede: o portão fica logo antes dela
                Vector2 place = (Vector2)ToWorld(gate.x, gate.y) + inward * ((gate.side == "norte" ? 58f : 26f) / Ppu);
                Gate(root, region.id, gate.to, place, wide ? new Vector2(140f, 16f) : new Vector2(16f, 140f), ToWorld(gate.insideX, gate.insideY), inward);
            }
            BuildRegionLife(root, region, area, seed);
            BuildLurker(root, art, region.id == "mata");
        }

        /// <summary>Os paredões de pedra, desenhados sobre o chão e por baixo de tudo. Quem barra a passagem são as paredes da região.</summary>
        static void BuildRelief(Transform root, RegionLayout region, string art)
        {
            foreach (var cliff in region.relief ?? Array.Empty<ReliefSpot>())
            {
                var sprite = ArtImporter.ImportSingle($"{art}/{cliff.art}.png");
                var face = NewSprite(cliff.art, sprite, -60);
                face.transform.SetParent(root, false);
                face.transform.position = ToWorld(cliff.x + sprite.pivot.x, cliff.y + sprite.rect.height - sprite.pivot.y);
            }
        }

        static Vector3 Snap(Vector3 place) => new(Mathf.Round(place.x * Ppu) / Ppu, Mathf.Round(place.y * Ppu) / Ppu);

        static void BuildRegionObjects(Transform root, RegionLayout region, string art)
        {
            var prefabs = new Dictionary<string, GameObject>();
            int count = 0;
            foreach (var o in region.objects)
            {
                if (ruins.TryGetValue(o.name, out var ruin))
                {
                    BuildRuin(root, region, art, ruin, ToWorld(o.x, o.baseY), $"{region.id}_{o.name}_{count++}");
                    continue;
                }
                var known = Specs[o.name];
                bool dark = Abandoned.Contains(o.name);
                var spec = new ObjectSpec
                {
                    SortLine = known.SortLine, Shadow = known.Shadow, HasShadow = known.HasShadow && File.Exists($"{art}/{o.name}_sombra.png"), Order = known.Order, Solids = known.Solids, HidesHero = known.HidesHero,
                    Lamp = dark ? null : known.Lamp, WindowGlow = known.WindowGlow && !dark && File.Exists($"{art}/{o.name}_janela_acesa.png"), Art = art, Frames = known.Frames, Sways = known.Sways,
                };
                if (!prefabs.TryGetValue(o.name, out var prefab)) prefabs[o.name] = prefab = ObjectPrefab(o.name, spec, $"{Root}/Prefabs/Regions/{region.id}/{o.name}.prefab");
                var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab, root);
                instance.transform.position = ToWorld(o.x, o.baseY - spec.SortLine);
                if (o.name != "moinho") continue;
                var blades = Enumerable.Range(0, 12).Select(i => ArtImporter.ImportSingle($"{art}/pas_{i}.png")).ToArray();
                float height = ArtImporter.ImportSingle($"{art}/moinho.png", 0.5f, spec.SortLine).rect.height;
                var turning = LifeSprite(instance.transform, "pas", blades[0], 1, instance.transform.position + new Vector3(0f, height - 66f - spec.SortLine) / Ppu);
                Animate(turning.gameObject, blades, 14f);
            }
        }

        static void BuildRuin(Transform root, RegionLayout region, string art, Ruin ruin, Vector3 place, string id)
        {
            var frames = Enumerable.Range(0, Mathf.Max(1, ruin.frames)).Select(i => RuinSprite(art, ruin.name + (ruin.frames > 0 ? "_" + i : ""), ruin.sort)).ToArray();
            bool flat = ruin.solids.Length == 0;
            var image = LifeSprite(root, ruin.name, frames[0], ruin.name.StartsWith("musgo") ? -47 : flat ? -45 : 0, place);
            if (ruin.frames > 0) Animate(image.gameObject, frames, ruin.name is "mesa" or "altar" ? 7f : 5f);
            if (File.Exists($"{art}/{ruin.name}_sombra.png"))
            {
                var shadow = NewSprite("Shadow", ArtImporter.ImportSingle($"{art}/{ruin.name}_sombra.png"), -50);
                shadow.transform.SetParent(image.transform, false);
                shadow.transform.localPosition = new Vector3(4f, 3f) / Ppu;
            }
            foreach (var s in ruin.solids) AddBox(image.gameObject, new Rect(s.x, s.y, s.width, s.height), 0f);
            if (ruin.covers > 0f)
            {
                AddBox(image.gameObject, new Rect(-ruin.width / 2f + 6f, ruin.covers + 6f, ruin.width - 12f, ruin.height - ruin.covers - 22f), 0f).isTrigger = true;
                image.gameObject.AddComponent<FadeWhenCovering>();
            }
            UnityEngine.Rendering.Universal.Light2D flame = null;
            if (ruin.light > 0f)
            {
                flame = NewLight(image.gameObject, "Flame", UnityEngine.Rendering.Universal.Light2D.LightType.Point, FlameColor(ruin.tint), ruin.light);
                flame.transform.localPosition = new Vector3(ruin.lightX, ruin.lightY) / Ppu;
                flame.pointLightInnerRadius = 0.2f;
                flame.pointLightOuterRadius = ruin.lightRadius;
                flame.falloffIntensity = 0.55f;
            }
            if (!string.IsNullOrEmpty(ruin.changesTo))
            {
                var change = image.gameObject.AddComponent<ChangesUnseen>();
                SetReferences(change, ("changed", RuinSprite(art, ruin.changesTo, ruin.sort)));
                var data = new SerializedObject(change);
                data.FindProperty("id").stringValue = id;
                data.ApplyModifiedPropertiesWithoutUndo();
            }
            if (!string.IsNullOrEmpty(ruin.snuffsTo)) SetReferences(image.gameObject.AddComponent<BlowsOut>(), ("dark", RuinSprite(art, ruin.snuffsTo, ruin.sort)), ("flame", flame));
            if (string.IsNullOrEmpty(ruin.sound)) return;
            var sound = new SerializedObject(image.gameObject.AddComponent<NearSound>());
            sound.FindProperty("sound").intValue = (int)Enum.Parse(typeof(Sfx), ruin.sound);
            sound.ApplyModifiedPropertiesWithoutUndo();
        }

        static Color FlameColor(string tint) => tint switch { "roxo" => new Color(0.66f, 0.42f, 1f), "ciano" => new Color(0.4f, 0.9f, 1f), _ => new Color(1f, 0.62f, 0.3f) };

        static Sprite RuinSprite(string art, string name, float sort) => ArtImporter.ImportSingle($"{art}/{name}.png", 0.5f, sort);

        static void BuildLurker(Transform root, string art, bool anyHour)
        {
            var frames = Enumerable.Range(0, 2).Select(i => RuinSprite(art, "vulto_" + i, 4f)).ToArray();
            var lurker = LifeSprite(root, "Lurker", frames[0], 0, root.position).gameObject.AddComponent<Lurker>();
            SetList(lurker, "frames", frames);
            var data = new SerializedObject(lurker);
            data.FindProperty("anyHour").boolValue = anyHour;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static void BuildRegionLife(Transform root, RegionLayout region, Rect area, int seed)
        {
            var undergrowth = root.gameObject.AddComponent<Undergrowth>();
            SetList(undergrowth, "plants", UnityEngine.Object.FindObjectsByType<SpriteLoop>(FindObjectsSortMode.None).Where(l => SoftPlants.Contains(l.name)));
            var sun = root.gameObject.AddComponent<SunShadows>();
            SetList(sun, "shadows", UnityEngine.Object.FindObjectsByType<SpriteRenderer>(FindObjectsSortMode.None).Where(s => s.name == "Shadow"));
            if (region.id is not ("mata" or "serra" or "campo" or "lago")) BuildGrounds(root, null, null, region, origin, seed);
            foreach (var lamp in UnityEngine.Object.FindObjectsByType<UnityEngine.Rendering.Universal.Light2D>(FindObjectsSortMode.None).Where(l => l.name == "Lamp" && l.transform.parent.name == "lampiao")) AddMoth(lamp.transform);

            var none = Vector2.zero;
            FillAir(root, null, new[] { area }, region.id switch
            {
                "bosque" => new[] { Air("Leaf", LifeFrames("folha"), 3, 18, 7f, 0.4f, 1.1f, new Vector2(0.8f, -0.5f), 0.1f), Air("Firefly", Fireflies(), 1, 12, 5f, 0.6f, 1.6f, none, 1f, blinks: true) },
                "colinas" => new[] { Air("Butterfly", LifeFrames("borboleta"), 3, 9, 11f, 1.1f, 1.8f, none, 0f), Air("Leaf", LifeFrames("folha"), 3, 8, 9f, 0.5f, 1f, new Vector2(1.9f, -0.5f), 0.1f), Air("Firefly", Fireflies(), 1, 12, 5f, 0.6f, 1.6f, none, 1f, blinks: true) },
                "serra" => new[] { Air("Snow", LifeFrames("neve"), 3, 90, 1f, 0.5f, 1f, new Vector2(-0.55f, -1.5f), 0f, always: true) },
                "campo" => new[] { Air("Ash", LifeFrames("fuligem"), 3, 34, 1f, 0.7f, 1.2f, new Vector2(0.7f, -0.3f), 0f, always: true) },
                _ => new[] { Air("Firefly", Fireflies(), 1, 16, 5f, 0.5f, 1.4f, none, 0f, blinks: true, always: true) },
            });
            if (region.id is not ("mata" or "lago")) return;
            // neblina que nunca sai, por cima das copas
            var mists = LifeFrames("nevoa");
            for (int i = 0; i < 14; i++)
            {
                var mist = LifeSprite(root, "Mist", mists[i % mists.Length], 33, new Vector3(area.center.x - 5f, area.yMin + area.height * (i + 0.5f) / 14f));
                mist.drawMode = SpriteDrawMode.Tiled;
                mist.size = new Vector2(area.width + 20f, 3f);
                SetNumbers(mist.gameObject.AddComponent<Drift>(), ("speed", i % 2 == 0 ? 0.3f : 0.5f), ("span", 10f));
            }
        }
    }
}
