using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Characters;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>Personalidade de cada um: como cumprimenta, no que pensa e como reage a um empurrão.</summary>
    public static partial class ValleyRoadBuilder
    {
        // ao ver você, ao ver você à noite, ao ser empurrado, e pensamentos enquanto trabalha
        static readonly Dictionary<string, (string greet, string late, string bump, string[] thoughts)> Moods = new()
        {
            ["Garrick"] = ("exclama", "sono", "raiva", new[] { "martelo", "gota" }),
            ["Cecilia"] = ("nota", "gota", "gota", new[] { "nota", "brilho" }),
            ["Dalva"] = ("coracao", "exclama", "gota", new[] { "nota", "reticencias" }),
            ["Thorne"] = ("martelo", "sono", "raiva", new[] { "martelo", "gota", "nota" }),
            ["Bento"] = ("folha", "gota", "exclama", new[] { "folha", "nota" }),
            ["Eleanor"] = ("exclama", "sono", "exclama", new[] { "pergunta", "reticencias" }),
            ["Ambrose"] = ("reticencias", "reticencias", "raiva", new[] { "reticencias", "raiva" }),
            ["Marina"] = ("nota", "sono", "pergunta", new[] { "coracao", "pergunta" }),
            ["Orvell"] = ("folha", "gota", "gota", new[] { "folha" }),
            ["Davi"] = ("brilho", "gota", "gota", new[] { "pergunta", "brilho" }),
            ["Vessa"] = ("brilho", "pergunta", "pergunta", new[] { "coracao", "nota" }),
            ["Maelis"] = ("coracao", "exclama", "coracao", new[] { "coracao", "nota" }),
            ["Edith"] = ("exclama", "exclama", "exclama", new[] { "pergunta", "reticencias" }),
            ["Sebastiao"] = ("nota", "sono", "gota", new[] { "sono" }),
            ["Rowan"] = ("reticencias", "gota", "raiva", new[] { "reticencias", "raiva" }),
            ["Livia"] = ("nota", "gota", "gota", new[] { "nota" }),
            ["Nyra"] = ("exclama", "gota", "exclama", new[] { "brilho", "pergunta" }),
            ["Caio"] = ("nota", "exclama", "nota", new[] { "nota", "brilho" }),
            ["Lina"] = ("coracao", "sono", "raiva", new string[0]),
            ["Morgana"] = ("reticencias", "reticencias", "raiva", new string[0]),
        };

        static Sprite Emote(string name) => ArtImporter.ImportSingle($"{Root}/Art/UI/Emotes/{name}.png", 0.25f, 0f);

        static void AddExpression(NpcController npc, string name, PlayerController hero, GameTime time)
        {
            var mood = Moods[name];
            var bubble = NewSprite("Emotion", Emote(mood.greet), 12);
            bubble.sharedMaterial = unlit;
            bubble.transform.SetParent(npc.transform, false);
            bubble.transform.localPosition = new Vector3(15f, name is "Lina" ? 41f : 52f) / Ppu;

            var expression = npc.gameObject.AddComponent<NpcExpression>();
            SetReferences(expression, ("view", npc.GetComponent<CharacterView>()), ("player", hero), ("time", time), ("bubble", bubble),
                ("greeting", Emote(mood.greet)), ("lateGreeting", Emote(mood.late)), ("bumped", Emote(mood.bump)));
            var data = new SerializedObject(expression);
            SetArray(data.FindProperty("thoughts"), mood.thoughts.Select(Emote).ToArray<Object>());
            string sheet = $"{Root}/Art/Characters/{name}/{name.ToLowerInvariant()}_gestos.png";
            if (System.IO.File.Exists(sheet))
            {
                var frames = CharacterSheet(sheet);
                SetArray(data.FindProperty("work"), frames.Take(8).ToArray<Object>());
                SetArray(data.FindProperty("reaction"), frames.Skip(8).ToArray<Object>());
            }
            data.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
