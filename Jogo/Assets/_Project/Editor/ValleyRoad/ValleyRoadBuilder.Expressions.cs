using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Characters;
using EnchantedVale.Items;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.Relations;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>Personalidade de cada um: como cumprimenta, no que pensa e como reage a um empurrão.</summary>
    public static partial class ValleyRoadBuilder
    {
        // ao ver você como desconhecido, conhecido, amigo e próximo; à noite; ao ser empurrado; e no que pensa enquanto trabalha
        static readonly Dictionary<string, (string[] greet, string late, string bump, string[] thoughts)> Moods = new()
        {
            ["Hazel"] = (new[] { "pergunta", "nota", "nota", "coracao" }, "exclama", "gota", new[] { "nota", "reticencias" }),
            ["Rosa"] = (new[] { "nota", "nota", "brilho", "coracao" }, "exclama", "gota", new[] { "nota", "gota" }),
            ["Otavio"] = (new[] { "reticencias", "nota", "nota", "brilho" }, "gota", "raiva", new[] { "reticencias", "sono", "pergunta" }),
            ["Teresa"] = (new[] { "pergunta", "nota", "brilho", "coracao" }, "exclama", "gota", new[] { "nota", "pergunta" }),
            ["Ysla"] = (new[] { "nota", "nota", "brilho", "coracao" }, "gota", "gota", new[] { "gota", "nota" }),
            ["Naevra"] = (new[] { "pergunta", "reticencias", "nota", "coracao" }, "reticencias", "reticencias", new[] { "reticencias", "folha" }),
            ["Clara"] = (new[] { "exclama", "nota", "brilho", "coracao" }, "gota", "exclama", new[] { "folha", "brilho" }),
            ["Miguel"] = (new[] { "exclama", "nota", "brilho", "coracao" }, "gota", "raiva", new[] { "nota", "brilho" }),
            ["Wren"] = (new[] { "reticencias", "nota", "nota", "coracao" }, "gota", "reticencias", new[] { "pergunta", "brilho" }),
            ["Tomas"] = (new[] { "gota", "reticencias", "nota", "coracao" }, "exclama", "gota", new[] { "nota", "reticencias" }),
            ["Jonas"] = (new[] { "nota", "nota", "brilho", "coracao" }, "sono", "gota", new[] { "nota", "brilho" }),
            ["Garrick"] = (new[] { "pergunta", "exclama", "nota", "brilho" }, "sono", "raiva", new[] { "martelo", "gota" }),
            ["Cecilia"] = (new[] { "nota", "nota", "brilho", "coracao" }, "gota", "gota", new[] { "nota", "brilho" }),
            ["Dalva"] = (new[] { "exclama", "nota", "coracao", "coracao" }, "exclama", "gota", new[] { "nota", "reticencias" }),
            ["Thorne"] = (new[] { "reticencias", "martelo", "nota", "brilho" }, "sono", "raiva", new[] { "martelo", "gota", "nota" }),
            ["Bento"] = (new[] { "exclama", "folha", "nota", "coracao" }, "gota", "exclama", new[] { "folha", "nota" }),
            ["Eleanor"] = (new[] { "exclama", "gota", "nota", "brilho" }, "sono", "exclama", new[] { "pergunta", "reticencias" }),
            ["Ambrose"] = (new[] { "raiva", "reticencias", "reticencias", "nota" }, "reticencias", "raiva", new[] { "reticencias", "raiva" }),
            ["Marina"] = (new[] { "pergunta", "nota", "nota", "coracao" }, "sono", "pergunta", new[] { "coracao", "pergunta" }),
            ["Orvell"] = (new[] { "reticencias", "folha", "folha", "coracao" }, "gota", "gota", new[] { "folha" }),
            ["Davi"] = (new[] { "exclama", "nota", "brilho", "brilho" }, "gota", "gota", new[] { "pergunta", "brilho" }),
            ["Vessa"] = (new[] { "brilho", "nota", "nota", "coracao" }, "pergunta", "pergunta", new[] { "coracao", "nota" }),
            ["Maelis"] = (new[] { "nota", "coracao", "coracao", "coracao" }, "exclama", "coracao", new[] { "coracao", "nota" }),
            ["Edith"] = (new[] { "exclama", "pergunta", "nota", "coracao" }, "exclama", "exclama", new[] { "pergunta", "reticencias" }),
            ["Sebastiao"] = (new[] { "pergunta", "nota", "nota", "coracao" }, "sono", "gota", new[] { "sono" }),
            ["Rowan"] = (new[] { "raiva", "reticencias", "nota", "brilho" }, "gota", "raiva", new[] { "reticencias", "raiva" }),
            ["Livia"] = (new[] { "nota", "nota", "brilho", "coracao" }, "gota", "gota", new[] { "nota" }),
            ["Nyra"] = (new[] { "exclama", "pergunta", "brilho", "coracao" }, "gota", "exclama", new[] { "brilho", "pergunta" }),
            ["Caio"] = (new[] { "nota", "nota", "brilho", "brilho" }, "exclama", "nota", new[] { "nota", "brilho" }),
            ["Lina"] = (new[] { "coracao", "coracao", "coracao", "coracao" }, "sono", "raiva", new string[0]),
            ["Morgana"] = (new[] { "raiva", "reticencias", "nota", "coracao" }, "reticencias", "raiva", new string[0]),
        };

        // o que cada um adora, o que gosta e o que não gosta de ganhar
        static readonly Dictionary<string, (string loved, string[] liked, string disliked)> Tastes = new()
        {
            ["Garrick"] = ("tomato", new[] { "carrot" }, "kale"), ["Cecilia"] = ("pumpkin", new[] { "kale" }, "tomato"), ["Dalva"] = ("kale", new[] { "carrot" }, "pumpkin"),
            ["Thorne"] = ("carrot", new[] { "tomato" }, "kale"), ["Bento"] = ("tomato", new[] { "carrot" }, "pumpkin"), ["Eleanor"] = ("tomato", new[] { "pumpkin" }, "kale"),
            ["Ambrose"] = ("pumpkin", new[] { "kale" }, "tomato"), ["Marina"] = ("carrot", new[] { "kale", "tomato" }, "pumpkin"), ["Orvell"] = ("kale", new[] { "carrot" }, "tomato"),
            ["Davi"] = ("carrot", new[] { "tomato" }, "pumpkin"), ["Vessa"] = ("pumpkin", new[] { "tomato" }, "kale"), ["Maelis"] = ("pumpkin", new[] { "carrot" }, "tomato"),
            ["Edith"] = ("carrot", new[] { "kale" }, "pumpkin"), ["Sebastiao"] = ("kale", new[] { "pumpkin" }, "carrot"), ["Rowan"] = ("tomato", new[] { "carrot" }, "kale"),
            ["Livia"] = ("pumpkin", new[] { "carrot" }, "tomato"), ["Nyra"] = ("carrot", new[] { "tomato" }, "pumpkin"), ["Caio"] = ("tomato", new[] { "pumpkin" }, "kale"),
            ["Hazel"] = ("kale", new[] { "carrot" }, "tomato"), ["Rosa"] = ("tomato", new[] { "kale" }, "pumpkin"), ["Otavio"] = ("carrot", new[] { "tomato" }, "pumpkin"),
            ["Teresa"] = ("pumpkin", new[] { "carrot" }, "tomato"), ["Ysla"] = ("carrot", new[] { "pumpkin" }, "kale"), ["Naevra"] = ("kale", new[] { "carrot" }, "pumpkin"),
            ["Clara"] = ("pumpkin", new[] { "carrot" }, "kale"), ["Miguel"] = ("carrot", new[] { "tomato" }, "kale"), ["Wren"] = ("tomato", new[] { "carrot" }, "pumpkin"),
            ["Tomas"] = ("carrot", new[] { "kale" }, "pumpkin"), ["Jonas"] = ("pumpkin", new[] { "carrot" }, "kale"), ["Lina"] = ("tomato", new[] { "carrot" }, "kale"), ["Morgana"] = ("pumpkin", new[] { "kale" }, "tomato"),
        };

        static void AddGifts(NpcController npc, string name)
        {
            var taste = Tastes[name];
            var text = texts[name.ToLowerInvariant()];
            var data = new SerializedObject(npc.gameObject.AddComponent<GiftReceiver>());
            Object ItemWith(string id) => AllItems().First(i => ((ItemData)i).Id == id);
            SetArray(data.FindProperty("loved"), ItemWith(taste.loved));
            SetArray(data.FindProperty("liked"), taste.liked.Select(ItemWith).ToArray());
            SetArray(data.FindProperty("disliked"), ItemWith(taste.disliked));
            data.FindProperty("thanks").objectReferenceValue = ItemWith(taste.liked[0] + "_seeds");
            SetLines(data.FindProperty("lovedLines"), text.Loved.ToArray());
            SetLines(data.FindProperty("likedLines"), text.Liked.ToArray());
            SetLines(data.FindProperty("dislikedLines"), text.Disliked.ToArray());
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>O que cada pessoa responde a um aceno, um elogio e um abraço. Vem de Gestos.txt.</summary>
        static void AddGestures(NpcController npc, string name)
        {
            const string file = Root + "/Editor/ValleyRoad/Gestos.txt";
            var lines = System.IO.File.ReadAllLines(file);
            int start = System.Array.FindIndex(lines, l => l.StartsWith("[" + name.ToLowerInvariant() + "]"));
            if (start < 0) throw new System.ArgumentException($"Gestos.txt: falta [{name.ToLowerInvariant()}]");
            var data = new SerializedObject(npc.gameObject.AddComponent<GestureReceiver>());
            bool highFive = data.FindProperty("highFive").boolValue = lines[start].EndsWith("toque");
            var said = new System.Collections.Generic.HashSet<char>();
            var moments = data.FindProperty("moments");
            for (int i = start + 1; i < lines.Length && !lines[i].StartsWith("["); i++)
            {
                var line = lines[i].Trim();
                if (line.Length == 0 || line[0] == '#') continue;
                said.Add(line[0]);
                if (line[0] != 'm')
                {
                    data.FindProperty(line[0] switch { 'a' => "wave", 'e' => "praise", 'b' => "hug", 'r' => "shy", _ => throw new System.ArgumentException($"Gestos.txt, linha {i + 1}: use a, e, b, r ou m") }).stringValue = line[2..];
                    continue;
                }
                var parts = line[2..].Split('|', 3);
                if (parts.Length != 3) throw new System.ArgumentException($"Gestos.txt, linha {i + 1}: um momento é m marcas | gesto | fala");
                var moment = moments.GetArrayElementAtIndex(moments.arraySize++);
                SetLines(moment.FindPropertyRelative("needs"), parts[0].Split(',').Select(p => p.Trim()).ToArray());
                moment.FindPropertyRelative("gesture").enumValueIndex = "aeb".IndexOf(parts[1].Trim()[0]);
                moment.FindPropertyRelative("line").stringValue = parts[2].Trim();
            }
            foreach (char need in highFive ? "aeb" : "aebr") if (!said.Contains(need)) throw new System.ArgumentException($"Gestos.txt: {name} não tem a resposta {need}");
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Todas as pessoas da cena, para a página de relações.</summary>
        /// <summary>A colcha, conferida na montagem: toda pessoa tem retalho, e todo bordado tem desenho.</summary>
        static EnchantedVale.UI.QuiltArt BuildQuilt(System.Collections.Generic.HashSet<string> people)
        {
            const string folder = Root + "/Art/UI/Quilt";
            var script = AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "/UI/Hud/Colcha.txt");
            var book = EnchantedVale.Relations.QuiltBook.Parse(script.text);
            var missing = people.Except(book.Patches.Select(p => p.Person)).Concat(book.Patches.Select(p => p.Person).Except(people)).ToArray();
            if (missing.Length > 0) throw new System.ArgumentException("Colcha.txt não bate com as pessoas do jogo: " + string.Join(", ", missing));
            foreach (var name in book.Patches.Select(p => "retalho_" + p.Cloth).Concat(book.Patches.SelectMany(p => p.Memories).Select(m => "bordado_" + m.Icon)))
                if (!System.IO.File.Exists($"{folder}/{name}.png")) throw new System.ArgumentException($"Colcha.txt: falta o desenho {name}");
            var art = LoadOrCreate<EnchantedVale.UI.QuiltArt>(Root + "/ScriptableObjects/Quilt.asset");
            var data = new SerializedObject(art);
            data.FindProperty("script").objectReferenceValue = script;
            var files = System.IO.Directory.GetFiles(folder, "*.png").OrderBy(f => f, System.StringComparer.Ordinal).ToArray();
            var pieces = data.FindProperty("pieces");
            pieces.arraySize = files.Length;
            for (int i = 0; i < files.Length; i++)
            {
                pieces.GetArrayElementAtIndex(i).FindPropertyRelative("name").stringValue = System.IO.Path.GetFileNameWithoutExtension(files[i]);
                pieces.GetArrayElementAtIndex(i).FindPropertyRelative("sprite").objectReferenceValue = ArtImporter.ImportSingle(files[i].Replace('\\', '/'));
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            return art;
        }

        static void ListPeople()
        {
            var people = Object.FindObjectsByType<NpcController>(FindObjectsSortMode.None).Where(n => n.name != "Viajante").Select(n => n.Talker.Dialogue).OrderBy(d => d.SpeakerName).ToArray<Object>();
            var data = new SerializedObject(Object.FindFirstObjectByType<EnchantedVale.UI.Hud>());
            SetArray(data.FindProperty("people"), people);
            data.FindProperty("quiltArt").objectReferenceValue = BuildQuilt(people.Cast<EnchantedVale.Dialogue.DialogueData>().Select(p => p.Id).ToHashSet());
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static Sprite Emote(string name) => ArtImporter.ImportSingle($"{Root}/Art/UI/Emotes/{name}.png", 0.25f, 0f);

        static void AddExpression(NpcController npc, string name, PlayerController hero, GameTime time)
        {
            AddGifts(npc, name);
            AddGestures(npc, name);
            SetReferences(npc.gameObject.AddComponent<Companionship>(), ("player", hero), ("time", time));
            var mood = Moods[name];
            var bubble = NewSprite("Emotion", Emote(mood.greet[0]), 12);
            bubble.sharedMaterial = unlit;
            bubble.transform.SetParent(npc.transform, false);
            bubble.transform.localPosition = new Vector3(15f, name is "Lina" or "Clara" or "Miguel" or "Wren" or "Tomas" ? 42f : name is "Rowan" or "Livia" or "Nyra" or "Caio" ? 45f : 52f) / Ppu;

            var expression = npc.gameObject.AddComponent<NpcExpression>();
            SetReferences(expression, ("view", npc.GetComponent<CharacterView>()), ("player", hero), ("time", time), ("bubble", bubble),
                ("lateGreeting", Emote(mood.late)), ("bumped", Emote(mood.bump)), ("gotCloser", Emote("coracao")));
            var data = new SerializedObject(expression);
            SetArray(data.FindProperty("greetings"), mood.greet.Select(Emote).ToArray<Object>());
            SetArray(data.FindProperty("thoughts"), mood.thoughts.Select(Emote).ToArray<Object>());
            string sheet = $"{Root}/Art/Characters/{name}/{name.ToLowerInvariant()}_gestos.png";
            if (System.IO.File.Exists(sheet))
            {
                var frames = CharacterSheet(sheet);
                SetArray(data.FindProperty("work"), frames.Take(16).ToArray<Object>());
                SetArray(data.FindProperty("reactions"), frames.Skip(16).ToArray<Object>());
            }
            data.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
