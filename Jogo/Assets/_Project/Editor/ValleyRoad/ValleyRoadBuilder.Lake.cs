using System;
using System.Linq;
using EnchantedVale.World;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.EditorTools
{
    /// <summary>O que o Lago Fundo tem de próprio: o caminho que a água esconde, a taverna que se acende sozinha e a estrada que o Vale mantém fechada.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string LowLake = "Porto:agua_baixa", LakeRoad = "Abre:lago";

        static void LinkLake(Transform root, RegionLayout region, string art)
        {
            // com a água do porto baixa, um banco de lodo liga a vila, a ilhota e o rancho
            var shoal = NewSprite("Shoal", ArtImporter.ImportSingle($"{art}/baixio.png"), -86);
            shoal.transform.SetParent(root, false);
            shoal.transform.position = ToWorld(region.shoalX + shoal.sprite.pivot.x, region.shoalY + shoal.sprite.rect.height - shoal.sprite.pivot.y);
            var deep = new GameObject("Deep Water");
            deep.transform.SetParent(root, false);
            foreach (var s in region.shoalSolids)
            {
                var box = deep.AddComponent<BoxCollider2D>();
                box.size = new Vector2(s.width, s.height) / Ppu;
                box.offset = ToWorld(s.x + s.width / 2f, s.y + s.height / 2f);
            }
            FollowMark(root, "Low Lake", LowLake, Array.Empty<SpriteLoop>(), new[] { shoal }, Array.Empty<SpriteRenderer>(), deep.GetComponents<Collider2D>().ToArray());

            // de dia, a taverna está escura. À noite, acende, e não há ninguém dentro
            var tavern = region.objects.First(o => o.name == "taverna");
            var panes = LifeSprite(root, "Tavern Glow", RuinSprite(art, "taverna_luz", ruins["taverna"].sort), 1, ToWorld(tavern.x, tavern.baseY), shines: true);
            SetReferences(panes.gameObject.AddComponent<NightGlow>(), ("sprite", panes), ("lamp", FlameOf(root, "taverna")));
            var lantern = FlameOf(root, "rancho");
            SetReferences(lantern.gameObject.AddComponent<NightGlow>(), ("lamp", lantern));
        }

        static Light2D FlameOf(Transform root, string ruin) => root.GetComponentsInChildren<Light2D>().First(l => l.name == "Flame" && l.transform.parent.name == ruin);

        /// <summary>No Vale, a cerca e a placa do desvio para o sul somem quando a história abre a estrada do lago.</summary>
        static void OpenLakeRoad()
        {
            var south = new Vector2(1120f, layout.height - 820f) / Ppu;
            foreach (var thing in GameObject.Find("Environment").GetComponentsInChildren<SpriteRenderer>().Where(r => r.name.StartsWith("cerca") || r.name.StartsWith("placa")).Where(r => Vector2.Distance((Vector2)r.transform.position, south) < 2.6f).ToArray())
                During(thing.gameObject, string.Empty, LakeRoad);
        }
    }
}
