using System;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.Inner;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.Story;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>A mente do protagonista: o que ela lê de Mente.txt e o que amanhece fora do lugar em casa.</summary>
    public static partial class ValleyRoadBuilder
    {
        static void BuildInnerLife(PlayerController hero, GameObject hud)
        {
            var script = AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "/UI/Hud/Mente.txt");
            CheckMind(MindBook.Parse(script.text));
            var life = hud.AddComponent<InnerLife>();
            SetReferences(life, ("script", script), ("player", hero), ("time", UnityEngine.Object.FindFirstObjectByType<GameTime>()), ("places", UnityEngine.Object.FindFirstObjectByType<MusicDirector>()));

            var room = GameObject.Find("House Interior").transform;
            // entre as duas camas, ao lado do travesseiro dele
            var chair = Furnish(room, "Chair By The Bed", "cadeira", 80f, 150f);
            AddBox(chair, new Rect(-10, 0, 20, 14), 4f);
            var plate = Furnish(room, "Third Plate", "terceiro_prato", 312f, 206f);
            var photo = NewSprite("Turned Photo", ArtImporter.ImportSingle(InteriorArt + "/foto_virada.png", 0.5f, 0f), -95).gameObject;
            photo.transform.SetParent(room, false);
            photo.transform.position = InRoom(229.5f, 56f);
            var wrong = new (Feeling feeling, GameObject shown, string hidden, string from, bool solid)[]
            {
                (Feeling.Fear, chair, "cadeira", "", true), (Feeling.Loneliness, plate, null, "", false),
                (Feeling.Guilt, photo, "foto", "Capitulo:3", false) // antes disso, a história ainda precisa da foto
            };
            var data = new SerializedObject(life);
            var list = data.FindProperty("atHome");
            list.arraySize = wrong.Length;
            for (int i = 0; i < wrong.Length; i++)
            {
                var item = list.GetArrayElementAtIndex(i);
                item.FindPropertyRelative("feeling").enumValueIndex = (int)wrong[i].feeling;
                item.FindPropertyRelative("shown").objectReferenceValue = wrong[i].shown;
                item.FindPropertyRelative("hidden").objectReferenceValue = wrong[i].hidden == null ? null : room.Find(wrong[i].hidden).gameObject;
                item.FindPropertyRelative("from").stringValue = wrong[i].from;
                item.FindPropertyRelative("isSolid").boolValue = wrong[i].solid;
                wrong[i].shown.SetActive(false);
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            During(Furnish(room, "Bed Lump", "cama_coberta", 42f, 160f), "Sonho:cama", "Sonho:acordou");
        }

        /// <summary>Um desenho do tamanho do móvel, um fio à frente dele.</summary>
        static GameObject Furnish(Transform room, string name, string art, float x, float baseY)
        {
            const float sortLine = 4f;
            var piece = NewSprite(name, ArtImporter.ImportSingle($"{InteriorArt}/{art}.png", 0.5f, sortLine), 0);
            piece.transform.SetParent(room, false);
            piece.transform.position = InRoom(x, baseY - sortLine) + Vector3.down * 0.01f;
            return piece.gameObject;
        }

        /// <summary>Marca, pessoa ou lugar que não existe aparece já na montagem.</summary>
        static void CheckMind(MindBook book)
        {
            var exists = StoryMarks();
            var people = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsInactive.Include, FindObjectsSortMode.None).Where(t => t.Dialogue != null).Select(t => t.Dialogue.Id).ToHashSet();
            var wounds = EchoBook.Parse(AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "/UI/Hud/Ecos.txt").text).Wounds.SelectMany(w => new[] { w.FeltMark, w.ForgivenMark }).ToHashSet();
            var marks = book.Burdens.SelectMany(b => new[] { b.From, b.Until }).Where(m => m.Length > 0).Concat(book.Thoughts.SelectMany(t => t.Needs.Select(n => n.TrimStart('!'))));
            string wrong = marks.FirstOrDefault(m => !exists(m) && !wounds.Contains(m) && !people.Contains(m)) ?? book.Thoughts.Select(t => t.With).FirstOrDefault(w => w.Length > 0 && !people.Contains(w))
                ?? book.Thoughts.Select(t => t.Place).FirstOrDefault(p => p.Length > 0 && string.IsNullOrEmpty(Places.NameOf(p)));
            if (wrong != null) throw new ArgumentException($"Mente.txt: não existe {wrong}");
        }
    }
}
