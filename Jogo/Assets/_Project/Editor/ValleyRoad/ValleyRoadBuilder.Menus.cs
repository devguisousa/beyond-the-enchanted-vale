using System.Linq;
using EnchantedVale.Characters;
using EnchantedVale.Farming;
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
        const string MenuUi = Root + "/UI/Menu";
        const string MenuScenePath = Root + "/Scenes/MainMenu.unity";

        static void SetHeroActions(HeroActions actions, CharacterView view)
        {
            const int cell = 80, feetFromTop = 65;
            var frames = ArtImporter.ImportSheet(HeroArt + "/heroi_acoes.png", cell, new Vector2(0.5f, (cell - feetFromTop) / (float)cell));
            var data = new SerializedObject(actions);
            data.FindProperty("view").objectReferenceValue = view;
            SetArray(data.FindProperty("frames"), frames.ToArray<Object>());
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static SaveManager BuildSaves(PlayerController hero, GameTime time, Garden garden)
        {
            var catalog = LoadOrCreate<GameCatalog>(Root + "/ScriptableObjects/GameCatalog.asset");
            var data = new SerializedObject(catalog);
            SetArray(data.FindProperty("items"), WateringCan(), CarrotSeeds(), KaleSeeds(), CarrotItem(), KaleItem());
            SetArray(data.FindProperty("crops"), Carrots(), Kales());
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(catalog);

            var saves = new GameObject("Save Manager").AddComponent<SaveManager>();
            SetReferences(saves, ("catalog", catalog), ("player", hero), ("time", time), ("garden", garden));
            return saves;
        }

        static void BuildPauseMenu(PlayerController hero)
        {
            var document = NewDocument("Pause Menu", MenuUi + "/PauseMenu.uxml", 20);
            SetReferences(document.gameObject.AddComponent<PauseMenu>(), ("player", hero));
        }

        static void BuildMainMenu()
        {
            ArtImporter.ImportSingle(Root + "/Art/UI/fundo_menu.png");
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var go = new GameObject("Main Camera") { tag = "MainCamera" };
            var camera = go.AddComponent<Camera>();
            camera.orthographic = true;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = Color.black;
            go.AddComponent<AudioListener>();
            NewDocument("Main Menu", MenuUi + "/MainMenu.uxml", 0).gameObject.AddComponent<MainMenu>();
            EditorSceneManager.SaveScene(scene, MenuScenePath);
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
