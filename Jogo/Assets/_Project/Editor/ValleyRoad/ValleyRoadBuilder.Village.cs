using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Player;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>Vilarejo, depois do portão. Área separada na mesma cena, como o interior da casa.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string VillageArt = Root + "/Art/Environments/Village";
        const string VillageLayoutPath = Root + "/Editor/ValleyRoad/village_layout.json";
        static readonly Vector2 VillageOrigin = new(0f, 100f);

        static void AddVillageSpecs()
        {
            foreach (var b in layout.buildings)
                Specs[b.name] = new ObjectSpec
                {
                    Art = VillageArt, SortLine = 12, Shadow = new Vector2(8, 8), WindowGlow = true,
                    Solids = new[] { new Rect(-b.wall / 2f, 3, b.wall, 57), new Rect(b.door - 25, -3, 50, 13) },
                    HidesHero = new Rect(-b.wall / 2f, 64, b.wall, b.height - 80),
                    Lamp = b.hasWindow ? (new Vector2(b.window, 54), 0.55f, 2.0f) : null,
                };

            void Thing(string name, Rect solid, float? prompt = null) =>
                Specs[name] = new ObjectSpec { Art = VillageArt, Solids = new[] { solid }, PromptHeight = prompt };
            Thing("poco", new Rect(-31, 0, 62, 26), 106);
            Thing("banca1", new Rect(-45, 0, 90, 24));
            Thing("banca2", new Rect(-45, 0, 90, 24));
            Thing("banco", new Rect(-23, 0, 46, 12));
            Thing("floreira", new Rect(-15, 0, 30, 10));
            Thing("bigorna", new Rect(-9, 0, 18, 10));
            // pedras dos dois lados, e a boca também: entra-se pela porta, com a tecla. Atrás, só do meio do monte para cima
            Specs["gruta"] = new ObjectSpec { Art = VillageArt, SortLine = 10, Shadow = new Vector2(6, 6), Solids = new[] { new Rect(-72, 0, 50, 34), new Rect(-22, 1, 42, 50), new Rect(20, 0, 53, 34), new Rect(-66, 34, 132, 18) }, HidesHero = new Rect(-60, 56, 118, 44) };
            Thing("caixote", new Rect(-14, 0, 28, 14));
            Thing("toras", new Rect(-36, 0, 72, 18));
            Thing("feno", new Rect(-25, 0, 50, 18));
            Thing("carroca", new Rect(-36, 0, 60, 14));
            Thing("varal", new Rect(-52, 0, 104, 8), 74);
            Specs["varal"].Frames = 8;
            Specs["varal"].Sways = true;
            Thing("balanco", new Rect(-21, 0, 30, 12), 62);
            Specs["balanco"].Frames = 16;
            Specs["balanco"].HidesHero = new Rect(-60, 18, 120, 126);
            Specs["balanco"].Shadow = new Vector2(8, 3);
            Thing("quadro", new Rect(-30, 0, 60, 10), 78);
            Thing("espantalho", new Rect(-6, 0, 12, 8), 90);
            Specs["espantalho"].Frames = 8;
            Specs["espantalho"].Sways = true;

            void Ground(string name, int order, params Rect[] solids) =>
                Specs[name] = new ObjectSpec { Art = VillageArt, HasShadow = false, Order = order, Solids = solids };
            Ground("calcada", -90);
            Ground("plantio1", -85, new Rect(-64, 4, 128, 70));
            Ground("plantio2", -85, new Rect(-64, 4, 128, 70));
            Ground("ponte", -86);
        }

        /// <summary>Partes animadas: pás do moinho e fumaça das chaminés.</summary>
        static void AddVillageDetails(GameObject root, string name, float sortLine)
        {
            void Part(string art, int count, float framesPerSecond, Vector2 pixels, int order)
            {
                var frames = Enumerable.Range(0, count).Select(i => ArtImporter.ImportSingle($"{VillageArt}/{art}_{i}.png")).ToArray();
                var part = NewSprite(art, frames[0], order);
                part.transform.SetParent(root.transform, false);
                part.transform.localPosition = new Vector3(pixels.x, pixels.y - sortLine) / Ppu;
                Animate(part.gameObject, frames, framesPerSecond);
            }
            var building = layout.buildings?.FirstOrDefault(b => b.name == name);
            if (building == null) return;
            if (name == "moinho") Part("pas", 12, 14f, new Vector2(0f, building.height - 66f), 1);
            if (building.hasSmoke) Part("fumaca", 16, 9f, new Vector2(building.smokeX + 4f, building.smokeY + 24f), 2);
        }

        /// <summary>Rio e lago: desenhos grandes, todos no mesmo passo, e caixas que impedem de entrar na água.</summary>
        static void BuildWater(string art = VillageArt, Transform root = null)
        {
            var parent = new GameObject("Water");
            parent.transform.SetParent(root, false);
            foreach (var w in layout.water)
            {
                var frames = Enumerable.Range(0, w.frames).Select(i => ArtImporter.ImportSingle($"{art}/{w.art}_{i}.png")).ToArray();
                var part = NewSprite(w.art, frames[0], -88);
                part.transform.SetParent(parent.transform, false);
                part.transform.position = ToWorld(w.x + frames[0].pivot.x, w.y + frames[0].rect.height - frames[0].pivot.y);
                Animate(part.gameObject, frames, frames.Length < 8 ? 2.6f : 7f, 0f); // o lago é parado, e tem menos quadros
            }
            foreach (var b in layout.waterSolids)
            {
                var box = parent.AddComponent<BoxCollider2D>();
                box.size = new Vector2(b.width, b.height) / Ppu;
                box.offset = ToWorld(b.x + b.width / 2f, b.y + b.height / 2f);
            }
        }

        /// <param name="wave">Atraso por unidade na horizontal, como vento. Zero: todos juntos. Negativo: cada um no seu tempo.</param>
        static void Animate(GameObject go, Sprite[] frames, float framesPerSecond, float wave = -1f)
        {
            var data = new SerializedObject(go.AddComponent<SpriteLoop>());
            SetArray(data.FindProperty("frames"), frames.ToArray<Object>());
            data.FindProperty("framesPerSecond").floatValue = framesPerSecond;
            data.FindProperty("wave").floatValue = wave;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static Critter[] Chickens(PlayerController hero, GameTime time, params (float column, float row, int kind)[] places)
        {
            var parent = new GameObject("Chickens").transform;
            var all = new List<Critter>();
            foreach (var (column, row, kind) in places)
            {
                var frames = Enumerable.Range(0, 3).Select(i => ArtImporter.ImportSingle($"{VillageArt}/galinhas_{kind}_{i}.png", 0.5f, 1f)).ToArray();
                var chicken = NewSprite("Chicken", frames[0], 0);
                chicken.transform.SetParent(parent, false);
                chicken.transform.position = At(column, row);
                var critter = chicken.gameObject.AddComponent<Critter>();
                all.Add(critter);
                SetReferences(critter, ("player", hero.transform), ("time", time));
                var data = new SerializedObject(critter);
                SetArray(data.FindProperty("frames"), frames.ToArray<Object>());
                data.ApplyModifiedPropertiesWithoutUndo();
            }
            return all.ToArray();
        }

        static void BuildVillage(PlayerController hero, GameTime time, ScreenFader fader)
        {
            var gate = layout.objects.First(o => o.name == "portao");
            var valleyArrival = Marker("Valley Arrival", ToWorld(gate.x, gate.baseY + 30));
            var toVillage = Spot(null, "To Village", ToWorld(gate.x, gate.baseY - 40), new Vector2(110f, 16f));

            var valley = layout;
            layout = LoadLayout(VillageLayoutPath);
            origin = VillageOrigin;
            AddVillageSpecs();
            BuildGround();
            BuildWater();
            BuildObjects("Village");
            BuildBounds();

            float entrance = 42f * layout.tile;
            var villageArrival = Marker("Village Arrival", ToWorld(entrance, layout.height - 80));
            var toValley = Spot(null, "To Valley", ToWorld(entrance, layout.height - 16), new Vector2(200f, 16f));
            Passage(toVillage, villageArrival, Vector2.up, fader);
            Passage(toValley, valleyArrival, Vector2.down, fader);

            foreach (var b in layout.buildings)
            {
                if (RoomPlaces.ContainsKey(b.name)) continue;
                var o = layout.objects.First(x => x.name == b.name);
                Examine(null, "porta_" + b.name, ToWorld(o.x + b.door, o.baseY - 4), 34f, 74f, b.name is "celeiro" or "moinho" ? "Examinar" : "Bater");
            }

            BuildRooms(hero, time, fader);
            BuildCaves(hero, time, fader);
            BuildVillagers(hero, time);
            Chickens(hero, time, (14.4f, 38f, 0), (13.4f, 38.6f, 1));
            // as do Bento somem e voltam com a história
            BuildHenHouse(hero, time);

            layout = valley;
            origin = Vector2.zero;
        }

        /// <summary>Ponto do mapa em tiles, com a pausa em segundos.</summary>
        static Vector3 At(float column, float row, float wait = 0f) => ToWorld(column * layout.tile, row * layout.tile, wait);

        static void Passage(GameObject go, Transform destination, Vector2 look, ScreenFader fader)
        {
            var passage = go.AddComponent<MapPassage>();
            SetReferences(passage, ("destination", destination), ("fader", fader));
            var data = new SerializedObject(passage);
            data.FindProperty("arrivalLook").vector2Value = look;
            data.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
