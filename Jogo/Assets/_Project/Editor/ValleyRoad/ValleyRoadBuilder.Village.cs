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
            Thing("poco", new Rect(-29, 0, 58, 24), 100);
            Thing("banca1", new Rect(-38, 0, 76, 22));
            Thing("banca2", new Rect(-38, 0, 76, 22));
            Thing("banco", new Rect(-23, 0, 46, 12));
            Thing("floreira", new Rect(-15, 0, 30, 10));
            Thing("bigorna", new Rect(-9, 0, 18, 10));
            Thing("caixote", new Rect(-14, 0, 28, 14));
            Thing("toras", new Rect(-31, 0, 62, 16));
            Thing("feno", new Rect(-20, 0, 40, 16));
            Thing("carroca", new Rect(-36, 0, 60, 14));
            Thing("varal", new Rect(-47, 0, 94, 8), 66);
            Thing("balanco", new Rect(-29, 0, 58, 8), 80);
            Thing("quadro", new Rect(-29, 0, 58, 10), 70);
            Thing("espantalho", new Rect(-6, 0, 12, 8), 72);

            void Ground(string name, int order, params Rect[] solids) =>
                Specs[name] = new ObjectSpec { Art = VillageArt, HasShadow = false, Order = order, Solids = solids };
            Ground("calcada", -90);
            Ground("plantio1", -85, new Rect(-64, 2, 128, 62));
            Ground("plantio2", -85, new Rect(-64, 2, 128, 62));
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
            var building = layout.buildings.FirstOrDefault(b => b.name == name);
            if (building == null) return;
            if (name == "moinho") Part("pas", 6, 7f, new Vector2(0f, building.height - 66f), 1);
            if (building.hasSmoke) Part("fumaca", 8, 5f, new Vector2(building.smokeX + 4f, building.smokeY + 24f), 2);
        }

        /// <summary>Rio e lago: desenhos grandes, todos no mesmo passo, e caixas que impedem de entrar na água.</summary>
        static void BuildWater()
        {
            var parent = new GameObject("Water");
            foreach (var w in layout.water)
            {
                var frames = Enumerable.Range(0, w.frames).Select(i => ArtImporter.ImportSingle($"{VillageArt}/{w.art}_{i}.png")).ToArray();
                var part = NewSprite(w.art, frames[0], -88);
                part.transform.SetParent(parent.transform, false);
                part.transform.position = ToWorld(w.x + frames[0].rect.width / 2f, w.y + frames[0].rect.height / 2f);
                Animate(part.gameObject, frames, 7f, 0f);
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

        static void Chickens(PlayerController hero, GameTime time, params (float column, float row, int kind)[] places)
        {
            var parent = new GameObject("Chickens").transform;
            foreach (var (column, row, kind) in places)
            {
                var frames = Enumerable.Range(0, 3).Select(i => ArtImporter.ImportSingle($"{VillageArt}/galinhas_{kind}_{i}.png", 0.5f, 1f)).ToArray();
                var chicken = NewSprite("Chicken", frames[0], 0);
                chicken.transform.SetParent(parent, false);
                chicken.transform.position = At(column, row);
                var critter = chicken.gameObject.AddComponent<Critter>();
                SetReferences(critter, ("player", hero.transform), ("time", time));
                var data = new SerializedObject(critter);
                SetArray(data.FindProperty("frames"), frames.ToArray<Object>());
                data.ApplyModifiedPropertiesWithoutUndo();
            }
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
                var o = layout.objects.First(x => x.name == b.name);
                Examine(null, "porta_" + b.name, ToWorld(o.x + b.door, o.baseY - 4), 34f, 74f, b.name is "celeiro" or "moinho" ? "Examinar" : "Bater");
            }

            BuildVillagers(hero, time);
            Chickens(hero, time, (75.4f, 36.8f, 0), (76.2f, 36f, 1), (70.4f, 37f, 0), (79.4f, 38.4f, 1), (14.4f, 38f, 0), (13.4f, 38.6f, 1), (62.6f, 38.4f, 0));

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
                new[] { "O forno está quente. Volte quando tiver alguma coisa para eu bater." },
                "Terminei por hoje. Agora é passar a tranca. Você devia fazer o mesmo."),
            "cecilia" => Text("CeciliaFirstMeeting", "Cecília", Face("Cecilia"),
                new[]
                {
                    "Bem-vind{o|a}! Pode olhar à vontade. Olhar ainda é de graça.",
                    "Cecília. Vendo semente, tecido, sal e conversa. A conversa é o que mais sai.",
                    "Você trouxe uma menina, não trouxe? Que... que bom. Fazia tempo que não chegava criança de fora."
                },
                new[] { "Amanhã a banca tem novidade. Eu digo isso todo dia, e um dia vai ser verdade." },
                "Fechado! Volte amanhã. De dia, de preferência."),
            "dalva" => Text("DalvaFirstMeeting", "Dalva", Face("Dalva"),
                new[]
                {
                    "Chegue mais perto. Isso. Você tem o jeito do seu pai.",
                    "Ele corria por esta praça sem olhar para a frente. Derrubou a mesma banca três vezes.",
                    "Eu sou a Dalva. Precisando de chá ou de silêncio, tenho os dois em casa.",
                    "E a sua irmã... não deixe a menina na estrada depois que escurece, sim?"
                },
                new[] { "Sente um pouco. O poço não sai do lugar, e eu também não." },
                "Olhe a luz, como já baixou. Vá ficar perto da sua irmã."),
            "placa_vila" => Text("SignVillage", "Placa", null,
                new[] { "Sejam todos bem-vindos.", "O nome do vilarejo está coberto por uma camada nova de tinta." },
                new[] { "Sejam todos bem-vindos." }),
            "poco" => Text("VillageWell", "Poço", null,
                new[] { "A água é limpa e gelada. Alguém deixou flores na borda.", "Há nomes riscados na pedra. Alguns foram raspados com cuidado." },
                new[] { "A água é limpa e gelada. As flores são de hoje." },
                "Não dá para ver a água. Dá para ouvir."),
            "thorne" => Text("ThorneFirstMeeting", "Thorne", Face("Thorne"),
                new[]
                {
                    "Cuidado com a serragem. Ela entra em tudo, até no pão.",
                    "Thorne. Faço porta, janela e telhado. Soube que o seu tem quatro buracos.",
                    "Quando tiver madeira, me procure. Casa vazia apodrece depressa. Casa com medo, mais ainda."
                },
                new[] { "Meça duas vezes, corte uma, reclame quantas quiser." },
                "Já guardei o serrote. Depois das oito, não abro nem para madeira de graça."),
            "bento" => Text("BentoFirstMeeting", "Bento", Face("Bento"),
                new[]
                {
                    "Opa! Pise só no caminho, que a couve é sensível.",
                    "Bento. Se a sua cenoura nascer torta, é normal. Se nascer olhando para você, me chame.",
                    "Meu menino cuidava das galinhas. Agora prefere ficar dentro de casa. É fase. Deve ser fase."
                },
                new[] { "Regue de manhã. A terra agradece, e as costas também." },
                "As galinhas já entraram. Elas sabem das coisas."),
            "eleanor" => Text("EleanorFirstMeeting", "Eleanor", Face("Eleanor"),
                new[]
                {
                    "Silêncio, por favor. Ah. Estamos na rua. Desculpe, é costume.",
                    "Eleanor. Cuido da biblioteca e de quem esquece de devolver livro.",
                    "Se quiser saber do vilarejo, há muita coisa escrita. Só faltam os anos que todo mundo procura."
                },
                new[] { "A biblioteca abre quando eu achar a chave. Ela está sempre no mesmo lugar. Eu é que não." },
                "A biblioteca fechou. Os livros também precisam descansar. Eu, principalmente."),
            "ambrose" => Text("AmbroseFirstMeeting", "Ambrose", Face("Ambrose"),
                new[]
                {
                    "Não me olhe assim. Eu não mordo. Só não gosto de conversa.",
                    "Ambrose. Já era velho quando plantaram essas árvores.",
                    "Você veio pela estrada, não veio? Então sabe o caminho de volta. É bom saber."
                },
                new[] { "Ainda aqui? ...É. Eu também." },
                "Ainda na rua? Eu também. Mas eu já sou velho."),
            "quadro" => Text("NoticeBoard", "Quadro de avisos", null,
                new[] { "\"Festa da colheita na praça. Traga pão e cadeira.\"", "\"Perdeu-se um gato cinza. Atende por Sopa.\"", "O terceiro aviso não tem assinatura: \"Janelas fechadas depois das oito.\"" },
                new[] { "Os avisos são os mesmos. O do gato ganhou um laço." }),
            "balanco" => Text("EmptySwing", "Balanço", null, new[] { "As cordas são novas. O assento não tem nenhuma marca de uso." }, new[] { "O balanço se mexe um pouco, com o vento." },
                "O balanço se mexe. Não há vento."),
            "varal" => Text("Clothesline", "Varal", null, new[] { "Lençóis, uma camisa e um vestido pequeno demais para qualquer pessoa que você viu por aqui." }, new[] { "Já está tudo seco. Ninguém veio recolher." }),
            "espantalho" => Text("Scarecrow", "Espantalho", null, new[] { "Alguém pintou um sorriso novo no espantalho. A tinta ainda está fresca." }, new[] { "Ele continua sorrindo." }),
            "porta_estalagem" => Text("DoorInn", "Estalagem", null, new[] { "Pela janela, dá para ver oito mesas postas e nenhum hóspede." }, new[] { "As oito mesas continuam postas." },
                "Uma estalagem trancada à noite, com todas as luzes acesas."),
            "porta_sobrado" => Text("DoorTallHouse", "Porta", null, new[] { "Você bate. No andar de cima, uma cortina se fecha devagar." }, new[] { "Ninguém atende." }, "Você bate. Alguém arrasta um móvel para perto da porta."),
            "porta_cabana" => Text("DoorHerbalist", "Cabana", null, new[] { "Cheira a hortelã e a terra molhada. Um bilhete diz: \"Fui colher. Orvell.\"" }, new[] { "O bilhete continua na porta." }, "Ninguém responde, mas há uma respiração do outro lado da madeira."),
            "porta_casa_pedra" => Text("DoorStoneHouse", "Porta", null, new[] { "Quatro nomes entalhados no batente. O último foi lixado há pouco tempo." }, new[] { "Ninguém atende." }, "\"Volte de manhã\", diz uma voz, bem baixo. \"Por favor.\""),
            "porta_moinho" => Text("DoorMill", "Moinho", null, new[] { "O moinho range em um ritmo sempre igual. Quase sempre." }, new[] { "O moinho range." },
                "À noite, o moinho range mais alto."),
            "porta_casa_l" => Text("DoorBlueHouse", "Porta", null, new[] { "Você bate. \"Estamos jantando!\"", "Não é hora do jantar." }, new[] { "\"Ainda estamos jantando!\"" }, "Você bate. Do outro lado, alguém apaga a luz."),
            "porta_chale" => Text("DoorCottage", "Porta", null, new[] { "O capacho diz \"Volte sempre\". Embaixo, alguém completou: \"de dia\"." }, new[] { "Ninguém atende." }, "Você bate. Alguém arrasta um móvel para perto da porta."),
            "porta_chale2" => Text("DoorWideCottage", "Porta", null, new[] { "Cheiro de bolo no forno. Alguém cantarola, erra a letra e recomeça." }, new[] { "A mesma música, desde o começo." }, "Ninguém responde, mas há uma respiração do outro lado da madeira."),
            "porta_chale_alto" => Text("DoorNarrowCottage", "Porta", null, new[] { "Há um ramo de ervas pregado sobre a porta. Alguém o troca todo dia." }, new[] { "Ninguém atende." }, "Você bate. Do outro lado, alguém apaga a luz."),
            "porta_carpintaria" => Text("DoorCarpenter", "Carpintaria", null, new[] { "A oficina fica aberta ao lado. O Thorne não deve estar longe." }, new[] { "A oficina fica aberta ao lado." }, "\"Volte de manhã\", diz uma voz, bem baixo. \"Por favor.\""),
            "porta_celeiro" => Text("DoorBarn", "Celeiro", null, new[] { "Três cadeados na porta. É muito cadeado para guardar feno." }, new[] { "Os três cadeados continuam fechados." },
                "Os cadeados estão gelados. Lá dentro, o feno faz barulho com o vento."),
            "porta_biblioteca" => Text("DoorLibrary", "Biblioteca", null, new[] { "Há um bilhete na porta: \"Volto já. Não force a fechadura de novo. Eleanor.\"" }, new[] { "O bilhete continua na porta." }, "Você bate. Do outro lado, alguém apaga a luz."),
            "porta_loja" => Text("DoorShop", "Loja", null, new[] { "Fechada. A Cecília está atendendo na banca da praça." }, new[] { "Fechada. A Cecília está atendendo na banca da praça." }, "\"Volte de manhã\", diz uma voz, bem baixo. \"Por favor.\""),
            "porta_ferraria" => Text("DoorSmithy", "Ferraria", null, new[] { "Está quente até do lado de fora. O Garrick trabalha ao lado, na bigorna." }, new[] { "Está quente até do lado de fora." }, "Você bate. Alguém arrasta um móvel para perto da porta."),
            "porta_clinica" => Text("DoorClinic", "Clínica", null, new[] { "Há um bilhete na porta: \"Em visita. Se for urgente, grite. Marina.\"" }, new[] { "O bilhete continua na porta." }, "Ninguém responde, mas há uma respiração do outro lado da madeira."),
            "porta_moradia1" => Text("DoorHouseWest", "Porta", null, new[] { "Você bate. Os passos lá dentro param." }, new[] { "Ninguém atende." }, "Você bate. Do outro lado, alguém apaga a luz."),
            "porta_moradia2" => Text("DoorHouseEast", "Porta", null, new[] { "Você bate. Uma voz pergunta: \"Já escureceu?\"", "Você responde que não. Ninguém diz mais nada." }, new[] { "Ninguém atende." }, "\"Volte de manhã\", diz uma voz, bem baixo. \"Por favor.\""),
            _ => ResidentText(objectName)
        };
    }
}
