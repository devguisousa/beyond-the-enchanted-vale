using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Dialogue;
using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using UnityEngine.Tilemaps;

namespace EnchantedVale.EditorTools
{
    /// <summary>
    /// Monta o mapa da casa até a entrada do vilarejo a partir da arte exportada.
    /// Refaz a cena do zero: mudanças feitas à mão nela se perdem.
    /// Menu: Enchanted Vale > Construir caminho do vale.
    /// </summary>
    public static partial class ValleyRoadBuilder
    {
        const string Root = "Assets/_Project";
        const string EnvironmentArt = Root + "/Art/Environments/Valley";
        const string TileArt = Root + "/Art/Tilesets/GrassDirt";
        const string HeroArt = Root + "/Art/Characters/Hero";
        const string LayoutPath = Root + "/Editor/ValleyRoad/valley_road_layout.json";
        const string InputPath = "Assets/Settings/InputSystem_Actions.inputactions";
        const string Materials = "Packages/com.unity.render-pipelines.universal/Runtime/Materials/";
        public const string ScenePath = Root + "/Scenes/ValleyRoad.unity";
        const float Ppu = ArtImporter.PixelsPerUnit;
        const int ViewWidth = 640, ViewHeight = 360;

        [Serializable] class Layout
        {
            public int width, height, tile, columns, rows, fullGrass;
            public int[] tiles;
            public Placement[] objects;
            public Building[] buildings;
            public Water[] water;
            public Box[] waterSolids;
        }

        /// <summary>Canto do alto à esquerda, em pixels do mapa.</summary>
        [Serializable] class Water { public string art; public float x, y; public int frames; }
        [Serializable] class Box { public float x, y, width, height; }

        /// <summary>Medidas em pixels, relativas ao centro e à base do desenho.</summary>
        [Serializable] class Building { public string name; public float wall, door, window, smokeX, smokeY, height; public bool hasWindow, hasSmoke; }

        [Serializable] class Placement { public string name; public float x, baseY; }

        /// <summary>Medidas em pixels, relativas ao centro e à base do objeto.</summary>
        class ObjectSpec
        {
            public float SortLine = 5;
            public Vector2 Shadow = new(4, 2);
            public bool HasShadow = true;
            public int Order;
            public Rect[] Solids = Array.Empty<Rect>();   // x a partir do centro, y para cima a partir da base
            public Rect? HidesHero;                       // área em que os pés do herói ficam atrás do desenho
            public (Vector2 position, float intensity, float radius)? Lamp;
            public float? PromptHeight;                   // tem texto para ler
            public bool WindowGlow;                       // janelas que acendem à noite
            public string Art = EnvironmentArt;
            public int Frames;                            // mais de um desenho: animação contínua
            public bool Sways;                            // balança com o vento
        }

// a área em que a árvore clareia foi medida no desenho: fora dela, menos de um quarto do herói fica tapado.
        // desconta os pés dele, que também acionam o gatilho
        static ObjectSpec TreeSpec(Vector2 shadow, float trunk, Rect hides) => new() { Shadow = shadow, Solids = new[] { new Rect(-trunk, 0, trunk * 2f, 12) }, HidesHero = hides };
        static readonly ObjectSpec Bush = new() { SortLine = 4, Shadow = new Vector2(3, 3), Solids = new[] { new Rect(-14, 0, 28, 9) } };
        static readonly ObjectSpec Stone = new() { SortLine = 4, Shadow = new Vector2(2, 2), Solids = new[] { new Rect(-9, 0, 18, 8) } };
        static readonly ObjectSpec Plant = new() { SortLine = 2, HasShadow = false, Frames = 8, Sways = true };

        static readonly Dictionary<string, ObjectSpec> Specs = new()
        {
            ["casa"] = new ObjectSpec { SortLine = 12, Shadow = new Vector2(8, 8), Solids = new[] { new Rect(-104, 3, 206, 57), new Rect(-25, -3, 50, 13) }, HidesHero = new Rect(-100, 64, 200, 126), Lamp = (new Vector2(-56, 54), 0.55f, 2.0f), WindowGlow = true },
            ["arvore1"] = TreeSpec(new(14, 3), 15f, new Rect(-58, 18, 118, 128)), ["arvore2"] = TreeSpec(new(14, 3), 15f, new Rect(-59, 18, 120, 130)),
            ["arvore3"] = TreeSpec(new(8, 3), 13f, new Rect(-26, 18, 52, 120)), ["arvore4"] = TreeSpec(new(8, 3), 13f, new Rect(-34, 18, 70, 124)), ["arvore8"] = TreeSpec(new(8, 3), 13f, new Rect(-26, 18, 52, 96)),
            ["arvore5"] = TreeSpec(new(12, 3), 15f, new Rect(-55, 18, 108, 102)), ["arvore6"] = TreeSpec(new(12, 3), 15f, new Rect(-55, 18, 108, 102)), ["arvore7"] = TreeSpec(new(6, 2), 7f, new Rect(-20, 18, 40, 50)),
            ["arbusto1"] = Bush, ["arbusto2"] = Bush, ["arbusto3"] = Bush, ["arbusto4"] = Bush, ["arbusto5"] = Bush,
            ["capim1"] = Plant, ["capim2"] = Plant, ["capim3"] = Plant, ["samambaia"] = Plant, ["taboa"] = Plant,
            ["cogumelos"] = new ObjectSpec { SortLine = 2, HasShadow = false },
            ["pedra1"] = Stone, ["pedra2"] = Stone, ["pedra3"] = Stone,
            ["flores1"] = Plant, ["flores2"] = Plant, ["flores3"] = Plant, ["flores4"] = Plant,
            ["muro"] = new ObjectSpec { Solids = new[] { new Rect(-58, 1, 117, 12) } },
            ["cerca"] = new ObjectSpec { Solids = new[] { new Rect(-61, 0, 122, 11) } },
            ["barril"] = new ObjectSpec { Solids = new[] { new Rect(-12, 1, 24, 12) } },
            ["toco"] = new ObjectSpec { Solids = new[] { new Rect(-18, 0, 36, 12) } },
            ["lampiao"] = new ObjectSpec { Solids = new[] { new Rect(-7, 0, 14, 8) }, Lamp = (new Vector2(0, 36), 1.0f, 3.2f) },
            ["placa"] = new ObjectSpec { Solids = new[] { new Rect(-7, 0, 14, 8) }, PromptHeight = 70 },
            ["marco1"] = new ObjectSpec { SortLine = 6, Solids = new[] { new Rect(-13, 0, 26, 12) }, PromptHeight = 76 },
            ["marco2"] = new ObjectSpec { SortLine = 6, Solids = new[] { new Rect(-11, 0, 22, 11) } },
            ["marco3"] = new ObjectSpec { SortLine = 6, Solids = new[] { new Rect(-15, 0, 30, 13) } },
            ["portao"] = new ObjectSpec { SortLine = 8, Shadow = new Vector2(6, 2), Solids = new[] { new Rect(-77, 0, 26, 14), new Rect(51, 0, 26, 14) } },
        };

        /// <summary>O mesmo desenho com outro texto, por exemplo.</summary>
        static string PrefabFor(string name) => name is "placa_fechado" or "placa_vila" ? "placa" : name;

        static Layout layout;
        static Vector2 origin;                            // canto da área que está sendo montada
        static Material lit, unlit;

        [MenuItem("Enchanted Vale/Construir caminho do vale")]
        public static void Build()
        {
            layout = LoadLayout(LayoutPath);
            regionList = null;
            texts = null; // relê Falas.txt a cada construção
            lit = AssetDatabase.LoadAssetAtPath<Material>(Materials + "Sprite-Lit-Default.mat");
            unlit = AssetDatabase.LoadAssetAtPath<Material>(Materials + "Sprite-Unlit-Default.mat");

            ConfigureProject();
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            origin = Vector2.zero;
            BuildGround();
            BuildObjects("Environment");
            var hero = BuildHero();
            BuildCamera(hero.transform);
            var time = BuildTime(hero);
            AddExpression(BuildMorgana(hero), "Morgana", hero, time);
            var fader = BuildHud(hero, time);
            var garden = BuildGarden(time);
            var saves = BuildSaves(hero, time, garden);
            BuildPauseMenu(hero, saves);
            BuildInterior(hero, time, fader, saves);
            BuildBounds();
            BuildVillage(hero, time, fader);
            ConnectDialogues(BuildDialogueBox(time));
            ListPeople();
            BuildAmbientLight(time);
            BuildSound(hero, time);
            SetReferences(new GameObject("Village Mood").AddComponent<VillageMood>(), ("time", time), ("places", UnityEngine.Object.FindFirstObjectByType<MusicDirector>()), ("view", UnityEngine.Object.FindFirstObjectByType<CameraFollow>().GetComponent<UniversalAdditionalCameraData>()));
            BuildLife(hero, time);
            BuildRegionLinks(hero, time, fader, saves);
            BuildWorldMap(hero);
            SetReferences(saves, ("places", UnityEngine.Object.FindFirstObjectByType<MusicDirector>()), ("hud", UnityEngine.Object.FindFirstObjectByType<Hud>()));

            EnsureFolder(Path.GetDirectoryName(ScenePath));
            EditorSceneManager.SaveScene(scene, ScenePath);
            var regions = BuildRegions().Concat(BuildPlaces()).ToArray();
            BuildMainMenu();
            EditorBuildSettings.scenes = new[] { MenuScenePath, ScenePath }.Concat(regions).Select(p => new EditorBuildSettingsScene(p, true)).ToArray();
            AssetDatabase.SaveAssets();
            Debug.Log("[Vale] Cena construída em " + ScenePath);
        }

        // ------------------------------------------------------------ projeto
        static void ConfigureProject()
        {
            // define a pasta dos jogos salvos: mudar depois deixa os antigos para trás
            PlayerSettings.companyName = "EnchantedVale";
            PlayerSettings.productName = "Beyond the Enchanted Vale";
            PlayerSettings.defaultScreenWidth = 1280;
            PlayerSettings.defaultScreenHeight = 720;
            PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
            PlayerSettings.resizableWindow = true;

            // entra no modo de jogo sem recarregar todo o código: mais rápido e leve
            EditorSettings.enterPlayModeOptionsEnabled = true;
            EditorSettings.enterPlayModeOptions = EnterPlayModeOptions.DisableDomainReload;

            // objetos mais abaixo na tela ficam na frente
            var renderer = new SerializedObject(AssetDatabase.LoadMainAssetAtPath("Assets/Settings/Renderer2D.asset"));
            renderer.FindProperty("m_TransparencySortMode").intValue = (int)TransparencySortMode.CustomAxis;
            renderer.FindProperty("m_TransparencySortAxis").vector3Value = Vector3.up;
            renderer.ApplyModifiedPropertiesWithoutUndo();

            var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/UniversalRP.asset");
            pipeline.supportsHDR = false;
            pipeline.msaaSampleCount = 1;
            EditorUtility.SetDirty(pipeline);
        }

        // ------------------------------------------------------------ cena
        /// <summary>A câmera de 640x360, ampliada em passos inteiros. O menu e o jogo usam a mesma.</summary>
        static void SetView(GameObject go)
        {
            go.transform.position = new Vector3(0f, 0f, -10f);
            var camera = go.AddComponent<Camera>();
            camera.orthographic = true;
            camera.orthographicSize = ViewHeight / Ppu / 2f;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = Color.black;
            go.AddComponent<AudioListener>();
            camera.GetUniversalAdditionalCameraData().renderPostProcessing = false;

            var pixelPerfect = go.AddComponent<PixelPerfectCamera>();
            pixelPerfect.assetsPPU = ArtImporter.PixelsPerUnit;
            pixelPerfect.refResolutionX = ViewWidth;
            pixelPerfect.refResolutionY = ViewHeight;
            pixelPerfect.gridSnapping = PixelPerfectCamera.GridSnapping.UpscaleRenderTexture;
            pixelPerfect.cropFrame = PixelPerfectCamera.CropFrame.Windowbox;
        }

        static void BuildCamera(Transform hero)
        {
            var go = new GameObject("Main Camera") { tag = "MainCamera" };
            SetView(go);

            var follow = go.AddComponent<CameraFollow>();
            var data = new SerializedObject(follow);
            data.FindProperty("target").objectReferenceValue = hero;
            var areas = data.FindProperty("areas");
            var rooms = LoadRooms();
            // as grutas e as regiões, cada uma com a própria beirada
            var caves = CaveAreas().Concat(RegionAreas()).Concat(PlaceAreas().Select(p => p.area)).ToArray();
            areas.arraySize = 3 + rooms.Length + caves.Length;
            for (int i = 0; i < caves.Length; i++) areas.GetArrayElementAtIndex(3 + rooms.Length + i).rectValue = caves[i];
            for (int i = 0; i < rooms.Length; i++) areas.GetArrayElementAtIndex(3 + i).rectValue = new Rect(RoomPlaces[rooms[i].name], new Vector2(rooms[i].width, rooms[i].height) / Ppu);
            areas.GetArrayElementAtIndex(0).rectValue = new Rect(0f, 0f, layout.width / Ppu, layout.height / Ppu);
            areas.GetArrayElementAtIndex(1).rectValue = new Rect(RoomOrigin, RoomSize / Ppu);
            var village = LoadLayout(VillageLayoutPath);
            areas.GetArrayElementAtIndex(2).rectValue = new Rect(VillageOrigin, new Vector2(village.width, village.height) / Ppu);
            data.FindProperty("halfView").vector2Value = new Vector2(ViewWidth, ViewHeight) / Ppu / 2f;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <param name="art">Pasta com o chão. Cada região tem o seu.</param>
        static void BuildGround(string art = TileArt, string tileFolder = TileArt)
        {
            var center = new Vector2(0.5f, 0.5f);
            var tiles = ArtImporter.ImportSheet(art + "/grama_terra.png", layout.tile, center).Select(s => TileFor(s, tileFolder)).ToList();
            tiles.Add(TileFor(ArtImporter.ImportSingle(art + "/grama_lisa.png"), tileFolder));

            var grid = new GameObject("Ground").AddComponent<Grid>();
            grid.transform.position = new Vector3(origin.x, origin.y + layout.height / Ppu - layout.rows, 0f);
            var map = new GameObject("Grass and Dirt").AddComponent<Tilemap>();
            map.transform.SetParent(grid.transform, false);
            var renderer = map.gameObject.AddComponent<TilemapRenderer>();
            renderer.sortingOrder = -100;
            renderer.sharedMaterial = lit;

            for (int i = 0; i < layout.tiles.Length; i++)
            {
                var cell = new Vector3Int(i % layout.columns, layout.rows - 1 - i / layout.columns, 0);
                bool mirrored = layout.tiles[i] == 17;
                map.SetTile(cell, tiles[mirrored ? layout.fullGrass : layout.tiles[i]]);
                if (mirrored) map.SetTransformMatrix(cell, Matrix4x4.Scale(new Vector3(-1f, 1f, 1f)));
            }

            // manchas largas de tom, para o gramado não parecer uma grade
            var patches = NewSprite("Grass Patches", ArtImporter.ImportSingle(art + "/manchas_grama.png"), -95);
            patches.transform.SetParent(grid.transform, false);
            patches.transform.position = (Vector3)origin + new Vector3(layout.width, layout.height) / Ppu / 2f;
            patches.drawMode = SpriteDrawMode.Tiled;
            patches.size = new Vector2(layout.width, layout.height) / Ppu;
        }

        static void BuildObjects(string parentName)
        {
            var parent = new GameObject(parentName).transform;
            var scenery = layout.objects.Where(o => o.name != PlotName).ToArray();
            var prefabs = scenery.Select(o => PrefabFor(o.name)).Distinct().ToDictionary(n => n, n => ObjectPrefab(n));
            foreach (var o in scenery)
            {
                var type = PrefabFor(o.name);
                var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefabs[type], parent);
                instance.transform.position = ToWorld(o.x, o.baseY - Specs[type].SortLine);
                if (instance.TryGetComponent(out DialogueTrigger trigger)) SetReferences(trigger, ("dialogue", TextFor(o.name)));
            }
        }

        static GameObject ObjectPrefab(string name, ObjectSpec spec = null, string path = null)
        {
            spec ??= Specs[name];
            var frames = Enumerable.Range(0, spec.Frames).Select(i => ArtImporter.ImportSingle($"{spec.Art}/{name}_{i}.png", 0.5f, spec.SortLine)).ToArray();
            var root = NewSprite(name, spec.Frames > 0 ? frames[0] : ArtImporter.ImportSingle($"{spec.Art}/{name}.png", 0.5f, spec.SortLine), spec.Order).gameObject;
            if (spec.Frames > 0) Animate(root, frames, spec.Sways ? 6f : 8f, spec.Sways ? 0.7f : 0f);
            if (spec.Art == VillageArt) AddVillageDetails(root, name, spec.SortLine);
            if (spec.HasShadow)
            {
                var shadow = NewSprite("Shadow", ArtImporter.ImportSingle($"{spec.Art}/{name}_sombra.png"), -50);
                shadow.transform.SetParent(root.transform, false);
                shadow.transform.localPosition = new Vector3(spec.Shadow.x, spec.Shadow.y - spec.SortLine) / Ppu;
            }
            foreach (var r in spec.Solids) AddBox(root, r, spec.SortLine);
            if (spec.HidesHero.HasValue)
            {
                AddBox(root, spec.HidesHero.Value, spec.SortLine).isTrigger = true;
                root.AddComponent<FadeWhenCovering>();
            }
            if (spec.Lamp.HasValue)
            {
                var (position, intensity, radius) = spec.Lamp.Value;
                var light = NewLight(root, "Lamp", Light2D.LightType.Point, new Color(1f, 0.6f, 0.28f), intensity);
                light.transform.localPosition = new Vector3(position.x, position.y - spec.SortLine) / Ppu;
                light.pointLightInnerRadius = 0.15f;
                light.pointLightOuterRadius = radius;
                light.falloffIntensity = 0.5f;
                SetReferences(light.gameObject.AddComponent<NightGlow>(), ("lamp", light));
            }
            if (spec.WindowGlow)
            {
                var glow = NewSprite("Window Glow", ArtImporter.ImportSingle($"{spec.Art}/{name}_janela_acesa.png", 0.5f, spec.SortLine), 1);
                glow.sharedMaterial = unlit;
                glow.transform.SetParent(root.transform, false);
                SetReferences(glow.gameObject.AddComponent<NightGlow>(), ("sprite", glow));
            }
            if (spec.PromptHeight.HasValue) AddDialogue(root, spec.PromptHeight.Value - spec.SortLine, name is "placa" or "quadro" ? "Ler" : "Examinar");
            return SavePrefab(root, path ?? Root + "/Prefabs/Environment/" + name + ".prefab");
        }

        static BoxCollider2D AddBox(GameObject root, Rect pixels, float sortLine)
        {
            var box = root.AddComponent<BoxCollider2D>();
            box.size = pixels.size / Ppu;
            box.offset = new Vector2(pixels.center.x, pixels.center.y - sortLine) / Ppu;
            return box;
        }

        static PlayerController BuildHero()
        {
            var root = NewCharacter("Hero", HeroArt, "heroi", "HeroSprites", HeroWalkCycle, HeroRunCycle, out var view);
            var body = root.GetComponent<Rigidbody2D>();
            body.interpolation = RigidbodyInterpolation2D.Interpolate;
            body.collisionDetectionMode = CollisionDetectionMode2D.Continuous;

            var player = root.AddComponent<PlayerController>();
            SetReferences(player, ("view", view), ("moveAction", ActionReference("Player/Move")), ("runAction", ActionReference("Player/Sprint")));
            SetHeroActions(root.GetComponent<HeroActions>(), view);
            SetReferences(root.AddComponent<HeroCombat>(), ("view", view), ("image", root.GetComponent<SpriteRenderer>()), ("effects", Effects()));
            SetReferences(root.AddComponent<HeroMagic>(), ("view", view), ("effects", Effects()));
            var reveal = Glow(root.transform, "Reveal Light", root.transform.position + Vector3.up * 0.8f, new Color(0.66f, 0.92f, 1f), 0f, 6f);
            SetReferences(root.AddComponent<HeroLight>(), ("player", root.GetComponent<PlayerController>()), ("combat", root.GetComponent<HeroCombat>()), ("glow", reveal), ("effects", Effects()));
            SetReferences(root.AddComponent<PlayerInteractor>(), ("interactAction", ActionReference("Player/Interact")));
            SetStartingItems(root.GetComponent<PlayerInventory>());

            var instance = (GameObject)PrefabUtility.InstantiatePrefab(SavePrefab(root, Root + "/Prefabs/Characters/Hero.prefab"));
            instance.transform.position = ToWorld(396, 676);
            return instance.GetComponent<PlayerController>();
        }

        // distância coberta em um ciclo de passos; acompanha as velocidades de MovementSettings
        const float HeroWalkCycle = 1.6f, HeroRunCycle = 2.6f;

        static void BuildBounds()
        {
            var edge = new GameObject("Bounds").AddComponent<EdgeCollider2D>();
            float right = layout.width - 4f, bottom = layout.height - 4f;
            Vector2 a = ToWorld(4, 40), b = ToWorld(right, 40), c = ToWorld(right, bottom), d = ToWorld(4, bottom);
            edge.points = new[] { a, b, c, d, a };
        }

        static void BuildAmbientLight(GameTime time)
        {
            var root = new GameObject("Lighting");
            var ambient = NewLight(root, "Ambient", Light2D.LightType.Global, Color.white, 1f);
            var hero = UnityEngine.Object.FindFirstObjectByType<PlayerController>().transform;
            var lighting = root.AddComponent<DayLighting>();
            SetReferences(lighting, ("ambient", ambient), ("time", time), ("viewer", hero), ("lamp", hero.Find("Cave Lamp").GetComponent<Light2D>()));
            var data = new SerializedObject(lighting);
            var caves = CaveAreas().Concat(PlaceAreas().Select(p => p.area)).ToArray();
            data.FindProperty("caves").arraySize = caves.Length;
            for (int i = 0; i < caves.Length; i++) data.FindProperty("caves").GetArrayElementAtIndex(i).rectValue = caves[i];
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        // ------------------------------------------------------------ apoio
        static Vector3 ToWorld(float px, float pyFromTop, float z = 0f) => new(origin.x + px / Ppu, origin.y + (layout.height - pyFromTop) / Ppu, z);

        static Layout LoadLayout(string path) => JsonUtility.FromJson<Layout>(File.ReadAllText(path));

        static SpriteRenderer NewSprite(string name, Sprite sprite, int order)
        {
            var renderer = new GameObject(name).AddComponent<SpriteRenderer>();
            renderer.sprite = sprite;
            renderer.sharedMaterial = lit;
            renderer.sortingOrder = order;
            renderer.spriteSortPoint = SpriteSortPoint.Pivot;
            return renderer;
        }

        static Light2D NewLight(GameObject parent, string name, Light2D.LightType type, Color color, float intensity)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent.transform, false);
            var light = go.AddComponent<Light2D>();
            light.lightType = type;
            light.color = color;
            light.intensity = intensity;
            light.targetSortingLayers = SortingLayer.layers.Select(l => l.id).ToArray();
            return light;
        }

        static TileBase TileFor(Sprite sprite, string folder)
        {
            var tile = LoadOrCreate<Tile>($"{folder}/Tiles/{sprite.name}.asset");
            tile.sprite = sprite;
            tile.colliderType = Tile.ColliderType.None;
            EditorUtility.SetDirty(tile);
            return tile;
        }

        static PhysicsMaterial2D SlipperyMaterial()
        {
            const string path = Root + "/Settings/Character.physicsMaterial2D";
            var material = AssetDatabase.LoadAssetAtPath<PhysicsMaterial2D>(path);
            if (material != null) return material;
            EnsureFolder(Path.GetDirectoryName(path));
            material = new PhysicsMaterial2D { friction = 0f, bounciness = 0f };
            AssetDatabase.CreateAsset(material, path);
            return material;
        }

        static InputActionReference ActionReference(string path)
        {
            var parts = path.Split('/');
            return AssetDatabase.LoadAllAssetsAtPath(InputPath).OfType<InputActionReference>()
                .First(r => r.action != null && r.action.actionMap.name == parts[0] && r.action.name == parts[1]);
        }

        static void SetReferences(Component target, params (string field, UnityEngine.Object value)[] values)
        {
            var data = new SerializedObject(target);
            foreach (var (field, value) in values) data.FindProperty(field).objectReferenceValue = value;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static T LoadOrCreate<T>(string path) where T : ScriptableObject
        {
            var asset = AssetDatabase.LoadAssetAtPath<T>(path);
            if (asset != null) return asset;
            EnsureFolder(Path.GetDirectoryName(path));
            asset = ScriptableObject.CreateInstance<T>();
            AssetDatabase.CreateAsset(asset, path);
            return asset;
        }

        static GameObject SavePrefab(GameObject source, string path)
        {
            EnsureFolder(Path.GetDirectoryName(path));
            var prefab = PrefabUtility.SaveAsPrefabAsset(source, path);
            UnityEngine.Object.DestroyImmediate(source);
            return prefab;
        }

        static void EnsureFolder(string path)
        {
            path = path.Replace('\\', '/');
            if (AssetDatabase.IsValidFolder(path)) return;
            var parent = Path.GetDirectoryName(path)!.Replace('\\', '/');
            EnsureFolder(parent);
            AssetDatabase.CreateFolder(parent, Path.GetFileName(path));
        }
    }
}
