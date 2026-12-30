using System;
using System.Collections.Generic;
using System.IO;
using EnchantedVale.Dialogue;
using EnchantedVale.Relations;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>Lê Falas.txt, o único lugar em que os textos são escritos, e gera os arquivos usados no jogo.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string TextsPath = Root + "/Editor/ValleyRoad/Falas.txt";

        sealed class Entry
        {
            public string File, Speaker;
            public readonly List<string> First = new(), Next = new(), Friend = new(), Close = new(), Late = new(), Loved = new(), Liked = new(), Disliked = new();
        }

        static Dictionary<string, Entry> texts;

        /// <summary>A altura da voz de cada pessoa, pela idade e pelo jeito dela.</summary>
        static readonly Dictionary<string, float> Voices = new()
        {
            ["lina"] = 1.62f, ["clara"] = 1.56f, ["miguel"] = 1.5f, ["wren"] = 1.46f, ["tomas"] = 1.54f,
            ["rowan"] = 0.98f, ["caio"] = 1.04f, ["livia"] = 1.28f, ["nyra"] = 1.34f,
            ["morgana"] = 1.12f, ["viajante"] = 0.93f, ["marina"] = 1.18f, ["eleanor"] = 1.14f, ["cecilia"] = 1.26f, ["vessa"] = 1.1f, ["hazel"] = 1.16f, ["rosa"] = 1.24f, ["teresa"] = 1.2f, ["ysla"] = 1.13f,
            ["garrick"] = 0.74f, ["bento"] = 0.82f, ["orvell"] = 0.88f, ["davi"] = 0.9f, ["thorne"] = 0.76f, ["otavio"] = 0.8f, ["jonas"] = 0.85f,
            ["ambrose"] = 0.78f, ["sebastiao"] = 0.72f, ["maelis"] = 1.04f, ["edith"] = 1.02f, ["dalva"] = 0.98f, ["naevra"] = 0.95f,
            ["estranha"] = 1.02f, // a mesma da Fellen: é ela, disfarçada
        };

        static DialogueData TextFor(string key)
        {
            texts ??= ReadTexts();
            if (!texts.TryGetValue(key, out var entry)) throw new ArgumentException($"Falta o texto [{key}] em Falas.txt");

            string folder = char.ToUpperInvariant(key[0]) + key[1..];
            string face = $"{Root}/Art/Characters/{folder}/{key}_rosto.png";
            bool isPerson = File.Exists(face);
            var asset = LoadOrCreate<DialogueData>($"{Root}/ScriptableObjects/Dialogue/{entry.File}.asset");
            var data = new SerializedObject(asset);
            data.FindProperty("id").stringValue = entry.File;
            data.FindProperty("speakerName").stringValue = entry.Speaker;
            data.FindProperty("portrait").objectReferenceValue = isPerson ? ArtImporter.ImportSingle(face) : null;
            string large = $"{Root}/Art/UI/Portraits/{key}.png";
            data.FindProperty("largePortrait").objectReferenceValue = isPerson && File.Exists(large) ? ArtImporter.ImportSingle(large) : null;
            var look = Array.Find(SceneFaces, f => f.key == key);
            data.FindProperty("nameColor").colorValue = look.key != null ? look.color : new Color(0.86f, 0.78f, 0.62f);
            SetLines(data.FindProperty("firstMeeting"), entry.First.ToArray());
            SetLines(data.FindProperty("nextMeetings"), entry.Next.ToArray());
            SetLines(data.FindProperty("friendLines"), entry.Friend.ToArray());
            SetLines(data.FindProperty("closeLines"), entry.Close.ToArray());
            data.FindProperty("isPerson").boolValue = isPerson;
            data.FindProperty("voice").floatValue = Voices.TryGetValue(key, out float voice) ? voice : 1f;
            data.FindProperty("startingRelation").enumValueIndex = (int)(key == "lina" ? RelationLevel.Close : RelationLevel.Stranger);
            // decisão 032: a amizade com a Morgana só se abre no capítulo 4
            data.FindProperty("relationLimit").enumValueIndex = (int)(key == "morgana" ? RelationLevel.Acquaintance : RelationLevel.Close);
            var timed = data.FindProperty("timed");
            timed.arraySize = entry.Late.Count > 0 ? 1 : 0;
            if (entry.Late.Count > 0)
            {
                var late = timed.GetArrayElementAtIndex(0);
                late.FindPropertyRelative("fromHour").floatValue = isPerson ? 17f : 20f;
                late.FindPropertyRelative("toHour").floatValue = 6f;
                late.FindPropertyRelative("beforeMeeting").boolValue = !isPerson;
                SetLines(late.FindPropertyRelative("lines"), entry.Late.ToArray());
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(asset);
            return asset;
        }

        static Dictionary<string, Entry> ReadTexts()
        {
            var all = new Dictionary<string, Entry>();
            Entry current = null;
            int number = 0;
            foreach (var raw in File.ReadAllLines(TextsPath))
            {
                number++;
                var line = raw.Trim();
                if (line.Length == 0 || line[0] == '#') continue;
                if (line[0] == '[')
                {
                    int close = line.IndexOf(']');
                    var names = line[(close + 1)..].Split('|');
                    if (names.Length != 2) throw new FormatException($"Falas.txt, linha {number}: use [chave] Arquivo | Quem fala");
                    all.Add(line[1..close], current = new Entry { File = names[0].Trim(), Speaker = names[1].Trim() });
                    continue;
                }
                var target = line[0] switch { '-' => current?.First, '~' => current?.Next, '+' => line.StartsWith("++") ? current?.Close : current?.Friend, '*' => current?.Late, '>' => line.StartsWith(">>") ? current?.Loved : current?.Liked, '<' => current?.Disliked, _ => null };
                if (target == null) throw new FormatException($"Falas.txt, linha {number}: comece com -, ~, +, ++, >>, >, < ou *");
                target.Add(line.TrimStart(line[0]).Trim());
            }
            return all;
        }
    }
}
