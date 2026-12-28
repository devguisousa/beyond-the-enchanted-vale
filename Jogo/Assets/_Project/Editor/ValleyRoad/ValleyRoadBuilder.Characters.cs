using System;
using System.IO;
using System.Linq;
using EnchantedVale.Characters;
using EnchantedVale.Dialogue;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.EditorTools
{
    /// <summary>Parte do construtor que cuida de personagens e textos.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string MorganaArt = Root + "/Art/Characters/Morgana";
        const string DialogueUi = Root + "/UI/Dialogue";

        /// <summary>Todas as folhas de personagem usam quadros de 80 px, com os pés na linha 65.</summary>
        static Sprite[] CharacterSheet(string path)
        {
            const int cell = 80, feetFromTop = 65;
            return ArtImporter.ImportSheet(path, cell, new Vector2(0.5f, (cell - feetFromTop) / (float)cell));
        }

        static CharacterSpriteSet SpriteSet(string art, string sheet, string setName, float walkCycle, float runCycle, out Sprite[] frames)
        {
            frames = CharacterSheet($"{art}/{sheet}.png");
            var set = LoadOrCreate<CharacterSpriteSet>($"{Root}/ScriptableObjects/Characters/{setName}.asset");
            set.SetFrames(frames);
            string blink = $"{art}/{sheet}_piscar.png";
            if (File.Exists(blink)) set.SetBlink(CharacterSheet(blink));
            var data = new SerializedObject(set);
            data.FindProperty("walkCycleDistance").floatValue = walkCycle;
            data.FindProperty("runCycleDistance").floatValue = runCycle;
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(set);
            return set;
        }

        /// <summary>Base comum: imagem, sombra, corpo sem gravidade e colisão só nos pés.</summary>
        static GameObject NewCharacter(string name, string art, string sheet, string setName, float walkCycle, float runCycle, out CharacterView view)
        {
            var set = SpriteSet(art, sheet, setName, walkCycle, runCycle, out var frames);
            var root = NewSprite(name, frames[0], 0).gameObject;
            var body = root.AddComponent<Rigidbody2D>();
            body.gravityScale = 0f;
            body.freezeRotation = true;
            var feet = root.AddComponent<CapsuleCollider2D>();
            feet.direction = CapsuleDirection2D.Horizontal;
            feet.size = new Vector2(16f, 8f) / Ppu;
            feet.offset = new Vector2(0f, 2f) / Ppu;
            feet.sharedMaterial = SlipperyMaterial();

            var shadow = NewSprite("Shadow", ArtImporter.ImportSingle($"{art}/{sheet}_sombra.png"), -40);
            shadow.transform.SetParent(root.transform, false);
            shadow.transform.localPosition = new Vector3(3f, 1f) / Ppu;

            view = root.AddComponent<CharacterView>();
            SetReferences(view, ("spriteSet", set));
            return root;
        }

        /// <summary>
        /// Mora na cabana da Mata Calada, e cuida das ervas em volta. A mata é outra cena, mas o lugar dela no mundo é fixo:
        /// ela fica aqui, na principal, e só é vista quando a região está aberta.
        /// </summary>
        static NpcController BuildMorgana(PlayerController player)
        {
            int index = System.Array.FindIndex(Regions, r => r.id == "mata");
            var forest = Regions[index];
            var cabin = forest.objects.First(o => o.name == "cabana");
            Vector3 Near(float x, float y, float wait)
            {
                var place = CornerOf(index) + new Vector2(cabin.x, forest.height - cabin.baseY) / Ppu + new Vector2(x, -y);
                return new Vector3(place.x, place.y, wait);
            }
            // horta, banco e porta: cada parada tem o seu tempo
            return BuildNpc("Morgana", MorganaArt, "morgana", 0.9f, 1.06f, 60f, TextFor("morgana"), player, Near(-3.4f, 1.3f, 9f), Near(-1.2f, 1.5f, 3f), Near(3.4f, 1.4f, 7f), Near(0.6f, 1.2f, 4f));
        }

        /// <summary>A rota começa no primeiro ponto. O z de cada ponto é a pausa, em segundos.</summary>
        static NpcController BuildNpc(string name, string art, string sheet, float speed, float walkCycle, float promptHeight, DialogueData dialogue, PlayerController player, params Vector3[] route)
        {
            var root = NewCharacter(name, art, sheet, name + "Sprites", walkCycle, walkCycle, out var view);
            var body = root.GetComponent<Rigidbody2D>();
            body.bodyType = RigidbodyType2D.Kinematic;
            body.interpolation = RigidbodyInterpolation2D.Interpolate;

            var talker = AddDialogue(root, promptHeight, "Conversar");
            SetReferences(talker, ("dialogue", dialogue));
            var npc = root.AddComponent<NpcController>();
            SetReferences(npc, ("view", view), ("talker", talker));
            var settings = new SerializedObject(npc);
            settings.FindProperty("speed").floatValue = speed;
            settings.ApplyModifiedPropertiesWithoutUndo();

            var instance = (GameObject)PrefabUtility.InstantiatePrefab(SavePrefab(root, $"{Root}/Prefabs/Characters/{name}.prefab"));
            instance.transform.position = (Vector2)route[0];
            var controller = instance.GetComponent<NpcController>();
            SetReferences(controller, ("player", player));
            var data = new SerializedObject(controller);
            var stops = data.FindProperty("stops");
            stops.arraySize = route.Length;
            for (int i = 0; i < route.Length; i++)
            {
                var stop = stops.GetArrayElementAtIndex(i);
                stop.FindPropertyRelative("position").vector2Value = route[i];
                stop.FindPropertyRelative("wait").floatValue = route[i].z;
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            return controller;
        }

        /// <summary>Permite ler ou conversar; a tecla aparece à altura dada, em pixels acima do pivô.</summary>
        static DialogueTrigger AddDialogue(GameObject root, float promptHeight, string hint)
        {
            var prompt = AddPrompt(root, promptHeight);
            var trigger = root.AddComponent<DialogueTrigger>();
            SetReferences(trigger, ("prompt", prompt));
            var data = new SerializedObject(trigger);
            data.FindProperty("hint").stringValue = hint;
            data.ApplyModifiedPropertiesWithoutUndo();
            return trigger;
        }

        static SpriteRenderer AddPrompt(GameObject root, float height)
        {
            var prompt = NewSprite("Prompt", ArtImporter.ImportSingle(Root + "/Art/UI/tecla_e.png"), 10);
            prompt.sharedMaterial = unlit;
            prompt.transform.SetParent(root.transform, false);
            prompt.transform.localPosition = new Vector3(0f, height) / Ppu;
            return prompt;
        }

        static void ConnectDialogues(DialogueBox box)
        {
            foreach (var trigger in UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None))
                SetReferences(trigger, ("box", box));
        }

        static void SetLines(SerializedProperty array, params string[] lines)
        {
            array.arraySize = lines.Length;
            for (int i = 0; i < lines.Length; i++) array.GetArrayElementAtIndex(i).stringValue = lines[i];
        }

        static DialogueBox BuildDialogueBox(GameTime time)
        {
            var go = new GameObject("Dialogue Box");
            var document = go.AddComponent<UIDocument>();
            document.panelSettings = GamePanel();
            document.sortingOrder = 10;
            document.visualTreeAsset = AssetDatabase.LoadAssetAtPath<VisualTreeAsset>(DialogueUi + "/DialogueBox.uxml");
            var box = go.AddComponent<DialogueBox>();
            SetReferences(box, ("advanceAction", ActionReference("Player/Interact")), ("time", time));
            return box;
        }

        static PanelSettings GamePanel()
        {
            var panel = LoadOrCreate<PanelSettings>(Root + "/UI/GamePanel.asset");
            panel.themeStyleSheet = AssetDatabase.LoadAssetAtPath<ThemeStyleSheet>(Root + "/UI/VisualTheme.tss");
            panel.scaleMode = PanelScaleMode.ScaleWithScreenSize;
            panel.referenceResolution = new Vector2Int(ViewWidth, ViewHeight);
            panel.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight;
            panel.match = 1f;
            panel.referenceSpritePixelsPerUnit = Ppu; // molduras no mesmo tamanho de pixel do mundo
            EditorUtility.SetDirty(panel);
            return panel;
        }
    }
}
