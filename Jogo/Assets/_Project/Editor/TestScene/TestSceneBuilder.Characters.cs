using EnchantedVale.Characters;
using EnchantedVale.Dialogue;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using UnityEditor;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.EditorTools
{
    /// <summary>Parte da cena de teste que cuida de personagens e conversa.</summary>
    public static partial class TestSceneBuilder
    {
        const string MorganaArt = Root + "/Art/Characters/Morgana";
        const string DialogueUi = Root + "/UI/Dialogue";

        /// <summary>Base comum: imagem, sombra, corpo sem gravidade e colisão só nos pés.</summary>
        static GameObject NewCharacter(string name, string art, string sheet, string setName, float walkCycle, float runCycle, out CharacterView view)
        {
            const int cell = 80, feetFromTop = 65;
            var frames = ArtImporter.ImportSheet($"{art}/{sheet}.png", cell, new Vector2(0.5f, (cell - feetFromTop) / (float)cell));
            var set = LoadOrCreate<CharacterSpriteSet>($"{Root}/ScriptableObjects/Characters/{setName}.asset");
            set.SetFrames(frames);
            var data = new SerializedObject(set);
            data.FindProperty("walkCycleDistance").floatValue = walkCycle;
            data.FindProperty("runCycleDistance").floatValue = runCycle;
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(set);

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

        static void BuildMorgana(PlayerController player, DialogueBox box)
        {
            var root = NewCharacter("Morgana", MorganaArt, "morgana", "MorganaSprites", 1.06f, 1.06f, out var view);
            var body = root.GetComponent<Rigidbody2D>();
            body.bodyType = RigidbodyType2D.Kinematic;
            body.interpolation = RigidbodyInterpolation2D.Interpolate;

            var prompt = NewSprite("Prompt", ArtImporter.ImportSingle(Root + "/Art/UI/tecla_e.png"), 10);
            prompt.sharedMaterial = unlit;
            prompt.transform.SetParent(root.transform, false);
            prompt.transform.localPosition = new Vector3(0f, 60f) / Ppu;

            var talker = root.AddComponent<NpcTalker>();
            SetReferences(talker, ("dialogue", MorganaDialogue()), ("prompt", prompt));
            SetReferences(root.AddComponent<NpcController>(), ("view", view), ("talker", talker));

            var instance = (GameObject)PrefabUtility.InstantiatePrefab(SavePrefab(root, Root + "/Prefabs/Characters/Morgana.prefab"));
            instance.transform.position = ToWorld(430, 262);
            SetReferences(instance.GetComponent<NpcTalker>(), ("box", box));
            SetReferences(instance.GetComponent<NpcController>(), ("player", player));
            SetRoute(instance.GetComponent<NpcController>(),
                (505, 262, 0f), (505, 284, 0f), (590, 284, 1.6f), (505, 284, 0f), (505, 262, 0f), (430, 262, 1.6f));
        }

        static void SetRoute(NpcController npc, params (float x, float y, float wait)[] route)
        {
            var data = new SerializedObject(npc);
            var stops = data.FindProperty("stops");
            stops.arraySize = route.Length;
            for (int i = 0; i < route.Length; i++)
            {
                var stop = stops.GetArrayElementAtIndex(i);
                stop.FindPropertyRelative("position").vector2Value = ToWorld(route[i].x, route[i].y);
                stop.FindPropertyRelative("wait").floatValue = route[i].wait;
            }
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Cria o arquivo de falas uma única vez; depois, o texto é editado no próprio arquivo.</summary>
        static DialogueData MorganaDialogue()
        {
            const string path = Root + "/ScriptableObjects/Dialogue/MorganaFirstMeeting.asset";
            bool isNew = AssetDatabase.LoadAssetAtPath<DialogueData>(path) == null;
            var asset = LoadOrCreate<DialogueData>(path);
            var data = new SerializedObject(asset);
            data.FindProperty("portrait").objectReferenceValue = ArtImporter.ImportSingle(MorganaArt + "/morgana_rosto.png");
            if (isNew)
            {
                data.FindProperty("speakerName").stringValue = "Morgana";
                SetLines(data.FindProperty("firstMeeting"),
                    "...Você está parado no meio do meu caminho.",
                    "Então foi você quem ficou com a casa velha. Achei que ela fosse cair antes de alguém aparecer.",
                    "Morgana. Não precisa decorar. Por aqui, a maioria prefere esquecer.",
                    "Um conselho, de graça: conserte o telhado antes da próxima chuva.",
                    "E as pessoas daqui sorriem bastante. Repare em quando elas param.");
                SetLines(data.FindProperty("nextMeetings"),
                    "De novo? Eu disse o telhado. É aquela coisa em cima da casa, com os buracos.");
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(asset);
            return asset;
        }

        static void SetLines(SerializedProperty array, params string[] lines)
        {
            array.arraySize = lines.Length;
            for (int i = 0; i < lines.Length; i++) array.GetArrayElementAtIndex(i).stringValue = lines[i];
        }

        static DialogueBox BuildDialogueBox()
        {
            var panel = LoadOrCreate<PanelSettings>(Root + "/UI/GamePanel.asset");
            panel.themeStyleSheet = AssetDatabase.LoadAssetAtPath<ThemeStyleSheet>(Root + "/UI/VisualTheme.tss");
            panel.scaleMode = PanelScaleMode.ScaleWithScreenSize;
            panel.referenceResolution = new Vector2Int(layout.width, layout.height);
            panel.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight;
            panel.match = 1f;
            EditorUtility.SetDirty(panel);

            var go = new GameObject("Dialogue Box");
            var document = go.AddComponent<UIDocument>();
            document.panelSettings = panel;
            document.visualTreeAsset = AssetDatabase.LoadAssetAtPath<VisualTreeAsset>(DialogueUi + "/DialogueBox.uxml");
            var box = go.AddComponent<DialogueBox>();
            SetReferences(box, ("advanceAction", ActionReference("Player/Interact")));
            return box;
        }
    }
}
