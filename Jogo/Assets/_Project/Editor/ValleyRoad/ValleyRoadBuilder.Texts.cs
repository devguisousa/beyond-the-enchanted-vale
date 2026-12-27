using System;
using System.Collections.Generic;
using System.IO;
using EnchantedVale.Dialogue;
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
            public readonly List<string> First = new(), Next = new(), Late = new();
        }

        static Dictionary<string, Entry> texts;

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
            SetLines(data.FindProperty("firstMeeting"), entry.First.ToArray());
            SetLines(data.FindProperty("nextMeetings"), entry.Next.ToArray());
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
                var target = line[0] switch { '-' => current?.First, '~' => current?.Next, '*' => current?.Late, _ => null };
                if (target == null) throw new FormatException($"Falas.txt, linha {number}: comece com -, ~ ou *");
                target.Add(line[1..].Trim());
            }
            return all;
        }
    }
}
