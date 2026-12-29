using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>O porto afundado do Lago Fundo (capítulo 6). O que há nele, e onde a água barra, vem de Arte/pixellab/porto.py.</summary>
    public static partial class ValleyRoadBuilder
    {
        static readonly Color PortBlue = new(0.42f, 0.84f, 1f);

        static void BuildPort(PlaceLayout place, Rect area, EffectLibrary library)
        {
            const string Crank = "Porto:manivela", Grate = "Porto:grade";
            var root = BuildPlaceShell(place);
            string art = $"{PlacesArt}/{place.name}/";
            Sprite Art(string name, float bottom = 4f) => ArtImporter.ImportSingle(art + name + ".png", 0.5f, bottom);
            Vector3 At(string mark) => MarkIn(place, mark);
            SpriteRenderer Piece(string name, Vector3 here, int order = 0)
            {
                var piece = NewSprite(name, Art(name), order);
                piece.transform.SetParent(root, false);
                piece.transform.position = here;
                return piece;
            }
            Rect World(CaveBox b) => new((Vector2)InPlace(place, b.x, b.y + b.height), new Vector2(b.width, b.height) / Ppu);
            Collider2D[] Boxes(string name, CaveBox[] boxes)
            {
                var holder = new GameObject(name);
                holder.transform.SetParent(root, false);
                return boxes.Select(b =>
                {
                    var box = holder.AddComponent<BoxCollider2D>();
                    var r = World(b);
                    box.offset = r.center;
                    box.size = r.size;
                    return (Collider2D)box;
                }).ToArray();
            }

            // em que altura cada coisa está: o que fica no fundo some debaixo da água
            List<GameObject> mid = new(), floor = new();
            void Sink(GameObject thing, Vector3 here)
            {
                if (place.mid.Any(b => World(b).Contains(here + Vector3.up * 0.1f))) mid.Add(thing);
                else if (place.floor.Any(b => World(b).Contains(here + Vector3.up * 0.1f))) floor.Add(thing);
            }
            int chests = 0;
            foreach (var o in place.objects)
            {
                var here = InPlace(place, o.x, o.baseY);
                bool lamp = o.name == "lume", mirror = o.name == "espelho", column = o.name.StartsWith("coluna");
                var piece = NewSprite(o.name, Art(lamp ? "lume_0" : o.name), 0);
                piece.transform.SetParent(root, false);
                piece.transform.position = here;
                if (lamp)
                {
                    piece.sharedMaterial = unlit;
                    Animate(piece.gameObject, Enumerable.Range(0, 4).Select(i => Art($"lume_{i}")).ToArray(), 7f, 0f);
                    Glow(piece.transform, "Blue Fire", here + Vector3.up * 0.8f, PortBlue, 1.15f, 6f).gameObject.AddComponent<FireFlicker>();
                }
                float half = piece.sprite.rect.width / 2f - 5f;
                if (!lamp && !mirror) AddBox(piece.gameObject, new Rect(-half, 0f, half * 2f, o.name == "prateleira" ? 12f : 10f), 4f);
                if (column) AddCaster(piece);
                else if (!mirror) Sink(piece.gameObject, here);
                if (o.name == "bau") BuildChest(root, piece, here, $"Chest_porto_{++chests}", chests == 1 ? 140 : 220, IronBar(), chests == 1 ? 3 : 6);
                if (o.name == "prateleira") Examine(root, "porto_prateleira", here + Vector3.down * (6f / Ppu), 90f, 60f, "Olhar");
                if (mirror) Examine(root, "porto_espelho", here + Vector3.down * (6f / Ppu), 34f, 50f, "Olhar");
            }

            // três águas, uma por altura, e as jangadas entre os patamares
            SpriteRenderer Water(string name, bool moves)
            {
                var water = NewSprite(name, ArtImporter.ImportSingle($"{art}{name}{(moves ? "_0" : "")}.png"), -80);
                water.transform.SetParent(root, false);
                water.transform.position = InPlace(place, place.width / 2f, place.height / 2f);
                if (moves) Animate(water.gameObject, Enumerable.Range(0, 4).Select(i => ArtImporter.ImportSingle($"{art}{name}_{i}.png")).ToArray(), 3f, 0f);
                return water;
            }
            var level = new GameObject("Port Water").AddComponent<PortWater>();
            level.transform.SetParent(root, false);
            SetList(level, "waters", new[] { Water("agua_baixa", false), Water("agua_media", true), Water("agua_alta", true) });
            SetList(level, "overMid", Boxes("Water Over Arcade", place.mid));
            SetList(level, "overFloor", Boxes("Water Over Floor", place.floor));
            SetList(level, "midThings", mid);
            SetList(level, "floorThings", floor);
            var data = new SerializedObject(level);
            void Areas(string field, CaveBox[] boxes)
            {
                var list = data.FindProperty(field);
                list.arraySize = boxes.Length;
                for (int i = 0; i < boxes.Length; i++) list.GetArrayElementAtIndex(i).rectValue = World(boxes[i]);
            }
            Areas("mid", place.mid);
            Areas("floor", place.floor);
            var rafts = data.FindProperty("rafts");
            rafts.arraySize = 2;
            foreach (var (index, name, ends, serves) in new[] { (0, "jangada1", place.raft1, 2), (1, "jangada2", place.raft2, 1) })
            {
                var raft = NewSprite(name, ArtImporter.ImportSingle($"{art}{name}.png", 0.5f, 10f), -44);
                raft.transform.SetParent(root, false);
                raft.transform.position = At(name);
                var item = rafts.GetArrayElementAtIndex(index);
                item.FindPropertyRelative("image").objectReferenceValue = raft;
                item.FindPropertyRelative("level").intValue = serves;
                SetArray(item.FindPropertyRelative("ends"), Boxes(name + " Ends", ends).ToArray<UnityEngine.Object>());
            }
            data.ApplyModifiedPropertiesWithoutUndo();

            void Wheel(string mark, bool first, string needs)
            {
                var image = Piece("roda", At(mark));
                AddBox(image.gameObject, new Rect(-16f, 0f, 32f, 8f), 4f);
                var wheel = Spot(root, "Wheel " + mark, At(mark) + Vector3.down * (6f / Ppu), new Vector2(36f, 16f)).AddComponent<PortWheel>();
                SetReferences(wheel, ("water", level), ("image", image), ("bare", Art("roda_nua")), ("whole", Art("roda")), ("turned", Art("roda_girada")), ("prompt", AddPrompt(wheel.gameObject, 58f)));
                var words = new SerializedObject(wheel);
                words.FindProperty("first").boolValue = first;
                words.FindProperty("needs").stringValue = needs;
                words.FindProperty("missingText").stringValue = "Falta a manivela.\nSem ela, o eixo não gira.";
                words.ApplyModifiedPropertiesWithoutUndo();
                if (!first) mid.Add(image.gameObject);
            }
            Wheel("roda1", true, Crank);
            Wheel("roda2", false, "");
            SetList(level, "midThings", mid);

            void Lever(string name, string at, string off, string on, string mark, string hint, bool solid)
            {
                var image = Piece(off, At(at));
                if (solid) AddBox(image.gameObject, new Rect(-10f, 0f, 20f, 8f), 4f);
                var lever = Spot(root, name, At(at) + Vector3.down * (6f / Ppu), new Vector2(34f, 16f)).AddComponent<MachineLever>();
                SetReferences(lever, ("image", image), ("off", Art(off)), ("on", Art(on)), ("prompt", AddPrompt(lever.gameObject, solid ? 54f : 30f)));
                var words = new SerializedObject(lever);
                words.FindProperty("mark").stringValue = mark;
                words.FindProperty("hint").stringValue = hint;
                words.ApplyModifiedPropertiesWithoutUndo();
            }
            Lever("Crank", "manivela", "chao_manivela", "vazio", Crank, "Pegar a manivela", false);
            Glow(root, "Shine", At("manivela") + Vector3.up * 0.2f, new Color(1f, 0.84f, 0.5f), 0.6f, 1.7f);
            Lever("Grate Lever", "alavanca", "alavanca", "alavanca_baixa", Grate, "Puxar a alavanca", true);

            var shut = Piece("grade", At("grade"));
            var open = Piece("grade_aberta", At("grade") + Vector3.up * (58f / Ppu));
            var bars = new GameObject("Grate Solid").AddComponent<BoxCollider2D>();
            bars.transform.SetParent(root, false);
            bars.transform.position = At("grade");
            bars.size = new Vector2(76f, 14f) / Ppu;
            FollowMark(root, "Grate", Grate, Array.Empty<SpriteLoop>(), new[] { open }, new[] { shut }, new Collider2D[] { bars });

            PlaceGate(root, "porto", "lago", "porto", "Subir", At("entrada") + Vector3.up * (4f / Ppu), new Vector2(60f, 18f), 40f, At("entrada") + Vector3.down * 0.7f, Vector2.down);
            Glow(root, "Daylight", At("entrada") + Vector3.up * 0.6f, new Color(0.72f, 0.84f, 0.84f), 1f, 5f);
            Glow(root, "Hall Light", InPlace(place, 576f, 560f), new Color(0.3f, 0.56f, 0.66f), 0.5f, 17f);
            Glow(root, "Chamber Light", At("mulher"), PortBlue, 0.7f, 6f);
            int count = 0;
            foreach (var m in place.marks.Where(k => k.name is "afogado" or "fantasma")) BuildMonster(root, m.name, InPlace(place, m.x, m.baseY), area, null, null, library, count++);
        }
    }
}
