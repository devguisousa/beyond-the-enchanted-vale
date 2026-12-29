using System;
using System.IO;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>Do outro lado do espelho da casa da ponta: a arena da Fellen (capítulo 6). As falas dos rostos vêm de Arte/pixellab/espelhos.py.</summary>
    public static partial class ValleyRoadBuilder
    {
        [Serializable] class FactSheet { public Fact[] facts; }
        [Serializable] class Fact { public string who, group, mark, line; }

        static void BuildMirrors(PlaceLayout place, Rect area, EffectLibrary library)
        {
            var root = BuildPlaceShell(place);
            string art = $"{PlacesArt}/{place.name}/";
            Sprite Art(string name, float bottom = 4f) => ArtImporter.ImportSingle(art + name + ".png", 0.5f, bottom);
            Sprite[] Frames(string name, int count, float bottom) => Enumerable.Range(0, count).Select(i => Art($"{name}_{i}", bottom)).ToArray();
            Sprite[] Named(string prefix, float bottom) => Directory.GetFiles($"{PlacesArt}/{place.name}", prefix + "_*.png").Select(Path.GetFileNameWithoutExtension).OrderBy(n => n, StringComparer.Ordinal).Select(n => Art(n, bottom)).ToArray();
            SpriteRenderer Part(Transform parent, string name, Sprite sprite, int order, bool shines)
            {
                var part = NewSprite(name, sprite, order);
                if (shines) part.sharedMaterial = unlit;
                part.transform.SetParent(parent, false);
                return part;
            }
            foreach (var o in place.objects)
            {
                var piece = Part(root, o.name, Art(o.name), o.name == "degrau" ? -40 : 0, false);
                piece.transform.position = InPlace(place, o.x, o.baseY);
                if (o.name != "degrau") Glow(piece.transform, "Mirror Light", piece.transform.position + Vector3.up * 1.6f, new Color(0.4f, 0.72f, 0.82f), 0.75f, 4.5f);
            }
            Glow(root, "Middle Light", MarkIn(place, "centro"), new Color(0.7f, 0.9f, 0.96f), 1.6f, 19f);

            var splash = Frames("respingo", 6, 8f);
            var faces = Enumerable.Range(0, 5).Select(i =>
            {
                var spot = Spot(root, "Borrowed Face", MarkIn(place, "centro"), new Vector2(40f, 26f));
                var face = spot.AddComponent<BorrowedFace>();
                var words = Part(spot.transform, "Words", Art("fala_marina_1_0", 0f), 46, true);
                words.transform.localPosition = new Vector3(0f, 60f / Ppu);
                SetReferences(face, ("body", Part(spot.transform, "Body", Art("copia_marina", 12f), 0, false)), ("words", words), ("prompt", AddPrompt(spot, 58f)));
                SetList(face, "splash", splash);
                return face;
            }).ToArray();

            var boss = (Fellen)BuildMonster(root, "fellen", MarkIn(place, "fellen"), area, null, null, library, 0);
            SetReferences(boss, ("notice", Part(root, "Fight Notice", Art("luta_escuta", 14f), 47, true)), ("spear", Part(root, "Water Spear", Art("lanca_0", 20f), -30, true)));
            // atrás dos espelhos, no escuro, e de ponta-cabeça na água
            var shadow = Part(root, "Looming", Art("vigia", 0f), -70, true);
            var mirrored = Part(root, "Reflection", Art("vigia_reflexo", 130f), -69, true);
            SetReferences(boss, ("looming", shadow), ("reflection", mirrored));
            SetList(boss, "faces", faces);
            SetList(boss, "looks", Named("copia", 12f));
            SetList(boss, "notices", Named("luta", 14f));
            SetList(boss, "lures", Named("isca", 0f));
            SetList(boss, "spearFrames", Frames("lanca", 5, 20f));
            var data = new SerializedObject(boss);
            var facts = JsonUtility.FromJson<FactSheet>(File.ReadAllText($"{PlacesFolder}/{place.name}.json")).facts;
            var lines = data.FindProperty("lines");
            lines.arraySize = facts.Length;
            for (int i = 0; i < facts.Length; i++)
            {
                var line = lines.GetArrayElementAtIndex(i);
                line.FindPropertyRelative("who").stringValue = facts[i].who;
                line.FindPropertyRelative("group").stringValue = facts[i].group;
                line.FindPropertyRelative("mark").stringValue = facts[i].mark;
                line.FindPropertyRelative("words").objectReferenceValue = Art(facts[i].line, 0f);
            }
            Vector2 middle = MarkIn(place, "centro");
            data.FindProperty("arena").rectValue = new Rect(middle - new Vector2(11f, 6.4f), new Vector2(22f, 12.8f));
            data.ApplyModifiedPropertiesWithoutUndo();
            During(boss.gameObject, "Cena:fel_espelho", "FellenPartiu");

            // só se volta depois que ela deixa de segurar os rostos
            var entry = MarkIn(place, "entrada");
            PlaceGate(root, "espelhos", "lagocasas", "espelho", "Voltar", entry + Vector3.down * (6f / Ppu), new Vector2(60f, 20f), 24f, entry + Vector3.up * 1.2f, Vector2.up, needs: "Cena:fel_rosto");
        }
    }
}
