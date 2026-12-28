using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.Shop;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>Moradores do vilarejo: ruas por onde andam, casa e horários. As crianças só saem de dia, perto de alguém da família.</summary>
    public static partial class ValleyRoadBuilder
    {
        // pontos das ruas, em tiles
        static readonly Dictionary<string, (float x, float y)> RoadPoints = new()
        {
            ["S"] = (42f, 40.7f), ["W"] = (37.4f, 37.2f), ["E"] = (46.6f, 37.2f), ["N"] = (42.1f, 33.4f),
            ["w1"] = (34f, 35.4f), ["b1"] = (41.4f, 43.4f), ["b2"] = (36.4f, 44.5f), ["balanco"] = (34.4f, 43.2f), ["banco"] = (46.4f, 40.2f), ["loja"] = (30.3f, 35.3f), ["w2"] = (22.2f, 35.4f), ["moradia1"] = (20.4f, 35.2f), ["w3"] = (15f, 35.4f), ["carpintaria"] = (10.6f, 35.2f), ["lago"] = (22.1f, 37.8f), ["lago2"] = (18.3f, 39.2f),
            ["e1"] = (50f, 35.4f), ["ferraria"] = (54.7f, 35.6f), ["e2"] = (60f, 35.8f), ["chale"] = (65.85f, 35.4f), ["e3"] = (72.3f, 35.4f), ["celeiro"] = (74.6f, 35f), ["campo"] = (72.4f, 38.4f), ["campo2"] = (72.4f, 44.4f),
            ["n1"] = (42.1f, 29.4f), ["nw1"] = (37.2f, 28.4f), ["nw2"] = (35.3f, 26.2f), ["sobrado"] = (30.6f, 25.6f), ["cabana"] = (22f, 25.7f), ["casa_pedra"] = (11.4f, 25.5f),
            ["ne1"] = (47f, 28.3f), ["ne2"] = (48.8f, 26.4f), ["estalagem"] = (55.2f, 25.7f), ["casa_l"] = (67f, 25.6f),
            ["s1"] = (42f, 47.4f), ["clinica"] = (28.2f, 47.5f), ["chale_alto"] = (16.9f, 47.3f), ["sw1"] = (12f, 47.4f), ["sw2"] = (9.6f, 46.2f), ["moinho"] = (8.7f, 44.2f), ["moradia2"] = (56.7f, 47.6f), ["chale2"] = (66.75f, 47.3f), ["portao"] = (42f, 51.4f), ["t1"] = (35.7f, 22f), ["t2"] = (35.6f, 18f), ["ponte"] = (36f, 15f),
        };

        static readonly string[] Streets =
        {
            "S W N E S", "W w1 loja w2 moradia1 w3 carpintaria", "w2 lago lago2", "E e1 ferraria e2 chale e3 celeiro", "e3 campo campo2",
            "N n1 nw1 nw2 sobrado cabana casa_pedra", "S b1 b2 balanco", "S banco", "n1 ne1 ne2 estalagem casa_l", "S s1 clinica chale_alto sw1 sw2 moinho", "s1 moradia2 chale2", "s1 portao", "nw2 t1 t2 ponte",
        };

        static void BuildVillagers(PlayerController hero, GameTime time)
        {
            var roads = BuildRoads();

            void Resident(string name, float speed, params RoutineBlock[] blocks)
            {
                string sheet = name.ToLowerInvariant();
                var first = blocks[0].stops[0];
                bool slow = name is "Dalva" or "Maelis" or "Edith", child = name is "Clara" or "Miguel" or "Wren" or "Tomas";
                var npc = BuildNpc(name, $"{Root}/Art/Characters/{name}", sheet, speed, slow ? 1.06f : child ? 0.95f : 1.25f, child ? 50f : 62f, TextFor(sheet), hero, new Vector3(first.position.x, first.position.y, first.wait));
                SetReferences(npc, ("roads", roads), ("time", time));
                SetRoutine(npc, blocks);
                SetErrands(npc, name);
                AddExpression(npc, name, hero, time);
                if (name == "Garrick") AddForge(npc.gameObject);
                if (name == "Cecilia") SetReferences(npc.gameObject.AddComponent<ShopKeeper>(), ("shop", CeciliaShop()), ("window", UnityEngine.Object.FindFirstObjectByType<ShopWindow>()));
            }
            // dentro de uma sala: coluna e linha em pixels da sala. No almoço, atrás da mesa: ela esconde as pernas, e eles parecem sentados
            RoutineBlock Inside(float hour, string house, bool works, params (float x, float y, float wait)[] points) => new()
            {
                fromHour = hour, throughDoor = true, door = DoorOf(house), works = works,
                stops = points.Select(p => new PatrolStop { position = PointIn(house, p.x, p.y), wait = p.wait }).ToArray(),
            };
            RoutineBlock Home(float hour, string house) => new() { fromHour = hour, indoors = true, stops = new[] { new PatrolStop { position = DoorOf(house) } } };

            BuildFamilies(Resident, Home, (hour, house, works, points) => Inside(hour, house, works, points));
            Resident("Garrick", 1f, Work(7f, (58.1f, 35.3f, 9), (55.4f, 35.8f, 3)), Inside(12f, "estalagem", false, (134f, 184f, 60)), Work(13.5f, (58.1f, 35.3f, 9), (55.4f, 35.8f, 3)), Inside(18.5f, "estalagem", false, (134f, 184f, 60)), Home(21.5f, "ferraria"));
            Resident("Rowan", 1.15f, Work(8.5f, (18.9f, 39.2f, 9), (17.7f, 39.3f, 5)), Work(13f, (33.2f, 43.2f, 8), (35.4f, 43.3f, 6)), Work(17f, (43.6f, 39.2f, 9)), Home(19.5f, "ferraria"));
            Resident("Cecilia", 1f, Work(7.5f, (37.1f, 36.4f, 7), (34.6f, 35.9f, 3)), Out(18f, (40.4f, 39f, 8)), Home(19f, "loja"));
            Resident("Dalva", 0.7f, Work(8f, (39.4f, 40f, 8), (40.9f, 40.6f, 5)), Home(12f, "moradia2"), Work(14.5f, (39.4f, 40f, 8), (40.9f, 40.6f, 5)), Home(18f, "moradia2"));
            Resident("Livia", 1.15f, Out(8f, (44.2f, 32.6f, 7)), Work(11f, (43.8f, 29.4f, 6), (45.4f, 28.9f, 4)), Work(15f, (29.8f, 47.7f, 6), (31.4f, 47.5f, 4)), Home(18.5f, "moradia2"));
            Resident("Marina", 1.1f, Work(7f, (28.2f, 47.6f, 6), (26.4f, 47.7f, 4)), Work(10f, (17.8f, 47.4f, 8)), Work(14f, (46.9f, 36.4f, 6), (48.9f, 35.9f, 4)), Out(17f, (28.2f, 47.6f, 6)), Home(19f, "clinica"));
            Resident("Thorne", 1f, Work(7f, (8.9f, 35.2f, 8), (13.6f, 35.6f, 3)), Inside(12.5f, "estalagem", false, (107f, 183f, 60)), Work(14.5f, (8.9f, 35.2f, 8), (13.6f, 35.6f, 3)), Inside(18.8f, "estalagem", false, (107f, 183f, 60)), Home(21.3f, "carpintaria"));
            Resident("Bento", 1f, Work(6.5f, (72.4f, 43.8f, 6), (72.4f, 38.6f, 4)), Out(12f, (74f, 35.2f, 9)), Work(14f, (72.4f, 43.8f, 6), (72.4f, 38.6f, 4)), Home(18f, "chale"));
            Resident("Sebastiao", 0.7f, Work(8f, (46.6f, 39.72f, 14), (45.1f, 40.2f, 5)), Home(17.5f, "chale"));
            Resident("Caio", 1.25f, Out(8f, (70.6f, 35.6f, 4), (73f, 36.4f, 5)), Work(11f, (20.6f, 37.5f, 8), (22.4f, 37.7f, 4)), Work(15f, (42.8f, 50.4f, 7), (41.2f, 48.4f, 4)), Home(18.5f, "chale"));
            Resident("Eleanor", 1f, Work(8f, (40.4f, 29.2f, 7), (42.9f, 29.6f, 5)), Inside(9f, "biblioteca", true, (210f, 204f, 11), (300f, 200f, 0), (318f, 148f, 6), (300f, 200f, 0)), Out(17f, (42.9f, 29.6f, 9)), Home(18f, "biblioteca"));
            Resident("Ambrose", 0.65f, Work(9f, (52.6f, 26.2f, 10), (50.6f, 26.4f, 6)), Work(16f, (45.4f, 32.6f, 15)), Home(20.5f, "sobrado"));
            Resident("Edith", 0.7f, Work(8.5f, (31.8f, 25.9f, 9), (33.6f, 26f, 5)), Work(13f, (24.2f, 26f, 9)), Home(17f, "sobrado"));
            Resident("Orvell", 1f, Work(6.5f, (23.5f, 37.8f, 7), (21.8f, 37.6f, 4)), Work(11f, (20f, 25.9f, 8), (22.6f, 25.9f, 4)), Work(15f, (9.4f, 45.4f, 7), (10.4f, 46.8f, 4)), Home(19f, "cabana"));
            Resident("Davi", 1.25f, Work(7f, (41.2f, 51.2f, 7), (42.6f, 48.8f, 4)), Inside(12f, "estalagem", false, (366f, 194f, 60)), Work(16f, (43.2f, 32.8f, 9)), Inside(19f, "estalagem", false, (366f, 194f, 60)), Home(21.6f, "chale_alto"));
            Resident("Vessa", 1.1f, Work(9f, (48.4f, 36f, 6), (46.2f, 36.5f, 5)), Work(13f, (40.6f, 38.6f, 7), (43f, 39f, 5)), Work(17f, (59.8f, 26f, 8), (61.8f, 26f, 6)), Home(22f, "estalagem"));
            Resident("Maelis", 0.7f, Work(8f, (65.4f, 47.6f, 7), (67.2f, 47.6f, 5)), Out(11f, (38.6f, 37.4f, 8)), Work(14f, (65.4f, 47.6f, 7), (67.2f, 47.6f, 5)), Home(18f, "chale2"));
            Resident("Nyra", 1.25f, Work(8f, (13.2f, 47.2f, 5), (14.8f, 47.6f, 5)), Work(13f, (41f, 50.6f, 8), (41f, 48.2f, 3)), Work(16f, (41f, 41.2f, 6), (43f, 41.4f, 6)), Home(19f, "chale2"));
        }

        static void BuildFamilies(Action<string, float, RoutineBlock[]> add, Func<float, string, RoutineBlock> home, Func<float, string, bool, (float, float, float)[], RoutineBlock> inside)
        {
            void Add(string name, float speed, params RoutineBlock[] blocks) => add(name, speed, blocks);

            // família do Garrick e do Rowan
            Add("Hazel", 1f, Work(8f, (53f, 36.4f, 9), (51.4f, 36.2f, 4)), home(12f, "ferraria"), Work(14f, (51f, 36.3f, 9), (53f, 36.4f, 4)), home(18f, "ferraria"));
            // família do Bento, do Sebastião e do Caio
            Add("Rosa", 1f, Work(8f, (64f, 36.1f, 8), (66.4f, 36.1f, 4)), home(11.5f, "chale"), Work(14.5f, (66.4f, 36.1f, 7), (64f, 36.1f, 5)), home(17.5f, "chale"));
            Add("Teresa", 1.05f, Work(8.5f, (62.2f, 36.2f, 9), (60.4f, 36.4f, 3)), home(13f, "chale"), Work(15f, (43.8f, 38.6f, 8), (41.8f, 41.6f, 4)), home(18f, "chale"));
            Add("Tomas", 1.2f, Work(8.5f, (71.2f, 36.6f, 8), (73.6f, 36.6f, 4)), home(12f, "chale"), Work(14.5f, (73.6f, 36.6f, 6), (71.2f, 36.6f, 6)), home(17f, "chale"));
            // família da Marina
            Add("Otavio", 1f, Work(7f, (33f, 12.35f, 16)), Out(17f, (30.4f, 47.7f, 8)), home(18.5f, "clinica"));
            Add("Clara", 1.3f, Work(8.5f, (25.2f, 47.6f, 7), (23.6f, 47.5f, 4)), home(12f, "clinica"), Work(14f, (45f, 36.7f, 6), (45.2f, 38.2f, 5)), home(17f, "clinica"));
            Add("Miguel", 1.4f, Work(8.5f, (30.2f, 47.6f, 9), (31.8f, 47.6f, 3)), home(12f, "clinica"), Work(14f, (43.6f, 40.9f, 8), (45f, 38.8f, 3)), home(17f, "clinica"));
            // família da Eleanor
            Add("Wren", 1.15f, Work(8f, (38.8f, 28.7f, 8)), inside(9.5f, "biblioteca", true, new[] { (392f, 246f, 14f), (330f, 262f, 4f) }), home(16.5f, "biblioteca"));
            // família da Maelis e da Nyra
            Add("Ysla", 1f, Work(7f, (9.6f, 45.6f, 9), (10.8f, 46.8f, 4)), home(12f, "chale2"), Work(16f, (64.2f, 47.6f, 8), (62.6f, 47.6f, 4)), home(18.5f, "chale2"));
            Add("Naevra", 0.65f, Work(9f, (46.6f, 28.6f, 10), (45f, 29.2f, 5)), home(12f, "moradia1"), Work(15f, (41.8f, 41.9f, 9), (40.4f, 41.7f, 4)), home(17f, "moradia1"));
        }

        // aonde se vai no meio do dia: ponto, para onde olha e quanto fica
        static readonly Dictionary<string, (float x, float y, Vector2 look, float stay)> ErrandSpots = new()
        {
            ["poco"] = (42.4f, 38.6f, Vector2.up, 11f), ["poco2"] = (41f, 38.7f, Vector2.up, 9f), ["quadro"] = (44.9f, 32.9f, Vector2.up, 10f), ["feira"] = (38.6f, 36.7f, Vector2.left, 12f),
            ["feira2"] = (47.4f, 36.4f, Vector2.up, 12f), ["lago"] = (22.4f, 37.7f, Vector2.down, 15f), ["portao"] = (41.2f, 48.4f, Vector2.down, 8f),
        };

        // o que cada um tem para resolver. Nome de construção é entrar nela. As crianças só vão até a porta de casa
        static readonly Dictionary<string, string> Errands = new()
        {
            ["Garrick"] = "carpintaria loja poco", ["Rowan"] = "loja quadro poco2", ["Cecilia"] = "estalagem poco quadro", ["Dalva"] = "loja feira2 poco2", ["Livia"] = "biblioteca feira lago",
            ["Marina"] = "loja clinica feira", ["Thorne"] = "ferraria loja lago", ["Bento"] = "chale ferraria feira2", ["Sebastiao"] = "poco feira quadro", ["Caio"] = "ferraria lago poco",
            ["Eleanor"] = "loja quadro poco2", ["Ambrose"] = "biblioteca quadro", ["Edith"] = "sobrado biblioteca feira", ["Orvell"] = "loja cabana lago", ["Davi"] = "quadro loja portao",
            ["Vessa"] = "loja feira poco", ["Maelis"] = "chale2 loja feira2", ["Nyra"] = "portao poco2 chale2", ["Hazel"] = "ferraria loja feira2", ["Rosa"] = "chale feira2 ferraria",
            ["Teresa"] = "chale ferraria poco", ["Tomas"] = "chale", ["Clara"] = "clinica", ["Miguel"] = "clinica", ["Wren"] = "biblioteca", ["Ysla"] = "chale2 loja", ["Naevra"] = "moradia1 biblioteca feira",
            ["Otavio"] = "",
        };

        static void SetErrands(NpcController npc, string name)
        {
            if (!Errands.TryGetValue(name, out var list)) throw new ArgumentException($"{name} não tem o que fazer: falta em Errands");
            var data = new SerializedObject(npc);
            var array = data.FindProperty("errands");
            var places = list.Split(' ', StringSplitOptions.RemoveEmptyEntries);
            array.arraySize = places.Length;
            for (int i = 0; i < places.Length; i++)
            {
                bool spot = ErrandSpots.TryGetValue(places[i], out var place);
                var item = array.GetArrayElementAtIndex(i);
                item.FindPropertyRelative("position").vector2Value = spot ? At(place.x, place.y) : DoorOf(places[i]);
                item.FindPropertyRelative("look").vector2Value = spot ? place.look : Vector2.up;
                item.FindPropertyRelative("stay").floatValue = spot ? place.stay : 14f;
                item.FindPropertyRelative("enters").boolValue = !spot;
            }
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static RoadMap BuildRoads()
        {
            var names = RoadPoints.Keys.ToList();
            var nodes = names.Select(n => (Vector2)At(RoadPoints[n].x, RoadPoints[n].y)).ToList();
            var links = new List<Vector2Int>();
            foreach (var street in Streets)
            {
                var stretch = street.Split(' ').Select(n => names.IndexOf(n)).ToArray();
                for (int i = 1; i < stretch.Length; i++) links.Add(new Vector2Int(stretch[i - 1], stretch[i]));
            }
            foreach (var building in layout.buildings)       // da rua até cada porta
            {
                string street = building.name == "biblioteca" ? "n1" : building.name;
                nodes.Add(DoorOf(building.name));
                links.Add(new Vector2Int(names.IndexOf(street), nodes.Count - 1));
            }

            var roads = new GameObject("Roads").AddComponent<RoadMap>();
            var data = new SerializedObject(roads);
            var nodeArray = data.FindProperty("nodes");
            nodeArray.arraySize = nodes.Count;
            for (int i = 0; i < nodes.Count; i++) nodeArray.GetArrayElementAtIndex(i).vector2Value = nodes[i];
            var linkArray = data.FindProperty("links");
            linkArray.arraySize = links.Count;
            for (int i = 0; i < links.Count; i++) linkArray.GetArrayElementAtIndex(i).vector2IntValue = links[i];
            data.ApplyModifiedPropertiesWithoutUndo();
            return roads;
        }

        /// <summary>Logo à frente do degrau.</summary>
        static Vector2 DoorOf(string building)
        {
            var place = layout.objects.First(o => o.name == building);
            return ToWorld(place.x + layout.buildings.First(b => b.name == building).door, place.baseY + 9);
        }

        /// <summary>Como Out, mas fazendo o seu gesto no primeiro ponto.</summary>
        static RoutineBlock Work(float hour, params (float x, float y, float wait)[] points)
        {
            var block = Out(hour, points);
            block.works = true;
            return block;
        }

        /// <summary>Na rua a partir de uma hora: coluna, linha e pausa em segundos de cada ponto.</summary>
        static RoutineBlock Out(float hour, params (float x, float y, float wait)[] points) => new()
        {
            fromHour = hour,
            stops = points.Select(p => new PatrolStop { position = At(p.x, p.y), wait = p.wait }).ToArray(),
        };

        static void SetRoutine(NpcController npc, RoutineBlock[] blocks)
        {
            var data = new SerializedObject(npc);
            var array = data.FindProperty("routine");
            array.arraySize = blocks.Length;
            for (int i = 0; i < blocks.Length; i++)
            {
                var item = array.GetArrayElementAtIndex(i);
                item.FindPropertyRelative("fromHour").floatValue = blocks[i].fromHour;
                item.FindPropertyRelative("indoors").boolValue = blocks[i].indoors;
                item.FindPropertyRelative("works").boolValue = blocks[i].works;
                item.FindPropertyRelative("throughDoor").boolValue = blocks[i].throughDoor;
                item.FindPropertyRelative("door").vector2Value = blocks[i].door;
                var stops = item.FindPropertyRelative("stops");
                stops.arraySize = blocks[i].stops.Length;
                for (int k = 0; k < blocks[i].stops.Length; k++)
                {
                    var stop = stops.GetArrayElementAtIndex(k);
                    stop.FindPropertyRelative("position").vector2Value = blocks[i].stops[k].position;
                    stop.FindPropertyRelative("wait").floatValue = blocks[i].stops[k].wait;
                }
            }
            data.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
