using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace EnchantedVale.Player
{
    /// <summary>
    /// O que dá para mudar no protagonista. Os dados saem de Arte/pixellab/personalizar.py: cada parte do corpo
    /// tem tons só dela, e trocar uma cor é procurar o tom na tabela.
    /// </summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Wardrobe")]
    public sealed class Wardrobe : ScriptableObject
    {
        [Serializable] public sealed class Option { public string name; public int[] to; }
        [Serializable] public sealed class Part { public string id; public int[] from; public Option[] options; }
        [Serializable] public sealed class Sheet { public string name; [Tooltip("Por quadro: x, y, vista e modo.")] public int[] heads; }
        [Serializable] public sealed class Body { public string body; public int[] bodyColors, headX, headY; public Part[] parts; public Sheet[] sheets; }
        [Serializable] sealed class Data { public Body[] looks; public string[] hairs, accessories; }
        [Serializable] public sealed class Stamps { public string body; public Texture2D[] hairs, accessories; }

        [SerializeField] TextAsset file;
        [Tooltip("O primeiro de cada lista é vazio: penteado natural e sem acessório.")]
        [SerializeField] Stamps[] stamps;

        Data data;
        Data Loaded => data ??= JsonUtility.FromJson<Data>(file.text);

        public IReadOnlyList<string> Hairs => Loaded.hairs;
        public IReadOnlyList<string> Accessories => Loaded.accessories;
        public Body BodyOf(string art) => Loaded.looks.First(b => b.body == art);
        public Stamps StampsOf(string art) => stamps.First(s => s.body == art);
        public Part PartOf(string art, string part) => BodyOf(art).parts.First(p => p.id == part);

        public static Color32 ToColor(int rgb) => new((byte)(rgb >> 16), (byte)(rgb >> 8), (byte)rgb, 255);
        public static int ToRgb(Color32 color) => color.r << 16 | color.g << 8 | color.b;
    }
}
