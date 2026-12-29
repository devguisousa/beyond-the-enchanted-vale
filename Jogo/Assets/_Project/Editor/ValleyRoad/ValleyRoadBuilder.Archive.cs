using System;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>O arquivo dos Elfos Superiores (capítulo 5). O que há nele vem de Arte/pixellab/registro.py.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string ArchiveLatch = "Jardins:fecho", ArchiveDoor = "Arquivo:porta";

        static void BuildArchive(PlaceLayout place, Rect area, EffectLibrary library)
        {
            var root = BuildPlaceShell(place);
            string art = $"{PlacesArt}/{place.name}/";
            Sprite Art(string name, float bottom = 4f) => ArtImporter.ImportSingle(art + name + ".png", 0.5f, bottom);
            Sprite[] Frames(string name, int count, float bottom = 4f) => Enumerable.Range(0, count).Select(i => Art($"{name}_{i}", bottom)).ToArray();
            Vector3 At(string mark) => MarkIn(place, mark);
            SpriteRenderer Piece(string name, Vector3 position, int order = 0, float bottom = 4f)
            {
                var piece = NewSprite(name, Art(name, bottom), order);
                piece.transform.SetParent(root, false);
                piece.transform.position = position;
                return piece;
            }
            Transform Spotted(string name, Vector3 where)
            {
                var mark = Marker(name, where);
                mark.SetParent(root, true);
                return mark;
            }
            var crystal = new Color(0.62f, 0.9f, 1f);

            int lamps = 0;
            foreach (var o in place.objects)
            {
                var position = InPlace(place, o.x, o.baseY);
                var piece = Piece(o.name, position);
                if (o.name == "lampada")
                {
                    var lamp = piece.gameObject.AddComponent<CrystalLamp>();
                    SetReferences(lamp, ("image", piece), ("lit", Art("lampada_acesa")), ("glow", Glow(piece.transform, "Crystal Light", position + Vector3.up * 1.5f, crystal, 0f, 4.5f)));
                    var data = new SerializedObject(lamp);
                    data.FindProperty("mark").stringValue = "Arquivo:lampada" + ++lamps;
                    data.ApplyModifiedPropertiesWithoutUndo();
                }
                float half = piece.sprite.rect.width / 2f - 4f;
                AddBox(piece.gameObject, new Rect(-half, 0f, half * 2f, o.name == "mesa" ? 26f : 10f), 4f);
            }
            var desk = Piece("mesa", At("mesa_ante"));
            AddBox(desk.gameObject, new Rect(-54f, 0f, 108f, 26f), 4f);
            foreach (var (mark, x) in new[] { ("mesa_ante", 4f), ("metrius", 4f) })
            {
                var quill = Piece("pena_0", At(mark) + new Vector3(x, mark == "metrius" ? 34f : 42f) / Ppu, 1);
                quill.name = "Quill";
                Animate(quill.gameObject, Frames("pena", 4), 6f, 0f);
                if (mark == "metrius") During(quill.gameObject, "", "Cena:arq_metrius");
            }
            foreach (var (x, y, strength, radius) in new[] { (688f, 1700f, 0.8f, 7f), (688f, 1560f, 0.5f, 6f), (688f, 1380f, 0.42f, 6f), (688f, 1200f, 0.42f, 6f), (688f, 1050f, 0.5f, 6f), (688f, 920f, 0.95f, 8f), (688f, 450f, 0.95f, 12f), (330f, 300f, 0.7f, 9f), (1046f, 300f, 0.7f, 9f), (330f, 600f, 0.6f, 8f), (1046f, 600f, 0.6f, 8f) })
                Glow(root, "Dim Light", InPlace(place, x, y), new Color(0.62f, 0.76f, 0.82f), strength, radius);

            PlaceGate(root, "arquivo", "jardins", "fecho", "Sair", At("entrada") + Vector3.down * (4f / Ppu), new Vector2(56f, 16f), 8f, At("entrada") + Vector3.up * 0.8f, Vector2.up);

            // o corredor: do fim da chegada até a antessala
            BuildHush(root, "Hush Hall", place, 600f, 1000f, 776f, 1600f, Spotted("Hush Back", At("queda")), Art, Frames, runs: true);
            foreach (var m in place.marks.Where(k => k.name.StartsWith("tinta_")))
            {
                var ink = NewSprite("Ink " + m.name, ArtImporter.ImportSingle($"{art}{m.name}.png"), -70);
                ink.transform.SetParent(root, false);
                ink.transform.position = InPlace(place, m.x, m.baseY);
                var data = new SerializedObject(ink.gameObject.AddComponent<InkWriting>());
                data.FindProperty("id").stringValue = "arq_" + m.name["tinta_".Length..];
                data.ApplyModifiedPropertiesWithoutUndo();
            }

            SwingDoor(root, "Archive Door", At("porta_salao"), Art("porta"), Art("porta_aberta"), ArchiveDoor);
            Piece("certidoes", At("certidoes"));
            AddBox(root.Find("certidoes").gameObject, new Rect(-13f, 0f, 26f, 10f), 4f);
            During(root.Find("certidoes").gameObject, "", Metrius.Fight);

            void Look(string text, string mark, float width, string hint) => Examine(root, text, At(mark) + Vector3.down * (6f / Ppu), width, 60f, hint);
            Look("arquivo_nascimentos", "nascimentos", 70f, "Ler");
            Look("arquivo_partidas", "partidas", 70f, "Ler");
            Look("arquivo_elfos", "elfos", 60f, "Ler");
            Look("arquivo_certidoes", "certidoes", 34f, "Olhar");
            During(root.Find("arquivo_certidoes").gameObject, "", Metrius.Fight);
            BuildMetrius(root, place, area, library, Art, Frames);
            Examine(root, "arquivo_cadeira", InPlace(place, 776f, 252f), 30f, 40f, "Olhar");
            
        }

        /// <summary>Uma porta que se abre com a história: some a folha fechada, aparece a aberta, e o vão fica livre.</summary>
        static void SwingDoor(Transform root, string name, Vector3 where, Sprite shut, Sprite open, string mark)
        {
            SpriteRenderer Leaf(string kind, Sprite sprite)
            {
                var leaf = NewSprite(name + kind, sprite, -19);
                leaf.transform.SetParent(root, false);
                leaf.transform.position = where;
                return leaf;
            }
            var gap = new GameObject(name + " Gap").AddComponent<BoxCollider2D>();
            gap.transform.SetParent(root, false);
            gap.transform.position = where + Vector3.up * (10f / Ppu);
            gap.size = new Vector2(56f, 20f) / Ppu;
            var part = new GameObject(name).AddComponent<MovesWithStory>();
            part.transform.SetParent(root, false);
            SetList(part, "loops", Array.Empty<SpriteLoop>());
            SetList(part, "shows", new[] { Leaf(" Open", open) });
            SetList(part, "hides", new[] { Leaf(" Shut", shut) });
            SetList(part, "barriers", new Collider2D[] { gap });
            var data = new SerializedObject(part);
            data.FindProperty("mark").stringValue = mark;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static Hush BuildHush(Transform root, string name, PlaceLayout place, float x0, float y0, float x1, float y1, Transform back, Func<string, float, Sprite> art, Func<string, int, float, Sprite[]> frames, bool runs)
        {
            var hush = new GameObject(name).AddComponent<Hush>();
            hush.transform.SetParent(root, false);
            SpriteRenderer Part(string part, Sprite sprite, int order)
            {
                var image = NewSprite(part, sprite, order);
                image.sharedMaterial = unlit;
                image.transform.SetParent(hush.transform, false);
                return image;
            }
            var ink = frames("poca", 6, 16f);
            var rings = frames("passo", 4, 8f);
            SetReferences(hush, ("edge", Part("Edge", art("borda", 180f), 60)), ("ink", Part("Ink", ink[0], -30)), ("ring", Part("Ring", rings[0], -31)), ("back", back));
            SetList(hush, "inkFrames", ink);
            SetList(hush, "ringFrames", rings);
            var data = new SerializedObject(hush);
            Vector2 low = InPlace(place, x0, y1), high = InPlace(place, x1, y0);
            data.FindProperty("zone").rectValue = new Rect(low, high - low);
            data.FindProperty("runs").boolValue = runs;
            data.ApplyModifiedPropertiesWithoutUndo();
            return hush;
        }

        /// <summary>Metrius à mesa, na luta e depois dela, com os três sinos em volta.</summary>
        static void BuildMetrius(Transform root, PlaceLayout place, Rect area, EffectLibrary library, Func<string, float, Sprite> art, Func<string, int, float, Sprite[]> frames)
        {
            Vector3 At(string mark) => MarkIn(place, mark);
            var crystal = new Color(0.62f, 0.9f, 1f);
            SpriteRenderer Part(string name, Sprite sprite, int order)
            {
                var part = NewSprite(name, sprite, order);
                part.sharedMaterial = unlit;
                part.transform.SetParent(root, false);
                return part;
            }
            foreach (var (name, from, until) in new[] { ("Metrius Copying", "Cena:arq_metrius", Metrius.Fight), ("Metrius Spared", "CoroaFica", "") })
            {
                var seated = NewSprite(name, art("metrius_mesa", 7f), 0);
                seated.transform.SetParent(root, false);
                seated.transform.position = At("metrius") + Vector3.up * (10f / Ppu);
                During(seated.gameObject, from, until);
            }

            var bells = new[] { "sino_1", "sino_2", "sino_3" }.Select(mark =>
            {
                var image = NewSprite("Hall Bell", art("sino", 4f), 0);
                image.transform.SetParent(root, false);
                image.transform.position = At(mark);
                AddBox(image.gameObject, new Rect(-19f, 0f, 38f, 8f), 4f);
                var bell = Spot(root, "Boss Bell " + mark, At(mark) + Vector3.down * (6f / Ppu), new Vector2(44f, 18f)).AddComponent<BossBell>();
                SetReferences(bell, ("image", image), ("awake", art("sino_aceso", 4f)), ("prompt", AddPrompt(bell.gameObject, 88f)), ("glow", Glow(image.transform, "Bell Light", image.transform.position + Vector3.up * 1.2f, crystal, 1f, 6f)));
                return bell;
            }).ToArray();

            var hush = BuildHush(root, "Hush Fight", place, 208f, 176f, 1168f, 720f, null, art, frames, runs: false);
            var boss = (Metrius)BuildMonster(root, "metrius", At("metrius") + Vector3.down * 2.2f, area, null, null, library, 0);
            var door = new GameObject("Fight Door").AddComponent<BoxCollider2D>();
            door.transform.SetParent(root, false);
            door.transform.position = InPlace(place, 688f, 728f);
            door.size = new Vector2(64f, 12f) / Ppu;
            var desk = Marker("Metrius Desk", At("metrius") + Vector3.down * 2.2f);
            desk.SetParent(root, true);
            var flood = Part("Ink Flood", art("mancha", 16f), -62);
            flood.drawMode = SpriteDrawMode.Tiled;
            SetReferences(boss, ("desk", desk), ("hush", hush), ("door", door), ("phrase", Part("Fight Phrase", art("luta_consta", 14f), -29)), ("memory", Part("Memory", art("memoria_hoje", 44f), -61)),
                ("flood", flood), ("blot", Part("Ink Blot", art("borrao", 34f), -60)), ("chips", Part("Crown Chips", art("lasca_0", 14f), 22)));
            SetList(boss, "bells", bells);
            SetList(boss, "chipFrames", frames("lasca", 4, 14f));
            Sprite[] Lines(string prefix) => System.IO.Directory.GetFiles($"{PlacesArt}/arquivo", prefix + "_*.png").Select(System.IO.Path.GetFileNameWithoutExtension).OrderBy(n => n, StringComparer.Ordinal).Select(n => ArtImporter.ImportSingle($"{PlacesArt}/arquivo/{n}.png")).ToArray();
            SetList(boss, "phrases", Lines("luta"));
            SetList(boss, "memories", Lines("memoria"));
            var data = new SerializedObject(boss);
            Vector2 low = InPlace(place, 208f, 720f), high = InPlace(place, 1168f, 176f);
            data.FindProperty("arena").rectValue = new Rect(low, high - low);
            data.ApplyModifiedPropertiesWithoutUndo();
            During(boss.gameObject, Metrius.Fight, "Cena:sil_coroa");
        }

        /// <summary>Do lado dos jardins: o fecho que o Garrick abre.</summary>
        static void LinkArchive(Transform root, PlaceLayout gardens)
        {
            Vector3 door = MarkIn(gardens, "porta_fecho");
            Sprite Leaf(string name) => ArtImporter.ImportSingle($"{PlacesArt}/jardins/{name}.png", 0.5f, 4f);
            SwingDoor(root, "Latch Door", door, Leaf("porta_fecho"), Leaf("porta_aberta"), ArchiveLatch);
            PlaceGate(root, "jardins", "arquivo", "fecho", "Entrar", door + Vector3.down * (8f / Ppu), new Vector2(40f, 16f), 70f, door + Vector3.down * 1f, Vector2.down, needs: ArchiveLatch);
        }
    }
}
