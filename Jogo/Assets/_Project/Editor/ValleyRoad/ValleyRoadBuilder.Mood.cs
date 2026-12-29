using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Sound;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.EditorTools
{
    /// <summary>O que no vilarejo e no vale escurece com a história: plantas, lampiões, janelas, névoa e borboletas.</summary>
    public static partial class ValleyRoadBuilder
    {
        static void BuildVillageMood(GameTime time)
        {
            var mood = new GameObject("Village Mood").AddComponent<VillageMood>();
            SetReferences(mood, ("time", time), ("places", Object.FindFirstObjectByType<MusicDirector>()), ("view", Object.FindFirstObjectByType<CameraFollow>().GetComponent<UniversalAdditionalCameraData>()));
            _ = Regions; // carrega as fichas das ruínas, de onde vem a linha do chão de cada árvore seca
            Sprite Dry(string name) => RuinSprite(RegionArt + "/lago", name, ruins[name].sort);
            var trees = Enumerable.Range(1, 3).Select(i => Dry("arvore_seca" + i)).ToArray();
            var thorns = Enumerable.Range(1, 3).Select(i => Dry("espinheiro" + i)).ToArray();

            // a mesma planta morre sempre na mesma hora da história: a posição decide
            float When(Vector3 p, float first, float last)
            {
                float h = Mathf.Abs(Mathf.Sin(p.x * 12.9898f + p.y * 78.233f) * 43758.5453f) % 1f;
                return first + (last - first) * h;
            }
            int Pick(Vector3 p) => Mathf.Abs(Mathf.RoundToInt(p.x * 7f + p.y * 13f)) % 3;
            var plants = new List<(SpriteRenderer image, Sprite dead, float at)>();
            var lamps = new List<(NightGlow light, float at)>();
            foreach (var root in new[] { "Environment", "Village" }.Select(GameObject.Find))
            {
                foreach (Transform thing in root.transform)
                {
                    if (!thing.TryGetComponent(out SpriteRenderer image)) continue;
                    var p = thing.position;
                    if (thing.name.StartsWith("flores")) plants.Add((image, null, When(p, 0.15f, 0.62f)));
                    else if (thing.name.StartsWith("arbusto") || thing.name.StartsWith("arvore7")) plants.Add((image, thorns[Pick(p)], When(p, 0.26f, 0.95f)));
                    else if (thing.name.StartsWith("arvore")) plants.Add((image, trees[Pick(p)], When(p, 0.34f, 1.08f)));
                }
                foreach (var glow in root.GetComponentsInChildren<NightGlow>(true)) lamps.Add((glow, When(glow.transform.position, 0.40f, 1.55f)));
            }
            var data = new SerializedObject(mood);
            var list = data.FindProperty("plants");
            list.arraySize = plants.Count;
            for (int i = 0; i < plants.Count; i++)
            {
                var item = list.GetArrayElementAtIndex(i);
                item.FindPropertyRelative("image").objectReferenceValue = plants[i].image;
                item.FindPropertyRelative("dead").objectReferenceValue = plants[i].dead;
                item.FindPropertyRelative("at").floatValue = plants[i].at;
            }
            var lights = data.FindProperty("lights");
            lights.arraySize = lamps.Count;
            for (int i = 0; i < lamps.Count; i++)
            {
                lights.GetArrayElementAtIndex(i).FindPropertyRelative("light").objectReferenceValue = lamps[i].light;
                lights.GetArrayElementAtIndex(i).FindPropertyRelative("at").floatValue = lamps[i].at;
            }
            data.ApplyModifiedPropertiesWithoutUndo();

            var village = LoadLayout(VillageLayoutPath);
            var bands = new List<SpriteRenderer>();
            var frames = LifeFrames("nevoa");
            foreach (var area in new[] { new Rect(0f, 0f, layout.width / Ppu, layout.height / Ppu), new Rect(VillageOrigin, new Vector2(village.width, village.height) / Ppu) })
            {
                // três camadas em velocidades diferentes: uma só, sobre grama clara, não se vê
                int rows = Mathf.RoundToInt(area.height / 2.2f) * 3;
                for (int i = 0; i < rows; i++)
                {
                    var mist = LifeSprite(mood.transform, "Mist", frames[i % frames.Length], 33, new Vector3(area.center.x - 5f, area.yMin + area.height * (i + 0.5f) / rows));
                    mist.flipX = i % 3 == 1;
                    mist.drawMode = SpriteDrawMode.Tiled;
                    mist.size = new Vector2(area.width, 3f);
                    SetNumbers(mist.gameObject.AddComponent<Drift>(), ("speed", 0.2f + 0.13f * (i % 3)), ("span", 10f));
                    bands.Add(mist);
                }
            }
            SetList(mood, "mists", bands);
            SetReferences(mood, ("air", Object.FindFirstObjectByType<AmbientLife>()));
            SetList(mood, "birds", Object.FindObjectsByType<Skittish>(FindObjectsInactive.Include, FindObjectsSortMode.None).Select(s => s.gameObject));
        }
    }
}
