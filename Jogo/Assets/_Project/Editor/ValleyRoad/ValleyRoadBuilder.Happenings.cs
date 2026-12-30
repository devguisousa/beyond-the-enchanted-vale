using System;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.Items;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.Shop;
using EnchantedVale.Story;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>O que os acontecimentos do vilarejo põem, tiram e mudam no cenário. A ordem e o texto estão em Acontecimentos.txt.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string HensMissing = "Acontece:galinhas:falta", HensFear = "Acontece:galinhas:medo", HensLost = "Acontece:galinhas:perda", HensBack = "GalinhasVoltam";

        /// <summary>O galinheiro do Bento, as sete galinhas e o esconderijo atrás do celeiro. Chamado com o mapa do vilarejo aberto.</summary>
        static void BuildHenHouse(PlayerController hero, GameTime time)
        {
            Sprite Art(string name, float sort) => ArtImporter.ImportSingle($"{VillageArt}/{name}.png", 0.5f, sort);
            SpriteRenderer Piece(Transform parent, string name, float sort, Vector3 place, params Rect[] solids)
            {
                var piece = LifeSprite(parent, "Piece " + name, Art(name, sort), 0, place);
                var shadow = NewSprite("Shadow", Art(name.TrimEnd('2') + "_sombra", sort), -50);
                shadow.transform.SetParent(piece.transform, false);
                foreach (var s in solids) AddBox(piece.gameObject, s, 0f);
                return piece;
            }

            var root = new GameObject("Hen House").transform;
            var place = At(81.2f, 37.8f);
            var body = new Rect(-36f, 2f, 72f, 20f);
            During(Piece(root, "galinheiro", 6f, place, body).gameObject, "TrancaNova", string.Empty, hides: true);
            During(Piece(root, "galinheiro2", 6f, place, body).gameObject, "TrancaNova", string.Empty);
            Examine(root, "galinheiro", place + Vector3.down * (4f / Ppu), 60f, 84f);

            // uma por vez: primeiro as duas menores, depois mais duas, e as últimas só se o Bento desistir
            var flock = Chickens(hero, time, (80.2f, 39.2f, 0), (82.4f, 38.9f, 1), (79.4f, 38.4f, 1), (76.2f, 36f, 1), (75.4f, 36.8f, 0), (70.4f, 37f, 0), (62.6f, 38.4f, 0));
            for (int i = 0; i < flock.Length; i++) During(flock[i].gameObject, i < 2 ? HensMissing : i < 4 ? HensFear : HensLost, i < 4 ? HensBack : string.Empty, hides: true);

            var hideout = new GameObject("Hideout");
            During(hideout, HensMissing, HensBack);
            var inside = new GameObject("Until Found").transform;
            inside.SetParent(hideout.transform, false);
            During(inside.gameObject, string.Empty, HensLost);
            var nest = At(73f, 27.4f);
            Piece(inside, "ninho_galinhas", 6f, nest, new Rect(-38f, 4f, 76f, 22f));
            LifeSprite(inside, "Shoelace", Art("galinheiro_laco", 6f), 1, place);
            Examine(inside, "ninho", nest + Vector3.down * (4f / Ppu), 60f, 58f);
            var hidden = Chickens(hero, time, (71.9f, 28f, 0), (74.2f, 27.7f, 1), (71.3f, 27.2f, 1), (73.8f, 28.7f, 1));
            for (int i = 0; i < hidden.Length; i++)
            {
                hidden[i].transform.SetParent(inside, true);
                var data = new SerializedObject(hidden[i]);
                data.FindProperty("range").floatValue = 0.5f;
                data.ApplyModifiedPropertiesWithoutUndo();
                if (i > 1) During(hidden[i].gameObject, HensFear, string.Empty);
            }
            foreach (var (column, row, kind) in new[] { (80.7f, 36f, 1), (80.6f, 34.2f, 2), (78.5f, 31.2f, 1), (76.9f, 29.1f, 2), (75f, 28.1f, 1) }) LifeSprite(inside, "Feathers", Art("penas" + kind, 13f), -45, At(column, row));

            // com medo, o Bento não deixa o Tomás sair
            var boy = new SerializedObject(GameObject.Find("Tomas").GetComponent<NpcController>());
            boy.FindProperty("keptInFrom").stringValue = HensFear;
            var free = boy.FindProperty("keptInUntil");
            free.arraySize = 2;
            free.GetArrayElementAtIndex(0).stringValue = "GalinhasDecidido";
            free.GetArrayElementAtIndex(1).stringValue = "Acontece:galinhas:passou";
            boy.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Confere o arquivo já na montagem: item, banca ou pessoa que não existe aparece aqui, e não no meio do jogo.</summary>
        static void BuildHappenings(PlayerController hero, GameObject hud)
        {
            var script = AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "/UI/Hud/Acontecimentos.txt");
            var items = AllItems().Cast<ItemData>().Select(i => i.Id).ToHashSet();
            var people = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsInactive.Include, FindObjectsSortMode.None).Where(t => t.Dialogue != null).Select(t => t.Dialogue.Id).ToHashSet();
            foreach (var happening in HappeningBook.Parse(script.text))
                foreach (var phase in happening.Phases.Concat(happening.After))
                {
                    string wrong = phase.Prices.Keys.FirstOrDefault(i => !items.Contains(i)) ?? phase.Lines.Keys.FirstOrDefault(p => !people.Contains(p))
                        ?? phase.Greetings.Keys.FirstOrDefault(s => AssetDatabase.LoadAssetAtPath<ShopData>($"{Root}/ScriptableObjects/Shops/{s}.asset") == null);
                    if (wrong != null) throw new ArgumentException($"Acontecimentos.txt, [{happening.Id}] {phase.Name}: não existe {wrong}");
                }
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            var log = hud.AddComponent<HappeningLog>();
            SetReferences(log, ("script", script), ("player", hero), ("time", time));

            var echoes = AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "/UI/Hud/Ecos.txt");
            CheckEchoes(EchoBook.Parse(echoes.text), people);
            SetReferences(hud.AddComponent<TownTalk>(), ("script", echoes), ("player", hero), ("time", time), ("happenings", log));
        }

        /// <summary>Quais marcas a história pode deixar: resposta de pergunta, cena, @lembra e o que as missões escrevem.</summary>
        static Func<string, bool> StoryMarks()
        {
            string scenes = System.IO.File.ReadAllText(Root + "/UI/Hud/Cenas.txt"), quests = System.IO.File.ReadAllText(Root + "/UI/Hud/Missoes.txt");
            var answers = new System.Collections.Generic.HashSet<string>();
            string question = null;
            foreach (var line in scenes.Split('\n').Select(l => l.Trim()))
            {
                if (line.StartsWith("@pergunta ")) question = line[10..].Trim();
                else if (line.StartsWith(">") && question != null) answers.Add($"Escolha:{question}={line[(line.LastIndexOf('|') + 1)..].Trim()}");
                else question = null;
            }
            return mark => mark.StartsWith("Escolha:") ? answers.Contains(mark) : mark.StartsWith("Cena:") ? scenes.Contains($"[{mark[5..]}]") : scenes.Contains("@lembra " + mark) || quests.Contains(mark);
        }

        /// <summary>Pessoa, pergunta ou resposta que não existe aparece já na montagem.</summary>
        static void CheckEchoes(EchoBook book, System.Collections.Generic.HashSet<string> people)
        {
            var exists = StoryMarks();
            var marks = book.Echoes.SelectMany(e => e.Needs.Select(n => n.TrimStart('!')).Append(e.Cause)).Concat(book.Wounds.SelectMany(w => new[] { w.Cause, w.Until }.Where(m => m.Length > 0)));
            string wrong = book.Echoes.Select(e => e.Person).Concat(book.Wounds.Select(w => w.Person)).FirstOrDefault(p => !people.Contains(p)) ?? marks.FirstOrDefault(m => !exists(m));
            if (wrong != null) throw new ArgumentException($"Ecos.txt: não existe {wrong}");
        }
    }
}
