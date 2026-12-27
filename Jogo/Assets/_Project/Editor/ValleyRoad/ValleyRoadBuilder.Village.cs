using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Dialogue;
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

        // distância da porta ao centro do desenho e altura do texto da tecla, em pixels
        static readonly Dictionary<string, float> VillageDoors = new()
        {
            ["biblioteca"] = 0, ["loja"] = 3, ["ferraria"] = 4, ["clinica"] = 1, ["moradia1"] = -26, ["moradia2"] = 28,
        };

        static void AddVillageSpecs()
        {
            void Building(string name, float wall, float height, float window) => Specs[name] = new ObjectSpec
            {
                Art = VillageArt, SortLine = 12, Shadow = new Vector2(8, 8), WindowGlow = true,
                Solids = new[] { new Rect(-wall / 2f, 3, wall, 57), new Rect(VillageDoors[name] - 25, -3, 50, 13) },
                HidesHero = new Rect(-wall / 2f, 64, wall, height - 80),
                Lamp = (new Vector2(window, 54), 0.55f, 2.0f),
            };
            Building("biblioteca", 214, 229, -71);
            Building("loja", 182, 169, -55);
            Building("ferraria", 188, 199, -56);
            Building("clinica", 186, 197, -57);
            Building("moradia1", 168, 189, 50);
            Building("moradia2", 164, 191, -50);

            void Thing(string name, Rect solid, float? prompt = null) =>
                Specs[name] = new ObjectSpec { Art = VillageArt, Solids = new[] { solid }, PromptHeight = prompt };
            Thing("poco", new Rect(-29, 0, 58, 24), 100);
            Thing("banca1", new Rect(-38, 0, 76, 22));
            Thing("banca2", new Rect(-38, 0, 76, 22));
            Thing("banco", new Rect(-23, 0, 46, 12));
            Thing("floreira", new Rect(-15, 0, 30, 10));
            Thing("bigorna", new Rect(-9, 0, 18, 10));
            Thing("caixote", new Rect(-14, 0, 28, 14));
            Specs["calcada"] = new ObjectSpec { Art = VillageArt, HasShadow = false, Order = -90 };
        }

        static void BuildVillage(PlayerController hero, ScreenFader fader)
        {
            var gate = layout.objects.First(o => o.name == "portao");
            var valleyArrival = Marker("Valley Arrival", ToWorld(gate.x, gate.baseY + 30));
            var toVillage = Spot(null, "To Village", ToWorld(gate.x, gate.baseY - 40), new Vector2(110f, 16f));

            var valley = layout;
            layout = LoadLayout(VillageLayoutPath);
            origin = VillageOrigin;
            AddVillageSpecs();
            BuildGround();
            BuildObjects("Village");
            BuildBounds();

            float entrance = 29f * layout.tile;
            var villageArrival = Marker("Village Arrival", ToWorld(entrance, layout.height - 80));
            var toValley = Spot(null, "To Valley", ToWorld(entrance, layout.height - 16), new Vector2(200f, 16f));
            Passage(toVillage, villageArrival, Vector2.up, fader);
            Passage(toValley, valleyArrival, Vector2.down, fader);

            foreach (var o in layout.objects.Where(o => VillageDoors.ContainsKey(o.name)))
                Examine(null, "porta_" + o.name, ToWorld(o.x + VillageDoors[o.name], o.baseY - 4), 34f, 74f, "Bater");

            Villager("Garrick", 0.95f, 1.25f, hero, At(44.6f, 21.9f), At(43.4f, 21.9f), At(41.8f, 21.6f, 4f), At(43.4f, 21.9f), At(44.9f, 21.9f, 7f));
            Villager("Cecilia", 0.95f, 1.25f, hero, At(24.1f, 22.4f), At(24.1f, 22.4f, 6f), At(21.4f, 21.7f, 3f));
            Villager("Dalva", 0.5f, 1.06f, hero, At(26.4f, 26f), At(26.4f, 26f, 8f), At(28.2f, 26.6f, 5f));

            layout = valley;
            origin = Vector2.zero;
        }

        /// <summary>Ponto do mapa em tiles, com a pausa em segundos.</summary>
        static Vector3 At(float column, float row, float wait = 0f) => ToWorld(column * layout.tile, row * layout.tile, wait);

        static void Villager(string name, float speed, float walkCycle, PlayerController hero, params Vector3[] route)
        {
            string sheet = name.ToLowerInvariant();
            BuildNpc(name, $"{Root}/Art/Characters/{name}", sheet, speed, walkCycle, 62f, TextFor(sheet), hero, route);
        }

        static void Passage(GameObject go, Transform destination, Vector2 look, ScreenFader fader)
        {
            var passage = go.AddComponent<MapPassage>();
            SetReferences(passage, ("destination", destination), ("fader", fader));
            var data = new SerializedObject(passage);
            data.FindProperty("arrivalLook").vector2Value = look;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static Sprite Face(string name) => ArtImporter.ImportSingle($"{Root}/Art/Characters/{name}/{name.ToLowerInvariant()}_rosto.png");

        static DialogueData VillageText(string objectName) => objectName switch
        {
            "garrick" => Text("GarrickFirstMeeting", "Garrick", Face("Garrick"),
                new[]
                {
                    "Opa! Cara nova. {nome}, não é? A notícia chegou antes de você.",
                    "Garrick, ferreiro. Se quebrar, eu conserto. Se não quebrar, eu dou um jeito.",
                    "Panela, enxada, dobradiça. Tranca é o que mais sai. O pessoal daqui gosta de porta bem fechada."
                },
                new[] { "O forno está quente. Volte quando tiver alguma coisa para eu bater." }),
            "cecilia" => Text("CeciliaFirstMeeting", "Cecília", Face("Cecilia"),
                new[]
                {
                    "Bem-vind{o|a}! Pode olhar à vontade. Olhar ainda é de graça.",
                    "Cecília. Vendo semente, tecido, sal e conversa. A conversa é o que mais sai.",
                    "Você trouxe uma menina, não trouxe? Que... que bom. Fazia tempo que não chegava criança de fora."
                },
                new[] { "Amanhã a banca tem novidade. Eu digo isso todo dia, e um dia vai ser verdade." }),
            "dalva" => Text("DalvaFirstMeeting", "Dalva", Face("Dalva"),
                new[]
                {
                    "Chegue mais perto. Isso. Você tem o jeito do seu pai.",
                    "Ele corria por esta praça sem olhar para a frente. Derrubou a mesma banca três vezes.",
                    "Eu sou a Dalva. Precisando de chá ou de silêncio, tenho os dois em casa.",
                    "E a sua irmã... não deixe a menina na estrada depois que escurece, sim?"
                },
                new[] { "Sente um pouco. O poço não sai do lugar, e eu também não." }),
            "placa_vila" => Text("SignVillage", "Placa", null,
                new[] { "Sejam todos bem-vindos.", "O nome do vilarejo está coberto por uma camada nova de tinta." },
                new[] { "Sejam todos bem-vindos." }),
            "poco" => Text("VillageWell", "Poço", null,
                new[] { "A água é limpa e gelada. Alguém deixou flores na borda.", "Há nomes riscados na pedra. Alguns foram raspados com cuidado." },
                new[] { "A água é limpa e gelada. As flores são de hoje." }),
            "porta_biblioteca" => Text("DoorLibrary", "Biblioteca", null, new[] { "Há um bilhete na porta: \"Volto já. Não force a fechadura de novo. Eleanor.\"" }, new[] { "O bilhete continua na porta." }),
            "porta_loja" => Text("DoorShop", "Loja", null, new[] { "Fechada. A Cecília está atendendo na banca da praça." }, new[] { "Fechada. A Cecília está atendendo na banca da praça." }),
            "porta_ferraria" => Text("DoorSmithy", "Ferraria", null, new[] { "Está quente até do lado de fora. O Garrick trabalha ao lado, na bigorna." }, new[] { "Está quente até do lado de fora." }),
            "porta_clinica" => Text("DoorClinic", "Clínica", null, new[] { "Há um bilhete na porta: \"Em visita. Se for urgente, grite. Marina.\"" }, new[] { "O bilhete continua na porta." }),
            "porta_moradia1" => Text("DoorHouseWest", "Porta", null, new[] { "Você bate. Os passos lá dentro param." }, new[] { "Ninguém atende." }),
            "porta_moradia2" => Text("DoorHouseEast", "Porta", null, new[] { "Você bate. Uma voz pergunta: \"Já escureceu?\"", "Você responde que não. Ninguém diz mais nada." }, new[] { "Ninguém atende." }),
            _ => null
        };
    }
}
