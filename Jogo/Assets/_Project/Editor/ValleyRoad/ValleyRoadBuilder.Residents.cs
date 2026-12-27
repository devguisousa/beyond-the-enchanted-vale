using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>Moradores do vilarejo: ruas por onde andam, casa, horários e falas. As crianças não saem de casa.</summary>
    public static partial class ValleyRoadBuilder
    {
        // pontos das ruas, em tiles
        static readonly Dictionary<string, (float x, float y)> RoadPoints = new()
        {
            ["S"] = (42f, 40.7f), ["W"] = (37.4f, 37.2f), ["E"] = (46.6f, 37.2f), ["N"] = (42.1f, 33.4f),
            ["w1"] = (34f, 35.4f), ["b1"] = (41.4f, 43.4f), ["b2"] = (36.4f, 44.5f), ["balanco"] = (34.4f, 43.2f), ["banco"] = (46.4f, 40.2f), ["loja"] = (30.3f, 35.3f), ["w2"] = (22.2f, 35.4f), ["moradia1"] = (20.4f, 35.2f), ["w3"] = (15f, 35.4f), ["carpintaria"] = (10.6f, 35.2f), ["lago"] = (22.2f, 38.3f), ["lago2"] = (18.3f, 39.2f),
            ["e1"] = (50f, 35.4f), ["ferraria"] = (54.7f, 35.6f), ["e2"] = (60f, 35.8f), ["chale"] = (65.85f, 35.4f), ["e3"] = (72.3f, 35.4f), ["celeiro"] = (74.6f, 35f), ["campo"] = (72.4f, 38.4f), ["campo2"] = (72.4f, 44.4f),
            ["n1"] = (42.1f, 29.4f), ["nw1"] = (37.2f, 28.4f), ["nw2"] = (35.3f, 26.2f), ["sobrado"] = (30.6f, 25.6f), ["cabana"] = (22f, 25.7f), ["casa_pedra"] = (11.4f, 25.5f),
            ["ne1"] = (47f, 28.3f), ["ne2"] = (48.8f, 26.4f), ["estalagem"] = (55.2f, 25.7f), ["casa_l"] = (67f, 25.6f),
            ["s1"] = (42f, 47.4f), ["clinica"] = (28.2f, 47.5f), ["chale_alto"] = (16.9f, 47.3f), ["sw1"] = (12f, 47.4f), ["sw2"] = (9.6f, 46.2f), ["moinho"] = (8.7f, 44.2f), ["moradia2"] = (56.7f, 47.6f), ["chale2"] = (66.75f, 47.3f), ["portao"] = (42f, 51.4f),
        };

        static readonly string[] Streets =
        {
            "S W N E S", "W w1 loja w2 moradia1 w3 carpintaria", "w2 lago lago2", "E e1 ferraria e2 chale e3 celeiro", "e3 campo campo2",
            "N n1 nw1 nw2 sobrado cabana casa_pedra", "S b1 b2 balanco", "S banco", "n1 ne1 ne2 estalagem casa_l", "S s1 clinica chale_alto sw1 sw2 moinho", "s1 moradia2 chale2", "s1 portao",
        };

        static void BuildVillagers(PlayerController hero, GameTime time)
        {
            var roads = BuildRoads();

            void Resident(string name, float speed, params RoutineBlock[] blocks)
            {
                string sheet = name.ToLowerInvariant();
                var first = blocks[0].stops[0];
                bool slow = name is "Dalva" or "Maelis" or "Edith";
                var npc = BuildNpc(name, $"{Root}/Art/Characters/{name}", sheet, speed, slow ? 1.06f : 1.25f, 62f, TextFor(sheet), hero, new Vector3(first.position.x, first.position.y, first.wait));
                SetReferences(npc, ("roads", roads), ("time", time));
                SetRoutine(npc, blocks);
            }
            RoutineBlock Home(float hour, string house) => new() { fromHour = hour, indoors = true, stops = new[] { new PatrolStop { position = DoorOf(house) } } };

            Resident("Garrick", 1f, Out(7f, (57.6f, 35.9f, 7), (55.4f, 35.8f, 4)), Out(12f, (56.8f, 25.9f, 9)), Out(13.5f, (57.6f, 35.9f, 7), (55.4f, 35.8f, 4)), Home(18.5f, "ferraria"));
            Resident("Rowan", 1.15f, Out(8.5f, (18.9f, 39.2f, 9), (17.7f, 39.3f, 5)), Out(13f, (33.2f, 43.2f, 8), (35.4f, 43.3f, 6)), Out(17f, (43.6f, 39.2f, 9)), Home(19.5f, "ferraria"));
            Resident("Cecilia", 1f, Out(7.5f, (37.1f, 36.4f, 7), (34.6f, 35.9f, 3)), Out(18f, (40.4f, 39f, 8)), Home(19f, "loja"));
            Resident("Dalva", 0.7f, Out(8f, (39.4f, 40f, 8), (40.9f, 40.6f, 5)), Home(12f, "moradia2"), Out(14.5f, (39.4f, 40f, 8), (40.9f, 40.6f, 5)), Home(18f, "moradia2"));
            Resident("Livia", 1.15f, Out(8f, (44.2f, 32.6f, 7)), Out(11f, (43.8f, 29.4f, 6), (45.4f, 28.9f, 4)), Out(15f, (29.8f, 47.7f, 6), (31.4f, 47.5f, 4)), Home(18.5f, "moradia2"));
            Resident("Marina", 1.1f, Out(7f, (28.2f, 47.6f, 6), (26.4f, 47.7f, 4)), Out(10f, (17.8f, 47.4f, 8)), Out(14f, (46.9f, 36.4f, 6), (48.9f, 35.9f, 4)), Out(17f, (28.2f, 47.6f, 6)), Home(19f, "clinica"));
            Resident("Thorne", 1f, Out(7f, (8.9f, 35.2f, 8), (13.6f, 35.6f, 3)), Out(12.5f, (58.4f, 25.9f, 9)), Out(14.5f, (8.9f, 35.2f, 8), (13.6f, 35.6f, 3)), Home(19f, "carpintaria"));
            Resident("Bento", 1f, Out(6.5f, (72.4f, 43.8f, 6), (72.4f, 38.6f, 4)), Out(12f, (74f, 35.2f, 9)), Out(14f, (72.4f, 43.8f, 6), (72.4f, 38.6f, 4)), Home(18f, "chale"));
            Resident("Sebastiao", 0.7f, Out(8f, (46.6f, 40f, 12), (45f, 40.2f, 5)), Home(17.5f, "chale"));
            Resident("Caio", 1.25f, Out(8f, (70.6f, 35.6f, 4), (73f, 36.4f, 5)), Out(11f, (22.4f, 38.2f, 8), (20.4f, 38.8f, 4)), Out(15f, (42.8f, 50.4f, 7), (41.2f, 48.4f, 4)), Home(18.5f, "chale"));
            Resident("Eleanor", 1f, Out(8f, (40.4f, 29.2f, 7), (42.9f, 29.6f, 5)), Home(18f, "biblioteca"));
            Resident("Ambrose", 0.65f, Out(9f, (52.6f, 26.2f, 10), (50.6f, 26.4f, 6)), Out(16f, (45.4f, 32.6f, 15)), Home(20.5f, "sobrado"));
            Resident("Edith", 0.7f, Out(8.5f, (31.8f, 25.9f, 9), (33.6f, 26f, 5)), Out(13f, (24.2f, 26f, 9)), Home(17f, "sobrado"));
            Resident("Orvell", 1f, Out(6.5f, (19.6f, 38.9f, 6), (22.2f, 38.3f, 5)), Out(11f, (20f, 25.9f, 8), (22.6f, 25.9f, 4)), Out(15f, (9.4f, 45.4f, 7), (10.4f, 46.8f, 4)), Home(19f, "cabana"));
            Resident("Davi", 1.25f, Out(7f, (41.2f, 51.2f, 7), (42.6f, 48.8f, 4)), Out(12f, (54f, 26f, 8)), Out(16f, (43.2f, 32.8f, 9)), Home(19f, "chale_alto"));
            Resident("Vessa", 1.1f, Out(9f, (48.4f, 36f, 6), (46.2f, 36.5f, 5)), Out(13f, (40.6f, 38.6f, 7), (43f, 39f, 5)), Out(17f, (59.8f, 26f, 8), (61.8f, 26f, 6)), Home(22f, "estalagem"));
            Resident("Maelis", 0.7f, Out(8f, (65.4f, 47.6f, 7), (67.2f, 47.6f, 5)), Out(11f, (38.6f, 37.4f, 8)), Out(14f, (65.4f, 47.6f, 7), (67.2f, 47.6f, 5)), Home(18f, "chale2"));
            Resident("Nyra", 1.25f, Out(8f, (10.8f, 47f, 5), (12.6f, 47.6f, 5)), Out(13f, (41f, 50.6f, 8), (41f, 48.2f, 3)), Out(16f, (41f, 41.2f, 6), (43f, 41.4f, 6)), Home(19f, "chale2"));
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

        static DialogueData ResidentText(string id) => id switch
        {
            "marina" => Text("MarinaFirstMeeting", "Marina", Face("Marina"),
                new[]
                {
                    "Você é da casa velha, não é? Respire fundo. De novo. Ótimo, está viv{o|a}.",
                    "Marina, a médica. Corte, febre e tosse eu resolvo. O resto, eu escuto.",
                    "Tenho dois em casa que não param quietos. Dentro de casa, claro. Aqui fora faz... frio."
                },
                new[] { "Dormir bem, comer bem, voltar cedo. É a receita mais barata que eu tenho." },
                "Se for febre, eu atendo. Se for curiosidade, só amanhã."),
            "orvell" => Text("OrvellFirstMeeting", "Orvell", Face("Orvell"),
                new[]
                {
                    "Cuidado onde pisa. Isso aí é remédio.",
                    "Orvell. Colho, seco e misturo. Quase sempre acerto.",
                    "Se cruzar com a Morgana na estrada, não leve a mal. Ela gosta de gente. Só não gosta de admitir."
                },
                new[] { "Hortelã para dormir, alecrim para lembrar. Por aqui, quase todos levam hortelã." },
                "Erva que só abre à noite eu deixo no pé. Nenhum chá vale o passeio."),
            "davi" => Text("DaviFirstMeeting", "Davi", Face("Davi"),
                new[]
                {
                    "Ei! Mais alguém que gosta de andar. Achei que eu fosse o último.",
                    "Davi. Faço mapas. Já desenhei este vale doze vezes, e ele nunca sai igual.",
                    "Um conselho de quem anda: marque o caminho da volta antes de precisar dele."
                },
                new[] { "Falta um pedaço no meu mapa, depois do lago. A estrada fechou antes de eu chegar lá." },
                "Andar à noite? Não. Eu já tive essa ideia uma vez."),
            "vessa" => Text("VessaFirstMeeting", "Vessa", Face("Vessa"),
                new[]
                {
                    "Até que enfim, alguém que também não é daqui. Dá para ver pelo sapato.",
                    "Vessa. Cheguei faz uma semana, para ficar dois dias.",
                    "O lugar é lindo, e a comida é boa. Só não entendo por que sou a única hóspede."
                },
                new[] { "Perguntei a três pessoas o nome do vilarejo. Ganhei três sorrisos." },
                "Olhe isso. Mal escureceu, e não há mais ninguém na rua. Só nós."),
            "maelis" => Text("MaelisFirstMeeting", "Maelis", Face("Maelis"),
                new[]
                {
                    "Ah, que rosto bom! Já comeu? Não importa, vai comer de novo.",
                    "Maelis. Avó da Nyra e, quando deixam, de todo mundo.",
                    "Faço bolo todo dia. Enquanto a massa cresce, a gente não pensa em mais nada."
                },
                new[] { "Leve um pedaço para a sua irmã. Diga que ela pode vir. De manhã." },
                "Já para casa, meu bem. O bolo fica para amanhã."),
            "edith" => Text("EdithFirstMeeting", "Edith", Face("Edith"),
                new[]
                {
                    "Shh. Escute. ...Nada. Que bom.",
                    "Edith. O Ambrose é meu irmão. Se ele foi grosso, foi carinho.",
                    "Éramos três amigos inseparáveis. Hoje, a gente se cumprimenta com a cabeça."
                },
                new[] { "Eu gostava de explorar, sabia? Gostava." },
                "Se alguém que você não conhece puxar conversa à noite, seja educad{o|a}. E não pare de andar."),
            "sebastiao" => Text("SebastiaoFirstMeeting", "Sebastião", Face("Sebastiao"),
                new[]
                {
                    "Sente aqui. Este banco é meu há quarenta anos, mas eu divido.",
                    "Sebastião. Pai do Bento, avô do Caio e do Tomás. De couve eu entendo. Do resto, eu finjo.",
                    "Antigamente, esta praça vivia cheia de menino correndo. Fazia um barulho..."
                },
                new[] { "Escute só que silêncio. Tem gente que chama isso de sossego." },
                "O sol baixou, eu levanto. Faz muitos anos que é assim."),
            "rowan" => Text("RowanFirstMeeting", "Rowan", Face("Rowan"),
                new[]
                {
                    "Ah, a novidade da semana. Pode olhar, não cobro.",
                    "Rowan. Filho do ferreiro. E não, não quero ser ferreiro.",
                    "Aqui, a diversão é ver quem tranca a porta primeiro. Meu pai é campeão."
                },
                new[] { "Se descobrir alguma coisa para fazer neste lugar, me avise. Estou esperando desde que nasci." },
                "Indo para casa cedo também? Parabéns. Já virou gente daqui."),
            "livia" => Text("LiviaFirstMeeting", "Lívia", Face("Livia"),
                new[]
                {
                    "Oi. Precisa de ajuda? Eu ajudo todo mundo. É mais fácil do que ficar parada.",
                    "Lívia. Moro com a minha avó, a Dalva. Meus pais morreram quando eu era pequena.",
                    "Minha avó diz que foi um acidente. Ela sempre começa a arrumar a cozinha quando diz isso."
                },
                new[] { "Se vir a minha avó carregando peso, me chame? Ela não pede." },
                "Tenho que entrar. Se eu atraso, ela fica na janela até eu chegar."),
            "nyra" => Text("NyraFirstMeeting", "Nyra", Face("Nyra"),
                new[]
                {
                    "Você veio pela estrada? Sozinh{o|a}? E não aconteceu nada?",
                    "Nyra. Um dia eu passo daquele portão e só volto quando quiser.",
                    "Minha avó finge que não escuta quando eu falo isso."
                },
                new[] { "Já contei os passos da praça até o portão. A mochila está pronta. Só falta eu." },
                "Não estou com medo. Só estou indo para casa rápido."),
            "caio" => Text("CaioFirstMeeting", "Caio", Face("Caio"),
                new[]
                {
                    "E aí! Você pesca? Joga bola? Conta história? Alguma coisa a gente arruma.",
                    "Caio. Neto do Sebastião. Se ele disse que o banco é dele há quarenta anos, são vinte.",
                    "Eu, o Rowan e a Nyra vamos explorar a mata qualquer dia. Só falta o Rowan criar coragem."
                },
                new[] { "O Rowan disse que está sem tempo. Faz três meses." },
                "Se eu passar das oito, meu avô vem me buscar. E ele vem bravo. Até amanhã!"),
            _ => null
        };
    }
}
