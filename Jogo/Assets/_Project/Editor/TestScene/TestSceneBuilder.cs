using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using EnchantedVale.Characters;
using EnchantedVale.Player;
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
    /// Monta a cena de teste do terreno da casa a partir da arte exportada.
    /// Menu: Enchanted Vale > Construir cena de teste.
    /// </summary>
    public static class TestSceneBuilder
    {
        const string Root = "Assets/_Project";
        const string EnvironmentArt = Root + "/Art/Environments/FamilyHouse";
        const string TileArt = Root + "/Art/Tilesets/GrassDirt";
        const string HeroArt = Root + "/Art/Characters/Hero";
        const string LayoutPath = Root + "/Editor/TestScene/family_house_layout.json";
        const string InputPath = "Assets/Settings/InputSystem_Actions.inputactions";
        const string Materials = "Packages/com.unity.render-pipelines.universal/Runtime/Materials/";
        public const string ScenePath = Root + "/Scenes/FamilyHouseTest.unity";
        const float Ppu = ArtImporter.PixelsPerUnit;

        [Serializable] class Layout
        {
            public int width, height, tile, columns, rows, fullGrass;
            public int[] tiles;
            public Placement[] objects;
        }

        [Serializable] class Placement { public string name; public float x, baseY; }

        /// <summary>Medidas em pixels, relativas ao centro e à base do objeto.</summary>
        class ObjectSpec
        {
            public float SortLine = 5;
            public Vector2 Shadow = new(4, 2);
            public Rect[] Solids;      // x a partir do centro, y para cima a partir da base
        }

        static readonly Dictionary<string, ObjectSpec> Specs = new()
        {
            ["casa"] = new ObjectSpec { SortLine = 12, Shadow = new Vector2(8, 8), Solids = new[] { new Rect(-104, 3, 206, 57), new Rect(-25, -3, 50, 13) } },
            ["arvore1"] = new ObjectSpec { Shadow = new Vector2(14, 3), Solids = new[] { new Rect(-15, 0, 30, 12) } },
            ["arvore2"] = new ObjectSpec { Shadow = new Vector2(14, 3), Solids = new[] { new Rect(-15, 0, 30, 12) } },
            ["muro"] = new ObjectSpec { Solids = new[] { new Rect(-58, 1, 117, 12) } },
            ["cerca"] = new ObjectSpec { Solids = new[] { new Rect(-61, 0, 122, 11) } },
            ["barril"] = new ObjectSpec { Solids = new[] { new Rect(-12, 1, 24, 12) } },
            ["toco"] = new ObjectSpec { Solids = new[] { new Rect(-18, 0, 36, 12) } },
            ["lampiao"] = new ObjectSpec { Solids = new[] { new Rect(-7, 0, 14, 8) } },
        };

        static Layout layout;
        static Material lit, unlit;

        [MenuItem("Enchanted Vale/Construir cena de teste")]
        public static void Build()
        {
            layout = JsonUtility.FromJson<Layout>(File.ReadAllText(LayoutPath));
            lit = AssetDatabase.LoadAssetAtPath<Material>(Materials + "Sprite-Lit-Default.mat");
            unlit = AssetDatabase.LoadAssetAtPath<Material>(Materials + "Sprite-Unlit-Default.mat");

            ConfigureProject();
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            BuildCamera();
            BuildGround();
            var house = BuildObjects();
            BuildHero();
            BuildBounds();
            BuildLights(house);

            EnsureFolder(Path.GetDirectoryName(ScenePath));
            EditorSceneManager.SaveScene(scene, ScenePath);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
            AssetDatabase.SaveAssets();
            Debug.Log("[Vale] Cena de teste construída em " + ScenePath);
        }

        // ------------------------------------------------------------ projeto
        static void ConfigureProject()
        {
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
        static void BuildCamera()
        {
            var go = new GameObject("Main Camera") { tag = "MainCamera" };
            go.transform.position = new Vector3(layout.width / Ppu / 2f, layout.height / Ppu / 2f, -10f);
            var camera = go.AddComponent<Camera>();
            camera.orthographic = true;
            camera.orthographicSize = layout.height / Ppu / 2f;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = Color.black;
            go.AddComponent<AudioListener>();
            camera.GetUniversalAdditionalCameraData().renderPostProcessing = false;

            var pixelPerfect = go.AddComponent<PixelPerfectCamera>();
            pixelPerfect.assetsPPU = ArtImporter.PixelsPerUnit;
            pixelPerfect.refResolutionX = layout.width;
            pixelPerfect.refResolutionY = layout.height;
            pixelPerfect.gridSnapping = PixelPerfectCamera.GridSnapping.UpscaleRenderTexture;
            pixelPerfect.cropFrame = PixelPerfectCamera.CropFrame.Windowbox;
        }

        static void BuildGround()
        {
            var center = new Vector2(0.5f, 0.5f);
            var tiles = ArtImporter.ImportSheet(TileArt + "/grama_terra.png", layout.tile, center).Select(TileFor).ToList();
            tiles.Add(TileFor(ArtImporter.ImportSingle(TileArt + "/grama_lisa.png")));

            var grid = new GameObject("Ground").AddComponent<Grid>();
            grid.transform.position = new Vector3(0f, layout.height / Ppu - layout.rows, 0f);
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

            var decoration = NewSprite("Ground Decoration", ArtImporter.ImportSingle(EnvironmentArt + "/chao_decoracao.png"), -90);
            decoration.transform.SetParent(grid.transform, false);
            decoration.transform.position = new Vector3(layout.width / Ppu / 2f, layout.height / Ppu / 2f, 0f);
        }

        static GameObject BuildObjects()
        {
            var parent = new GameObject("Environment").transform;
            var prefabs = layout.objects.Select(o => o.name).Distinct().ToDictionary(n => n, ObjectPrefab);
            GameObject house = null;
            foreach (var o in layout.objects)
            {
                var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefabs[o.name], parent);
                instance.transform.position = ToWorld(o.x, o.baseY - Specs[o.name].SortLine);
                if (o.name == "casa") house = instance;
            }
            return house;
        }

        static GameObject ObjectPrefab(string name)
        {
            var spec = Specs[name];
            var root = NewSprite(name, ArtImporter.ImportSingle($"{EnvironmentArt}/{name}.png", 0.5f, spec.SortLine), 0).gameObject;
            var shadow = NewSprite("Shadow", ArtImporter.ImportSingle($"{EnvironmentArt}/{name}_sombra.png"), -50);
            shadow.transform.SetParent(root.transform, false);
            shadow.transform.localPosition = new Vector3(spec.Shadow.x, spec.Shadow.y - spec.SortLine) / Ppu;
            foreach (var r in spec.Solids)
            {
                var box = root.AddComponent<BoxCollider2D>();
                box.size = r.size / Ppu;
                box.offset = new Vector2(r.center.x, r.center.y - spec.SortLine) / Ppu;
            }
            if (name == "casa")
            {
                var glow = NewSprite("Window Glow", ArtImporter.ImportSingle(EnvironmentArt + "/casa_janela_acesa.png", 0.5f, spec.SortLine), 1);
                glow.sharedMaterial = unlit;
                glow.color = new Color(1f, 1f, 1f, 0f);
                glow.transform.SetParent(root.transform, false);
            }
            return SavePrefab(root, Root + "/Prefabs/Environment/" + name + ".prefab");
        }

        static void BuildHero()
        {
            const int cell = 80, feetFromTop = 65;
            var frames = ArtImporter.ImportSheet(HeroArt + "/heroi.png", cell, new Vector2(0.5f, (cell - feetFromTop) / (float)cell));
            var set = LoadOrCreate<CharacterSpriteSet>(Root + "/ScriptableObjects/Characters/HeroSprites.asset");
            set.SetFrames(frames);
            EditorUtility.SetDirty(set);

            var renderer = NewSprite("Hero", frames[0], 0);
            var root = renderer.gameObject;
            var body = root.AddComponent<Rigidbody2D>();
            body.gravityScale = 0f;
            body.freezeRotation = true;
            body.interpolation = RigidbodyInterpolation2D.Interpolate;
            body.collisionDetectionMode = CollisionDetectionMode2D.Continuous;
            var feet = root.AddComponent<CapsuleCollider2D>();
            feet.direction = CapsuleDirection2D.Horizontal;
            feet.size = new Vector2(16f, 8f) / Ppu;
            feet.offset = new Vector2(0f, 2f) / Ppu;
            feet.sharedMaterial = SlipperyMaterial();

            var shadow = NewSprite("Shadow", ArtImporter.ImportSingle(HeroArt + "/heroi_sombra.png"), -40);
            shadow.transform.SetParent(root.transform, false);
            shadow.transform.localPosition = new Vector3(3f, 1f) / Ppu;

            var view = root.AddComponent<CharacterView>();
            SetReferences(view, ("spriteSet", set));
            var player = root.AddComponent<PlayerController>();
            SetReferences(player, ("view", view), ("moveAction", ActionReference("Player/Move")), ("runAction", ActionReference("Player/Sprint")));

            var prefab = SavePrefab(root, Root + "/Prefabs/Characters/Hero.prefab");
            var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            instance.transform.position = ToWorld(298, 276);
        }

        static void BuildBounds()
        {
            var edge = new GameObject("Bounds").AddComponent<EdgeCollider2D>();
            Vector2 a = ToWorld(4, 36), b = ToWorld(636, 36), c = ToWorld(636, 358), d = ToWorld(4, 358);
            edge.points = new[] { a, b, c, d, a };
        }

        static void BuildLights(GameObject house)
        {
            var root = new GameObject("Lighting");
            var ambient = NewLight(root, "Ambient", Light2D.LightType.Global, Color.white, 1f);
            var warm = new Color(1f, 0.6f, 0.28f);
            var lamp = PointLight(root, "Lantern", 348, 200, warm, 1.0f, 3.2f);
            var window = PointLight(root, "Window", 232, 156, warm, 0.55f, 2.0f);

            var preview = root.AddComponent<DayNightPreview>();
            var glow = house.transform.Find("Window Glow").GetComponent<SpriteRenderer>();
            var data = new SerializedObject(preview);
            data.FindProperty("ambient").objectReferenceValue = ambient;
            SetArray(data.FindProperty("lamps"), lamp, window);
            SetArray(data.FindProperty("glows"), glow);
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        // ------------------------------------------------------------ apoio
        static Vector3 ToWorld(float px, float pyFromTop) => new(px / Ppu, (layout.height - pyFromTop) / Ppu, 0f);

        static SpriteRenderer NewSprite(string name, Sprite sprite, int order)
        {
            var renderer = new GameObject(name).AddComponent<SpriteRenderer>();
            renderer.sprite = sprite;
            renderer.sharedMaterial = lit;
            renderer.sortingOrder = order;
            renderer.spriteSortPoint = SpriteSortPoint.Pivot;
            return renderer;
        }

        static Light2D PointLight(GameObject parent, string name, float px, float py, Color color, float intensity, float radius)
        {
            var light = NewLight(parent, name, Light2D.LightType.Point, color, intensity);
            light.transform.position = ToWorld(px, py);
            light.pointLightInnerRadius = 0.15f;
            light.pointLightOuterRadius = radius;
            light.falloffIntensity = 0.5f;
            return light;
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

        static TileBase TileFor(Sprite sprite)
        {
            var tile = LoadOrCreate<Tile>($"{TileArt}/Tiles/{sprite.name}.asset");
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

        static void SetArray(SerializedProperty array, params UnityEngine.Object[] values)
        {
            array.arraySize = values.Length;
            for (int i = 0; i < values.Length; i++) array.GetArrayElementAtIndex(i).objectReferenceValue = values[i];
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
