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
        // ao ver você como desconhecido, conhecido, amigo e próximo; à noite; ao ser empurrado; e no que pensa enquanto trabalha
        static readonly Dictionary<string, (string[] greet, string late, string bump, string[] thoughts)> Moods = new()
        {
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

        static Sprite Emote(string name) => ArtImporter.ImportSingle($"{Root}/Art/UI/Emotes/{name}.png", 0.25f, 0f);

        static void AddExpression(NpcController npc, string name, PlayerController hero, GameTime time)
        {
            var mood = Moods[name];
            var bubble = NewSprite("Emotion", Emote(mood.greet[0]), 12);
            bubble.sharedMaterial = unlit;
            bubble.transform.SetParent(npc.transform, false);
            bubble.transform.localPosition = new Vector3(15f, name is "Lina" ? 41f : 52f) / Ppu;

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
