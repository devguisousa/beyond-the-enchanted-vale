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

            LinkLakeHouses(root, region);

            // o fogo do rancho, aceso desde que o Otávio voltou
            var pit = region.objects.Where(o => o.name == "fogueira").First();
            var flames = Enumerable.Range(0, 4).Select(i => ArtImporter.ImportSingle($"{art}/chama_{i}.png", 0.5f, 0f)).ToArray();
            var fire = LifeSprite(root, "Ranch Fire", flames[0], 1, ToWorld(pit.x, pit.baseY - 12f), shines: true);
            Animate(fire.gameObject, flames, 8f);
            Glow(fire.transform, "Ranch Fire Light", fire.transform.position + Vector3.up * 0.4f, new Color(1f, 0.62f, 0.28f), 1.3f, 7f).gameObject.AddComponent<FireFlicker>();
            During(fire.gameObject, "Cena:est_ponta", string.Empty);

            // de dia, a taverna está escura. À noite, acende, e não há ninguém dentro
            var tavern = region.objects.First(o => o.name == "taverna");
            var panes = LifeSprite(root, "Tavern Glow", RuinSprite(art, "taverna_luz", ruins["taverna"].sort), 1, ToWorld(tavern.x, tavern.baseY), shines: true);
            SetReferences(panes.gameObject.AddComponent<NightGlow>(), ("sprite", panes), ("lamp", FlameOf(root, "taverna")));
            var lantern = FlameOf(root, "rancho");
            SetReferences(lantern.gameObject.AddComponent<NightGlow>(), ("lamp", lantern));
        }

        /// <summary>As portas da vila que abrem. A da ponta só cede quando a história deixa.</summary>
        static void LinkLakeHouses(Transform root, RegionLayout region)
        {
            Placement House(string name, float x, float y) => region.objects.Where(o => o.name == name).OrderBy(o => Vector2.Distance(new Vector2(o.x, o.baseY), new Vector2(x, y))).First();
            foreach (var (house, via, side, needs) in new[] { (House("casa_estaca3", 1340f, 1140f), "boias", 31f, ""), (House("casa_estaca1", 880f, 1120f), "remos", 29f, ""), (House("casa_estaca2", 800f, 1500f), "rede", -31f, ""), (House("casa_ponta", 1034f, 2272f), "ponta", 0f, "Fellen:porta"), (House("casa_barcos", 1920f, 2510f), "porto", 0f, "ChaveDoPorto") })
                PlaceGate(root, "lago", via == "porto" ? "porto" : "lagocasas", via, "Entrar", ToWorld(house.x + side, house.baseY - 2f), new Vector2(34f, 16f), 62f, ToWorld(house.x + side, house.baseY + 26f), Vector2.down, needs: needs);
        }

        /// <summary>As casas por dentro, todas na mesma cena e longe umas das outras. O que há nelas vem de Arte/pixellab/lago_casas.py.</summary>
        static void BuildLakeHouses(PlaceLayout place)
        {
            var root = BuildPlaceShell(place);
            foreach (var o in place.objects)
            {
                bool onWall = o.name is "espelho_virado" or "espelho_pano" or "riscos" or "lista" or "retrato" or "trincos";
                var piece = NewSprite(o.name, ArtImporter.ImportSingle($"{PlacesArt}/{place.name}/{o.name}.png", 0.5f, onWall ? 0f : 4f), onWall ? -20 : 0);
                piece.transform.SetParent(root, false);
                piece.transform.position = InPlace(place, o.x, o.baseY);
                if (onWall) continue;
                float half = piece.sprite.rect.width / 2f - 4f, depth = o.name.StartsWith("cama") ? 78f : o.name == "mesa_quatro" ? 30f : 10f;
                AddBox(piece.gameObject, new Rect(-half, 0f, half * 2f, depth), 4f);
            }
            foreach (var (mark, text) in new[] { ("boias_mesa", "lc_mesa"), ("boias_espelho", "lc_espelho"), ("remos_cadeira", "lc_cadeira"), ("remos_riscos", "lc_riscos"), ("remos_espelho", "lc_espelho"), ("rede_lista", "lc_lista"), ("rede_espelho", "lc_espelho"), ("rede_rede", "lc_rede"), ("ponta_retrato", "lc_retrato"), ("ponta_trincos", "lc_trincos"), ("ponta_cama", "lc_cama") })
                Examine(root, text, MarkIn(place, mark), 56f, 50f, "Olhar");
            foreach (var room in new[] { "boias", "remos", "rede", "ponta" })
            {
                // luz fria da janela, e nada aceso
                Glow(root, "Window Light", MarkIn(place, room + "_luz"), new Color(0.62f, 0.78f, 0.84f), 1.7f, 9.5f);
                var door = MarkIn(place, room + "_porta");
                if (room == "ponta")
                {
                    // o espelho coberto: primeiro se tira o pano, depois se passa por ele
                    var glass = MarkIn(place, "ponta_espelho");
                    var veil = new GameObject("Veil");
                    veil.transform.SetParent(root, false);
                    Examine(veil.transform, "lc_veu", glass, 44f, 60f, "Olhar");
                    During(veil, string.Empty, "Cena:fel_espelho", hides: false);
                    PlaceGate(root, "lagocasas", "espelhos", "espelho", "Passar pelo espelho", glass, new Vector2(44f, 16f), 60f, glass + Vector3.down * 0.6f, Vector2.down, needs: "Cena:fel_espelho");
                    var bare = NewSprite("Bare Mirror", ArtImporter.ImportSingle($"{PlacesArt}/porto/espelho.png", 0.5f, 0f), -19);
                    bare.transform.SetParent(root, false);
                    bare.transform.position = InPlace(place, 2410f, 80f);
                    During(bare.gameObject, "Cena:fel_espelho", string.Empty);
                    During(root.Find("espelho_pano").gameObject, string.Empty, "Cena:fel_espelho");
                }
                PlaceGate(root, "lagocasas", "lago", room, "Sair", door + Vector3.down * (6f / Ppu), new Vector2(50f, 16f), 8f, door + Vector3.up * 0.7f, Vector2.up);
            }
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
