using System.IO;
using System.Linq;
using EnchantedVale.Characters;
using EnchantedVale.Farming;
using EnchantedVale.Items;
using EnchantedVale.Menu;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.World;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.EditorTools
{
    /// <summary>Parte do construtor que cuida de menus, salvamento e ações do herói.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string MenuUi = Root + "/UI/Menu", TitleArt = Root + "/Art/UI/Title";
        const string MenuScenePath = Root + "/Scenes/MainMenu.unity";

        static readonly (WeaponStyle style, string art)[] WeaponSheets =
        {
            (WeaponStyle.Sword, "espada"), (WeaponStyle.Daggers, "adagas"), (WeaponStyle.Spear, "lanca"), (WeaponStyle.Hammer, "martelo"), (WeaponStyle.Bow, "arco"),
            (WeaponStyle.Crossbow, "besta"), (WeaponStyle.Knives, "facas"), (WeaponStyle.Staff, "cajado"), (WeaponStyle.EmberGrimoire, "grimorio"), (WeaponStyle.TideGrimoire, "grimorio_agua"),
        };

        /// <summary>As folhas de luta usam quadros de 128 px, com espaço para a arma, e os pés na linha 99.</summary>
        static Object[] FightSheet(string path)
        {
            const int cell = 128, feetFromTop = 99;
            return ArtImporter.ImportSheet(path, cell, new Vector2(0.5f, (cell - feetFromTop) / (float)cell)).ToArray<Object>();
        }

        static HeroAppearance Appearance(string id, string displayName, bool feminine, string picture, string sheet, string setName)
        {
            var asset = LoadOrCreate<HeroAppearance>($"{Root}/ScriptableObjects/Characters/Appearances/{id}.asset");
            var data = new SerializedObject(asset);
            data.FindProperty("id").stringValue = id;
            data.FindProperty("displayName").stringValue = displayName;
            data.FindProperty("feminine").boolValue = feminine;
            data.FindProperty("picture").objectReferenceValue = ArtImporter.ImportSingle($"{Root}/Art/UI/escolha_{picture}.png");
            data.FindProperty("spriteSet").objectReferenceValue = SpriteSet(HeroArt, sheet, setName, HeroWalkCycle, HeroRunCycle, out _);
            SetArray(data.FindProperty("actionFrames"), CharacterSheet($"{HeroArt}/{sheet}_acoes.png").ToArray<Object>());
            SetArray(data.FindProperty("specialFrames"), FightSheet($"{HeroArt}/{sheet}_especial.png"));
            SetArray(data.FindProperty("lifeFrames"), FightSheet($"{HeroArt}/{sheet}_vida.png"));
            var weapons = data.FindProperty("weapons");
            weapons.arraySize = WeaponSheets.Length;
            for (int i = 0; i < WeaponSheets.Length; i++)
            {
                var (style, art) = WeaponSheets[i];
                weapons.GetArrayElementAtIndex(i).FindPropertyRelative("style").enumValueIndex = (int)style;
                SetArray(weapons.GetArrayElementAtIndex(i).FindPropertyRelative("frames"), FightSheet($"{HeroArt}/{sheet}_{art}.png"));
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(asset);
            return asset;
        }

        static void SetHeroActions(HeroActions actions, CharacterView view)
        {
            var frames = CharacterSheet(HeroArt + "/heroi_acoes.png");
            var data = new SerializedObject(actions);
            data.FindProperty("view").objectReferenceValue = view;
            SetArray(data.FindProperty("frames"), frames.ToArray<Object>());
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static Wardrobe BuildWardrobe()
        {
            var asset = LoadOrCreate<Wardrobe>(Root + "/ScriptableObjects/Characters/Wardrobe.asset");
            var data = new SerializedObject(asset);
            data.FindProperty("file").objectReferenceValue = AssetDatabase.LoadAssetAtPath<TextAsset>(HeroArt + "/wardrobe.json");
            data.ApplyModifiedPropertiesWithoutUndo(); // as listas de penteados e acessórios vêm do arquivo
            var stamps = data.FindProperty("stamps");
            var bodies = new[] { "heroi", "heroina" };
            stamps.arraySize = bodies.Length;
            for (int i = 0; i < bodies.Length; i++)
            {
                var item = stamps.GetArrayElementAtIndex(i);
                item.FindPropertyRelative("body").stringValue = bodies[i];
                Object[] Stamp(string kind, int count) => Enumerable.Range(0, count).Select(k => k == 0 ? null : (Object)ArtImporter.ImportReadable($"{HeroArt}/{bodies[i]}_{kind}_{k}.png")).ToArray();
                SetArray(item.FindPropertyRelative("hairs"), Stamp("cabelo", asset.Hairs.Count));
                SetArray(item.FindPropertyRelative("accessories"), Stamp("acessorio", asset.Accessories.Count));
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(asset);
            return asset;
        }

        static SaveManager BuildSaves(PlayerController hero, GameTime time, Garden garden)
        {
            var catalog = LoadOrCreate<GameCatalog>(Root + "/ScriptableObjects/GameCatalog.asset");
            var data = new SerializedObject(catalog);
            SetArray(data.FindProperty("items"), AllItems());
            SetArray(data.FindProperty("crops"), AllCrops());
            SetArray(data.FindProperty("appearances"), Appearance("man", "Homem", false, "homem", "heroi", "HeroSprites"), Appearance("woman", "Mulher", true, "mulher", "heroina", "HeroineSprites"));
            data.FindProperty("wardrobe").objectReferenceValue = BuildWardrobe();
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(catalog);

            var saves = new GameObject("Save Manager").AddComponent<SaveManager>();
            SetReferences(saves, ("catalog", catalog), ("player", hero), ("time", time), ("garden", garden));
            return saves;
        }

        static void BuildPauseMenu(PlayerController hero, SaveManager saves)
        {
            var document = NewDocument("Pause Menu", MenuUi + "/PauseMenu.uxml", 20);
            SetReferences(document.gameObject.AddComponent<PauseMenu>(), ("player", hero), ("saves", saves), ("catalog", AssetDatabase.LoadAssetAtPath<GameCatalog>(Root + "/ScriptableObjects/GameCatalog.asset")));
        }

        static void BuildMainMenu()
        {
            ArtImporter.ImportSingle(TitleArt + "/titulo.png");
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var go = new GameObject("Main Camera") { tag = "MainCamera" };
            SetView(go);
            BuildTitleScene();
            SetReferences(NewDocument("Main Menu", MenuUi + "/MainMenu.uxml", 0).gameObject.AddComponent<MainMenu>(),
                ("catalog", AssetDatabase.LoadAssetAtPath<GameCatalog>(Root + "/ScriptableObjects/GameCatalog.asset")), ("creditsText", AssetDatabase.LoadAssetAtPath<TextAsset>(MenuUi + "/Creditos.txt")));
            BuildSound(null, null);
            EditorSceneManager.SaveScene(scene, MenuScenePath);
        }

        /// <summary>A casa à noite, em camadas desenhadas por Arte/pixellab/tela_inicial.py.</summary>
        static void BuildTitleScene()
        {
            var scene = new GameObject("Title Scene").AddComponent<TitleScene>();
            SetReferences(scene, ("material", unlit), ("night", ArtImporter.ImportSingle(TitleArt + "/noite.png")));
            var data = new SerializedObject(scene);
            foreach (var (field, art) in new[] { ("lights", "luz"), ("smoke", "fumaca"), ("eyes", "olhos"), ("firefly", "vagalume"), ("moth", "mariposa"), ("mist", "neblina") })
                SetArray(data.FindProperty(field), Directory.GetFiles(TitleArt, art + "_??.png").Select(f => f.Replace('\\', '/')).OrderBy(f => f, System.StringComparer.Ordinal).Select(f => ArtImporter.ImportSingle(f)).ToArray<Object>());
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static UIDocument NewDocument(string name, string uxml, int order)
        {
            var document = new GameObject(name).AddComponent<UIDocument>();
            document.panelSettings = GamePanel();
            document.sortingOrder = order;
            document.visualTreeAsset = AssetDatabase.LoadAssetAtPath<VisualTreeAsset>(uxml);
            return document;
        }
    }
}
