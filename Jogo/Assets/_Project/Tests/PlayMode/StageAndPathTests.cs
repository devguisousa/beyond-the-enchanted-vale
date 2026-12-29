using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.Items;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.Settings;
using EnchantedVale.Story;
using EnchantedVale.UI;
using EnchantedVale.World;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using UnityEngine.UIElements;

namespace EnchantedVale.Tests
{
    /// <summary>O palco das conversas, o texto dentro das caixas e o caminho de quem anda em cena.</summary>
    public sealed class StageAndPathTests
    {
        PlayerController player;
        SceneDirector director;
        RegionLoader loader;
        VisualElement hud;
        Keyboard keyboard;

        static string Folder => Environment.GetEnvironmentVariable("VALE_SHOTS");

        [UnitySetUp]
        public IEnumerator SetUp()
        {
            SaveFile.FolderOverride = Path.Combine(Path.GetTempPath(), "vale-test-" + Guid.NewGuid().ToString("N"));
            GameSettings.Detach(true);
            NpcController.StaysPut = true;
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
#if UNITY_EDITOR
            InputSystem.settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
#endif
            keyboard = InputSystem.AddDevice<Keyboard>("TestKeyboard");
            GameSession.StartNew("Ana", "woman", story: true);
            yield return SceneManager.LoadSceneAsync("ValleyRoad");
            player = UnityEngine.Object.FindFirstObjectByType<PlayerController>();
            director = UnityEngine.Object.FindFirstObjectByType<SceneDirector>();
            loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            hud = director.GetComponent<UIDocument>().rootVisualElement;
            GameSettings.Scenes = false;
            yield return null;
            for (float limit = Time.time + 6f; director.IsPlaying && Time.time < limit;) yield return null;
        }

        [TearDown]
        public void TearDown()
        {
            InputSystem.RemoveDevice(keyboard);
            NpcController.StaysPut = false;
            GameSettings.Detach(false);
            SaveFile.FolderOverride = null;
            Time.timeScale = 1f;
        }

        /// <summary>Todo ponto de @poe e @anda fica em chão livre: ninguém aparece dentro da mesa.</summary>
        [UnityTest, Timeout(300000)]
        public IEnumerator PontosDasCenasFicamEmChaoLivre()
        {
            var inside = new Dictionary<string, string> { ["m"] = "mata", ["b"] = "bosque", ["l"] = "lago", ["n"] = "lagocasas", ["o"] = "porto", ["e"] = "espelhos", ["k"] = "capela", ["h"] = "casas", ["s"] = "serraria", ["j"] = "jardins", ["q"] = "arquivo", ["i"] = "clinica" };
            var wrong = new List<string>();
            var marks = director.Marks().ToArray();
            Assert.Greater(marks.Length, 200);
            var script = File.ReadAllLines(Path.Combine(Application.dataPath, "_Project/UI/Hud/Cenas.txt"));
            string Space(int line) => script[line - 1].Trim().Split(' ')[2].Split(':')[0];
            foreach (var group in marks.GroupBy(m => Space(m.line)))
            {
                if (inside.TryGetValue(group.Key, out var region))
                {
                    yield return SceneManager.LoadSceneAsync(RegionLoader.ScenePrefix + region, LoadSceneMode.Additive);
                    yield return new WaitForFixedUpdate();
                }
                foreach (var (scene, line, who, point) in group)
                {
                    if (WayFinder.IsFree(point)) continue;
                    var what = Physics2D.OverlapCircleAll(point, 0.22f).Where(c => !c.isTrigger && c.GetComponentInParent<Characters.CharacterView>() == null).Select(c => c.name).Distinct();
                    var free = Nearest(point);
                    wrong.Add($"linha {line} [{scene}] {script[line - 1].Trim()} -> {string.Join(", ", what)}; livre mais perto: {free.x - point.x:+0.00;-0.00}, {-(free.y - point.y):+0.00;-0.00} tiles");
                }
                if (region != null) yield return SceneManager.UnloadSceneAsync(RegionLoader.ScenePrefix + region);
            }
            if (Folder != null) File.WriteAllLines(Path.Combine(Folder, "pontos_presos.txt"), wrong);
            Assert.IsEmpty(wrong, string.Join("\n", wrong));
        }

        static Vector2 Nearest(Vector2 point)
        {
            for (float r = 0.05f; r < 4f; r += 0.05f)
                for (int k = 0; k < 16; k++)
                {
                    var p = point + new Vector2(Mathf.Cos(k * Mathf.PI / 8f), Mathf.Sin(k * Mathf.PI / 8f)) * r;
                    if (WayFinder.IsFree(p)) return p;
                }
            return point;
        }

        /// <summary>Entre os dois lados da mesa de casa, o caminho dá a volta e chega. Para dentro dela, também termina.</summary>
        [UnityTest]
        public IEnumerator QuemAndaEmCenaDaAVoltaNoMovel()
        {
            var table = UnityEngine.Object.FindObjectsByType<BoxCollider2D>(FindObjectsSortMode.None).First(c => !c.isTrigger && c.name == "mesa");
            var area = table.bounds;
            Vector2 left = Nearest(new Vector2(area.min.x - 0.6f, area.center.y)), right = Nearest(new Vector2(area.max.x + 0.6f, area.center.y));
            var way = WayFinder.Route(left, right);
            Assert.Greater(way.Count, 1, "reto, atravessaria " + table.name);
            Assert.AreEqual(right, way[^1]);
            var here = left;
            foreach (var point in way)
            {
                for (float k = 0f; k <= 1f; k += 0.05f) Assert.IsTrue(WayFinder.IsFree(Vector2.Lerp(here, point, k)), $"dentro de algo em {Vector2.Lerp(here, point, k)}");
                here = point;
            }
            Assert.AreEqual((Vector2)area.center, WayFinder.Route(left, area.center)[^1], "sem passagem, a cena chega assim mesmo");
            yield return null;
        }

        /// <summary>As conversas do dia a dia usam o palco das cenas, com o retrato grande de cada pessoa.</summary>
        [UnityTest, Timeout(300000)]
        public IEnumerator TodosConversamComRetratoGrande()
        {
            var box = UnityEngine.Object.FindFirstObjectByType<DialogueBox>();
            var root = box.GetComponent<UIDocument>().rootVisualElement;
            var people = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsInactive.Include, FindObjectsSortMode.None).Select(t => t.Dialogue).Where(d => d != null && d.IsPerson).Distinct().OrderBy(d => d.SpeakerName).ToArray();
            Assert.Greater(people.Length, 29);
            foreach (var person in people)
            {
                bool isMystery = person.Id == "Traveler";
                Assert.AreEqual(isMystery, person.LargePortrait == null, person.SpeakerName);
                box.Open(person, false, player, null);
                yield return new WaitForSeconds(0.5f);
                Assert.IsTrue(box.IsOpen);
                Assert.AreEqual(person.LargePortrait, box.Portrait);
                Assert.AreEqual(isMystery ? 0f : 1f, root.Q("portrait").resolvedStyle.opacity, 0.05f, person.SpeakerName);
                if (Folder != null && !isMystery) yield return Shot("conversa_" + person.LargePortrait.name);
                foreach (var line in Enumerable.Range(0, 30)) { if (!box.IsOpen) break; box.Session.Next(); yield return null; }
                Assert.IsFalse(box.IsOpen, person.SpeakerName);
            }
            // uma placa: a mesma caixa, sem retrato e sem escurecer
            box.Open(UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).First(t => t.Dialogue != null && !t.Dialogue.IsPerson).Dialogue, false, player, null);
            yield return new WaitForSeconds(0.3f);
            Assert.IsNull(box.Portrait);
            Assert.AreEqual(0f, root.Q("portrait").resolvedStyle.opacity, 0.05f);
            if (Folder != null) yield return Shot("conversa_placa");
        }

        void Hold(params Key[] keys) => InputSystem.QueueStateEvent(keyboard, new KeyboardState(keys));

        /// <summary>Contra a pedra e contra a boca, o herói para. A tecla de entrar continua ao alcance.</summary>
        [UnityTest]
        public IEnumerator GrutaNaoSeAtravessa()
        {
            var caves = UnityEngine.Object.FindObjectsByType<Transform>(FindObjectsSortMode.None).Where(t => t.name == "gruta" && t.TryGetComponent<SpriteRenderer>(out _)).ToArray();
            Assert.AreEqual(1, caves.Length);
            yield return Bump(caves[0].position, "vila");
            player.Teleport((Vector2)caves[0].position + new Vector2(-0.05f, -0.75f), Vector2.up);
            yield return new WaitForSeconds(0.3f);
            Assert.AreEqual("Entrar na gruta", player.GetComponent<Interaction.PlayerInteractor>().Hint);

            yield return SceneManager.LoadSceneAsync(RegionLoader.ScenePrefix + "mata", LoadSceneMode.Additive);
            var door = GameObject.Find("porta_na_gruta");
            var sealedCave = UnityEngine.Object.FindObjectsByType<Transform>(FindObjectsSortMode.None).Where(t => t.name == "gruta" && t.TryGetComponent<SpriteRenderer>(out _)).OrderBy(t => Vector2.Distance(t.position, door.transform.position)).First();
            Assert.Less(Vector2.Distance(sealedCave.position, door.transform.position), 0.05f, "a porta encaixa na gruta");
            yield return Bump(sealedCave.position, "mata");
            if (Folder != null) yield return Shot("gruta_mata_fechada");
            Assert.AreEqual(0f, door.GetComponent<SpriteRenderer>().color.a, 0.01f, "sem a luz, ninguém vê a porta");
            foreach (var hour in new[] { 14f, 22f })
            {
                UnityEngine.Object.FindFirstObjectByType<GameTime>().Clock.SetHour(hour);
                player.Story.Add(Combat.HeroLight.Mark);
                player.GetComponent<Combat.HeroLight>().Cast();
                for (float limit = Time.time + 4f; door.GetComponent<SpriteRenderer>().color.a < 0.99f && Time.time < limit;) yield return null;
                Assert.AreEqual(1f, door.GetComponent<SpriteRenderer>().color.a, 0.02f);
                yield return new WaitForSeconds(0.4f);
                if (Folder != null) yield return Shot($"gruta_mata_porta_{hour:0}h");
            }

            IEnumerator Bump(Vector2 cave, string where)
            {
                // o objeto fica 10 px acima da base do desenho
                float ground = cave.y - 10f / 32f;
                foreach (float x in new[] { -1.9f, -1.1f, -0.1f, 0.9f, 1.9f })
                {
                    player.Teleport(new Vector2(cave.x + x, ground - 1.2f), Vector2.up);
                    yield return new WaitForFixedUpdate();
                    Hold(Key.W);
                    yield return new WaitForSeconds(1.1f);
                    Hold();
                    yield return null;
                    Assert.Less(player.transform.position.y, ground + 0.15f, $"{where}: atravessou a gruta em {x}");
                    if (Folder != null && x == -0.1f) yield return Shot("gruta_" + where);
                }
            }
        }

        static string Fill(string words) => TextTokens.Fill(words, "Maximiliano", false);

        /// <summary>Nenhum texto sai da caixa dele: respostas, falas, cartão da mochila e avisos, com o nome mais comprido e a letra maior.</summary>
        [UnityTest, Timeout(300000)]
        public IEnumerator TextosCabemNasCaixas([Values(false, true)] bool large)
        {
            GameSettings.LargeText = large;
            var wrong = new List<string>();
            var screen = hud.Q("screen");

            // respostas, com a caixa escura aberta: é onde a tábua é mais estreita
            var choices = screen.Q("choices");
            choices.AddToClassList("above-stage");
            choices.style.display = DisplayStyle.Flex;
            var answers = director.Answers().GroupBy(a => a.line).ToArray();
            Assert.Greater(answers.Length, 15);
            foreach (var question in answers)
            {
                choices.Clear();
                int n = 0;
                foreach (var (_, words) in question)
                {
                    var button = new UnityEngine.UIElements.Button { text = $"{++n}. " + Fill(words) };
                    button.AddToClassList("wood-button");
                    button.AddToClassList("choice");
                    choices.Add(button);
                }
                yield return null;
                yield return null;
                foreach (var button in choices.Children().Cast<Button>()) Fits(button, "resposta");
                if (choices.worldBound.yMin < screen.worldBound.yMin + 4f) wrong.Add("respostas altas demais na linha " + question.Key);
            }
            choices.Clear();
            choices.style.display = DisplayStyle.None;

            // falas das cenas
            var stage = screen.Q("stage");
            var text = screen.Q<Label>("stage-text");
            stage.style.display = DisplayStyle.Flex;
            text.EnableInClassList("large", large);
            screen.Q<Label>("stage-name").text = "Maximiliano";
            foreach (var (line, words) in director.Sayings().OrderByDescending(s => s.words.Length).Take(40))
            {
                text.text = Fill(words);
                yield return null;
                yield return null;
                InBox(text, screen.Q("stage-box"), "fala de cena " + line);
            }
            stage.style.display = DisplayStyle.None;

            // falas do dia a dia
            var box = UnityEngine.Object.FindFirstObjectByType<DialogueBox>();
            var talk = box.GetComponent<UIDocument>().rootVisualElement;
            var known = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsInactive.Include, FindObjectsSortMode.None).Select(t => t.Dialogue).First(d => d != null && d.IsPerson);
            var all = File.ReadAllLines(Path.Combine(Application.dataPath, "_Project/Editor/ValleyRoad/Falas.txt")).Where(l => l.Length > 2 && "-~+*><".Contains(l[0])).Select(l => l.TrimStart('-', '~', '+', '*', '>', '<', ' '));
            foreach (var words in all.OrderByDescending(l => l.Length).Take(40))
            {
                box.Show(known, new[] { words }, player, null);
                box.Session.Next();
                yield return null;
                yield return null;
                InBox(talk.Q<Label>("text"), talk.Q("frame"), "conversa");
                box.Session.Next();
                yield return null;
            }

            // mochila: todo item, com a linha de números mais comprida que existe
            // abre a mochila de verdade: com a página fechada, nada teria tamanho para medir
            for (float limit = Time.time + 8f; !player.CanAct && Time.time < limit;) yield return null;
            Hold(Key.Tab);
            yield return null;
            yield return null;
            Hold();
            yield return new WaitForSeconds(0.4f);
            Assert.Greater(hud.Q("bag-side").worldBound.height, 50f, "a página da mochila está aberta");
            var card = hud.Q<ItemCard>("bag-card");
            foreach (var item in Resources.FindObjectsOfTypeAll<ItemData>().Where(i => !string.IsNullOrEmpty(i.DisplayName)))
            {
                card.Show(item, item.DisplayName + (item.IsForged ? " excelente" : ""), item.Description, item.Damage > 0f ? "Dano 120   Força 3   Resistência 160/160" : item.IsForged ? "Força 3   Resistência 160/160" : $"A Cecília paga {item.SellPrice} em cada.");
                yield return null;
                yield return null;
                foreach (var label in card.Query<Label>().ToList().Where(l => l.resolvedStyle.display != DisplayStyle.None && l.text.Length > 0 && l.worldBound.height > 0f)) Fits(label, "mochila, " + item.DisplayName);
                var note = card.Q<Label>(className: "card-note");
                var side = hud.Q("bag-side").worldBound;
                if (note.worldBound.yMax + 26f > side.yMax + 1f) wrong.Add($"mochila, {item.DisplayName}: o cartão passa do papel em {note.worldBound.yMax + 26f - side.yMax:0} px");
                if (large == false && item.Id == "iron_sword" && Folder != null) yield return Shot("mochila_espada");
            }
            if (Folder != null) File.WriteAllLines(Path.Combine(Folder, $"textos_fora_{large}.txt"), wrong);
            Assert.IsEmpty(wrong, string.Join("\n", wrong));

            void Fits(TextElement element, string where)
            {
                var room = element.contentRect;
                var size = element.MeasureTextSize(element.text, room.width, VisualElement.MeasureMode.AtMost, 0f, VisualElement.MeasureMode.Undefined);
                if (size.x > room.width + 1.5f || size.y > room.height + 2.5f) wrong.Add($"{where}: \"{element.text}\" mede {size.x:0}x{size.y:0} em {room.width:0}x{room.height:0}");
            }

            void InBox(Label label, VisualElement frame, string where)
            {
                Fits(label, where);
                if (label.worldBound.yMax > frame.worldBound.yMax - 4f || frame.worldBound.height > 136f) wrong.Add($"{where}: a caixa cresce para {frame.worldBound.height:0} com \"{label.text}\"");
            }
        }

        static IEnumerator Shot(string name)
        {
            var target = new RenderTexture(1280, 720, 24);
            var camera = Camera.main;
            camera.targetTexture = target;
            yield return null;
            camera.Render();
            var panel = UnityEngine.Object.FindFirstObjectByType<UIDocument>().panelSettings;
            panel.targetTexture = target;
            yield return null;
            yield return null;
            RenderTexture.active = target;
            var image = new Texture2D(1280, 720, TextureFormat.RGB24, false);
            image.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
            File.WriteAllBytes(Path.Combine(Folder, name + ".png"), image.EncodeToPNG());
            RenderTexture.active = null;
            panel.targetTexture = null;
            camera.targetTexture = null;
        }
    }
}
