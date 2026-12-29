using System;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>Os jardins de pedra (capítulo 5). O que há neles vem de Arte/pixellab/jardins.py.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string GardenGate = "Jardins:porta", GardenSouth = "Jardins:sul";

        static void BuildGardens(PlaceLayout place, Rect area, EffectLibrary library)
        {
            var root = BuildPlaceShell(place);
            string art = $"{PlacesArt}/{place.name}/";
            Sprite Art(string name, float bottom = 4f) => ArtImporter.ImportSingle(art + name + ".png", 0.5f, bottom);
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
                    data.FindProperty("mark").stringValue = "Jardins:lampada" + ++lamps;
                    data.ApplyModifiedPropertiesWithoutUndo();
                }
                if (o.name == "bau") BuildChest(root, piece, position, "Chest_jardins_1", 120, IronBar(), 3);
                if (o.name == "jardineiro") Examine(root, "jardins_jardineiro", position + Vector3.down * (6f / Ppu), 40f, 60f, "Olhar");
                float half = o.name.StartsWith("arvore") ? 12f : piece.sprite.rect.width / 2f - 5f;
                AddBox(piece.gameObject, new Rect(-half, 0f, half * 2f, o.name.StartsWith("entulho") ? 22f : 9f), 4f);
            }
            var tree = place.objects.First(o => o.name == "arvore2");
            Examine(root, "jardins_arvore", InPlace(place, tree.x, tree.baseY + 6f), 36f, 60f, "Olhar");

            Glow(root, "Daylight", At("entrada") + Vector3.up * 1.6f, new Color(0.9f, 0.96f, 0.86f), 1f, 8f);
            Glow(root, "Heart Light", At("sino_meio") + Vector3.up, crystal, 0.75f, 9f);
            for (int g = 0; g < 360; g += 40)
            {
                float a = g * Mathf.Deg2Rad;
                Glow(root, "Dim Light", InPlace(place, 704f + 478f * Mathf.Cos(a), 700f + 478f * Mathf.Sin(a)), new Color(0.56f, 0.72f, 0.74f), 0.5f, 7f);
                if (g % 80 == 0) Glow(root, "Dim Light", InPlace(place, 704f + 282f * Mathf.Cos(a), 700f + 282f * Mathf.Sin(a)), new Color(0.56f, 0.72f, 0.74f), 0.45f, 7f);
            }

            PlaceGate(root, "jardins", "mata", "frente", "Subir", At("entrada") + Vector3.down * (4f / Ppu), new Vector2(56f, 16f), 8f, At("entrada") + Vector3.up * 0.8f, Vector2.up);

            foreach (var (mark, id) in new[] { ("sino_entrada", "jardins_1"), ("sino_meio", "jardins_2") })
            {
                var image = Piece("sino", At(mark));
                AddBox(image.gameObject, new Rect(-19f, 0f, 38f, 8f), 4f);
                var bell = Spot(root, "Elf Bell " + id, At(mark) + Vector3.down * (6f / Ppu), new Vector2(40f, 16f)).AddComponent<ElfBell>();
                SetReferences(bell, ("image", image), ("awake", Art("sino_aceso")), ("prompt", AddPrompt(bell.gameObject, 88f)), ("glow", Glow(image.transform, "Bell Light", image.transform.position + Vector3.up * 1.2f, crystal, 1.1f, 5f)));
                var data = new SerializedObject(bell);
                data.FindProperty("id").stringValue = id;
                data.ApplyModifiedPropertiesWithoutUndo();
            }

            // a porta do sul: só cede para quem vem do anel de dentro, e vira atalho
            var door = Piece("porta", At("porta_sul"), 0);
            var barrier = new GameObject("South Door Barrier").AddComponent<BoxCollider2D>();
            barrier.transform.SetParent(root, false);
            barrier.transform.position = At("porta_sul") + Vector3.up * (10f / Ppu);
            barrier.size = new Vector2(56f, 20f) / Ppu;
            var push = Spot(root, "South Door Lever", At("abre_sul") + Vector3.down * (30f / Ppu), new Vector2(40f, 16f)).AddComponent<MachineLever>();
            SetReferences(push, ("image", door), ("off", Art("porta")), ("on", Art("porta_aberta")), ("prompt", AddPrompt(push.gameObject, 20f)));
            var words = new SerializedObject(push);
            words.FindProperty("mark").stringValue = GardenSouth;
            words.FindProperty("hint").stringValue = "Abrir por dentro";
            words.ApplyModifiedPropertiesWithoutUndo();
            var way = new GameObject("South Door").AddComponent<MovesWithStory>();
            way.transform.SetParent(root, false);
            SetList(way, "loops", Array.Empty<SpriteLoop>());
            SetList(way, "shows", Array.Empty<SpriteRenderer>());
            SetList(way, "hides", Array.Empty<SpriteRenderer>());
            SetList(way, "barriers", new Collider2D[] { barrier });
            var mover = new SerializedObject(way);
            mover.FindProperty("mark").stringValue = GardenSouth;
            mover.ApplyModifiedPropertiesWithoutUndo();
            Examine(root, "jardins_porta_sul", At("porta_sul") + Vector3.down * (10f / Ppu), 40f, 66f, "Empurrar");
            During(root.Find("jardins_porta_sul").gameObject, "", GardenSouth);

            LinkArchive(root, place);
            Examine(root, "jardins_fecho", At("porta_fecho") + Vector3.down * (8f / Ppu), 40f, 70f, "Olhar");
            During(root.Find("jardins_fecho").gameObject, "", ArchiveLatch);

            // a merenda na sala do meio, e o tabuleiro que fica riscado no chão
            var picnic = Piece("merenda", At("merenda"), -40);
            Glow(picnic.transform, "Lantern Light", picnic.transform.position + new Vector3(0.75f, 0.5f), new Color(1f, 0.68f, 0.36f), 1.1f, 5.5f).gameObject.AddComponent<FireFlicker>();
            During(picnic.gameObject, "Cena:jardins_tranca", "Cena:fogo");
            During(Piece("damas_no_chao", At("damas"), -65).gameObject, "Cena:jardins_tranca", "");
            Examine(root, "jardins_damas", At("damas") + Vector3.up * 0.3f, 40f, 34f, "Olhar");
            During(root.Find("jardins_damas").gameObject, "Cena:fogo", "");

            var floor = new GameObject("Falling Floor").AddComponent<FallingFloor>();
            floor.transform.SetParent(root, false);
            floor.transform.position = InPlace(place, 704f, 700f);
            SetReferences(floor, ("back", Spotted("Falling Floor Back", At("queda"))));
            var drop = new SerializedObject(floor);
            drop.FindProperty("radii").vector2Value = new Vector2(228f, 296f) / Ppu;
            drop.FindProperty("angles").vector2Value = new Vector2(301f, 331f);
            drop.ApplyModifiedPropertiesWithoutUndo();

            foreach (var m in place.marks.Where(k => k.name.StartsWith("tinta_")))
            {
                var ink = NewSprite("Ink " + m.name, ArtImporter.ImportSingle($"{art}{m.name}.png"), -70);
                ink.transform.SetParent(root, false);
                ink.transform.position = InPlace(place, m.x, m.baseY);
                var data = new SerializedObject(ink.gameObject.AddComponent<InkWriting>());
                data.FindProperty("id").stringValue = m.name["tinta_".Length..];
                data.ApplyModifiedPropertiesWithoutUndo();
            }
            int index = 0;
            foreach (var m in place.marks.Where(k => k.name is "fungo" or "fantasma")) BuildMonster(root, m.name, InPlace(place, m.x, m.baseY), area, null, null, library, index++);
        }

        /// <summary>Na mata: a pedra redonda entra no altar do círculo, e a escada se abre no meio das pedras.</summary>
        static void LinkGardens(Transform root, RegionLayout region)
        {
            var altar = region.objects.First(o => o.name == "altar");
            Vector3 stairs = ToWorld(altar.x - 70f, altar.baseY + 62f);
            var hole = LifeSprite(root, "Garden Stairs", ArtImporter.ImportSingle($"{PlacesArt}/jardins/escada_no_circulo.png"), -46, stairs);
            During(hole.gameObject, GardenGate, "");
            var slot = Spot(root, "Garden Slot", ToWorld(altar.x + 46f, altar.baseY + 6f), new Vector2(34f, 18f)).AddComponent<MachineLever>();
            SetReferences(slot, ("image", hole), ("off", hole.sprite), ("on", hole.sprite), ("prompt", AddPrompt(slot.gameObject, 44f)), ("part", RoundKey()));
            var words = new SerializedObject(slot);
            words.FindProperty("mark").stringValue = GardenGate;
            words.FindProperty("hint").stringValue = "Encaixar a pedra";
            words.FindProperty("missingText").stringValue = "Há um encaixe redondo na beira do altar.\nFalta o que vai nele.";
            words.ApplyModifiedPropertiesWithoutUndo();
            PlaceGate(root, "mata", "jardins", "frente", "Descer", stairs, new Vector2(50f, 26f), 40f, stairs + Vector3.down * 1.5f, Vector2.down, needs: GardenGate);
        }
    }
}
