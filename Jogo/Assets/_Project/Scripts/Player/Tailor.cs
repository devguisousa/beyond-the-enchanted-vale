using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

namespace EnchantedVale.Player
{
    /// <summary>
    /// Veste as folhas do protagonista: troca as cores e carimba penteado e acessório na cabeça, quadro a quadro.
    /// As imagens originais não mudam; cada folha pedida vira uma nova, que precisa ser descartada com Discard.
    /// </summary>
    public sealed class Tailor
    {
        const int StampSize = 48, StampX = 24, StampY = 20;
        const int Mirrored = 1, Lying = 2;

        readonly Wardrobe.Body body;
        readonly Dictionary<int, Color32> colors = new();
        readonly HashSet<int> skinDeep;
        readonly Color32[] hair, accessory;
        readonly List<Object> made = new();

        public Tailor(Wardrobe wardrobe, string art, HeroLook look)
        {
            body = wardrobe.BodyOf(art);
            Dye("pele", look.skin);
            Dye("cabelo", look.hair);
            Dye("casaco", look.coat);
            Dye("cachecol", look.scarf);
            Dye("calca", look.trousers);
            var stamps = wardrobe.StampsOf(art);
            hair = Stamp(stamps.hairs, look.hairstyle);
            accessory = Stamp(stamps.accessories, look.accessory);
            skinDeep = new HashSet<int>(body.bodyColors);
            if (hair != null) skinDeep.UnionWith(hair.Where(c => c.a > 0).Select(Wardrobe.ToRgb));
        }

        void Dye(string part, int choice)
        {
            var found = body.parts.First(p => p.id == part);
            if (choice <= 0 || choice >= found.options.Length) return;
            for (int i = 0; i < found.from.Length; i++) colors[found.from[i]] = Wardrobe.ToColor(found.options[choice].to[i]);
        }

        static Color32[] Stamp(Texture2D[] list, int choice) => choice > 0 && choice < list.Length ? list[choice].GetPixels32() : null;

        /// <param name="frames">A folha inteira, na ordem.</param>
        public Sprite[] Dress(Sprite[] frames)
        {
            var source = frames[0].texture;
            var request = AsyncGPUReadback.Request(source, 0, TextureFormat.RGBA32);
            request.WaitForCompletion();
            if (request.hasError)
            {
                Debug.LogWarning($"[Aparência] Não deu para ler {source.name}: fica a original.");
                return frames;
            }
            var pixels = request.GetData<Color32>().ToArray();
            int width = source.width;
            string sheet = source.name.Length > body.body.Length ? source.name[(body.body.Length + 1)..] : string.Empty;
            int[] heads = body.sheets.First(s => s.name == sheet).heads;

            var late = new List<(int index, Color32 color)>();
            for (int i = 0; i < frames.Length; i++)
            {
                if (heads[i * 4 + 2] < 0) continue;
                if (hair != null) Press(hair, frames[i].rect, heads, i, pixels, width, null);
                if (accessory != null) Press(accessory, frames[i].rect, heads, i, pixels, width, late);
            }
            for (int i = 0; i < pixels.Length; i++)
                if (pixels[i].a > 0 && colors.TryGetValue(Wardrobe.ToRgb(pixels[i]), out var color)) pixels[i] = color;
            // o acessório tem cor própria: entra depois da tinta
            foreach (var (index, color) in late) pixels[index] = color;

            var texture = new Texture2D(width, source.height, TextureFormat.RGBA32, false) { name = source.name, filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
            texture.SetPixels32(pixels);
            texture.Apply(false, true);
            made.Add(texture);
            return frames.Select(f => Cut(texture, f.rect, f.pivot / f.rect.size, f.name)).ToArray();
        }

        public Sprite Cut(Texture2D texture, Rect rect, Vector2 pivot, string name)
        {
            var sprite = Sprite.Create(texture, rect, pivot, 32f, 0, SpriteMeshType.FullRect);
            sprite.name = name;
            made.Add(sprite);
            return sprite;
        }

        void Press(Color32[] stamp, Rect rect, int[] heads, int frame, Color32[] pixels, int width, List<(int, Color32)> late)
        {
            int moveX = heads[frame * 4], moveY = heads[frame * 4 + 1], view = heads[frame * 4 + 2], mode = heads[frame * 4 + 3];
            int left = (int)rect.x, top = (int)rect.yMax - 1, size = (int)rect.width, tall = (int)rect.height;
            for (int j = 0; j < StampSize; j++)
                for (int i = 0; i < StampSize; i++)
                {
                    var color = stamp[(StampSize - 1 - j) * StampSize * 5 + view * StampSize + i];
                    if (color.a == 0) continue;
                    int bodyX = body.headX[view] - StampX + i, bodyY = body.headY[view] - StampY + j;
                    int x = mode == Mirrored ? moveX - bodyX : mode == Lying ? moveX - bodyY : moveX + bodyX;
                    int y = mode == Lying ? moveY + bodyX : moveY + bodyY;
                    if (x < 0 || y < 0 || x >= size || y >= tall) continue;
                    int index = (top - y) * width + left + x;
                    // o que não é do corpo está na frente dele: arma, escudo, brilho do golpe
                    if (pixels[index].a > 0 && !skinDeep.Contains(Wardrobe.ToRgb(pixels[index]))) continue;
                    if (late == null) pixels[index] = color;
                    else late.Add((index, color));
                }
        }

        public void Discard()
        {
            foreach (var thing in made) Object.Destroy(thing);
            made.Clear();
        }
    }
}
