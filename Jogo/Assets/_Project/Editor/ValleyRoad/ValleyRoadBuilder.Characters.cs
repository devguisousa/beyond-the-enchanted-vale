using System;
using System.IO;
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

        static void BuildMorgana(PlayerController player) =>
            BuildNpc("Morgana", MorganaArt, "morgana", 1.06f, 1.06f, 60f, MorganaDialogue(), player,
                ToWorld(700, 706), ToWorld(860, 684), ToWorld(1010, 690, 1.8f), ToWorld(860, 684), ToWorld(700, 706, 1.8f));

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

        static DialogueData MorganaDialogue() => Text("MorganaFirstMeeting", "Morgana", ArtImporter.ImportSingle(MorganaArt + "/morgana_rosto.png"),
            new[]
            {
                "...Você está parad{o|a} no meio do meu caminho.",
                "Então foi você quem ficou com a casa velha. Achei que ela fosse cair antes de alguém aparecer.",
                "Morgana. Não precisa decorar. Por aqui, a maioria prefere esquecer.",
                "Um conselho, de graça: conserte o telhado antes da próxima chuva.",
                "E as pessoas daqui sorriem bastante. Repare em quando elas param."
            },
            new[] { "De novo? Eu disse o telhado. É aquela coisa em cima da casa, com os buracos." });

        static DialogueData TextFor(string objectName) => objectName switch
        {
            "placa" => Text("SignCrossroads", "Placa", null,
                new[] { "À esquerda, casa velha. À direita, vilarejo.", "Havia uma terceira tábua no alto. Alguém a arrancou." },
                new[] { "À esquerda, casa velha. À direita, vilarejo." }),
            "placa_fechado" => Text("SignClosedRoad", "Placa", null,
                new[] { "Caminho do lago. Fechado até segunda ordem.", "A tinta é recente. A cerca, nem tanto." },
                new[] { "Caminho do lago. Fechado até segunda ordem." }),
            "marco1" => Text("StandingStone", "Pedra antiga", null,
                new[] { "Há sinais gravados, quase apagados pelo musgo. Você não sabe ler isto." },
                new[] { "Os sinais continuam sem sentido para você. A pedra está morna, mesmo na sombra." }),
            "foto" => Text("FatherPhoto", "Foto", null,
                new[] { "Seu pai, ainda jovem, na frente desta mesma casa.", "Ele quase nunca falava deste lugar. Quando falava, logo mudava de assunto." },
                new[] { "Seu pai, ainda jovem, na frente desta mesma casa." }),
            "desenhos" => Text("LinaDrawings", "Desenhos da Lina", null,
                new[] { "Uma árvore, a casa e vocês {dois|duas} de mãos dadas." },
                new[] { "Ela deixou espaço na parede para mais desenhos." }),
            "lina" => Text("LinaFirstMeeting", "Lina", ArtImporter.ImportSingle(Root + "/Art/Characters/Lina/lina_rosto.png"),
                new[]
                {
                    "{nome}! Você demorou. Eu já contei os buracos do telhado. São quatro.",
                    "Escolhi a cama amarela. Quem chega primeiro escolhe. É a regra.",
                    "E tem umas pedras com desenhos perto da estrada! Você me leva lá? Se não levar, eu vou sozinha.",
                    "É brincadeira. Mais ou menos."
                },
                new[] { "Fiquei olhando a estrada pela janela. Passa gente grande, mas criança nenhuma. Estranho, né?" },
                "Já fechei a janela. Você também achou que a rua fica quieta demais quando escurece?"),
            _ => VillageText(objectName) ?? throw new ArgumentException("Sem texto para " + objectName)
        };

        /// <summary>Cria o arquivo de texto uma única vez; depois, ele é editado no próprio arquivo.</summary>
        /// <param name="late">Fala de quando escurece, das 17h às 6h. Em portas e objetos, das 20h às 6h, mesmo na primeira vez.</param>
        static DialogueData Text(string file, string speaker, Sprite portrait, string[] first, string[] next, params string[] late)
        {
            var path = $"{Root}/ScriptableObjects/Dialogue/{file}.asset";
            bool isNew = AssetDatabase.LoadAssetAtPath<DialogueData>(path) == null;
            var asset = LoadOrCreate<DialogueData>(path);
            var data = new SerializedObject(asset);
            data.FindProperty("id").stringValue = file;
            data.FindProperty("portrait").objectReferenceValue = portrait;
            if (isNew)
            {
                data.FindProperty("speakerName").stringValue = speaker;
                SetLines(data.FindProperty("firstMeeting"), first);
                SetLines(data.FindProperty("nextMeetings"), next);
            }
            var timed = data.FindProperty("timed");
            if (late.Length > 0 && timed.arraySize == 0)
            {
                timed.arraySize = 1;
                var option = timed.GetArrayElementAtIndex(0);
                option.FindPropertyRelative("fromHour").floatValue = portrait != null ? 17f : 20f;
                option.FindPropertyRelative("toHour").floatValue = 6f;
                option.FindPropertyRelative("beforeMeeting").boolValue = portrait == null;
                SetLines(option.FindPropertyRelative("lines"), late);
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
            EditorUtility.SetDirty(panel);
            return panel;
        }
    }
}
