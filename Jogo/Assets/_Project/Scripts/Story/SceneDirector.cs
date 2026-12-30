using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Characters;
using EnchantedVale.Dialogue;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace EnchantedVale.Story
{
    /// <summary>
    /// Toca as cenas de Cenas.txt: move as pessoas, a câmera e a luz, e mostra as falas em balões sobre a cabeça de quem fala.
    /// Esc pula: o que ainda ia acontecer acontece de uma vez, para ninguém ficar fora do lugar.
    /// </summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class SceneDirector : MonoBehaviour
    {
        const string HasPrefix = "Tem:";
        const string ChoicePrefix = "Escolha:", HeroActor = "heroi", Accepted = "aceita";
        const float LettersPerSecond = 38f, SyllableGap = 0.105f, BubbleGap = 8f, ScreenEdge = 8f, StepIn = 0.5f, FarFromHome = 15f, AnotherMap = 45f;
        const float TitleSeconds = 3.6f;
        const int ReferenceWidth = 640, ReferenceHeight = 360;

        [Serializable]
        public struct Space
        {
            [Tooltip("A letra usada no roteiro.")] public string key;
            [Tooltip("Canto de cima, à esquerda.")] public Vector2 corner;
            [Tooltip("Quanto vale uma unidade do roteiro, em tiles.")] public float unit;
        }

        [SerializeField] TextAsset script;
        [SerializeField] PlayerController player;
        [SerializeField] CameraFollow view;
        [SerializeField] GameTime time;
        [SerializeField] SaveManager bag;
        [SerializeField] MusicDirector music;
        [SerializeField] RopeGame rope;
        [SerializeField] HammerGame hammer;
        [SerializeField] Space[] spaces;
        [SerializeField] Sprite[] emotes;
        [SerializeField] SceneStage.Face[] faces;
        [SerializeField] SceneStage.Picture[] pictures;

        /// <summary>Espaço que cada um pede em volta. Para baixo é maior: quem passa na frente cobre o corpo inteiro.</summary>
        const float RoomBeside = 0.9f, RoomBehind = 1f, RoomInFront = 1.7f, InSight = 7f, TalkingDistance = 1.7f, ComeSpeed = 2.3f;

        readonly Dictionary<string, Actor> actors = new();
        readonly List<Vector2> marks = new();
        NpcController[] extras = Array.Empty<NpcController>();
        SceneScript scenes;
        VisualElement screen, bubble, tail, arrow, choices, cover;
        Label speaker, text, title;
        bool skipping, answered, chasing;
        string answer;
        int moving;
        string followed;

        SceneStage stage;
        bool openedForLine;

        public bool IsPlaying { get; private set; }
        /// <summary>O quadro de lembrança à mostra, ou vazio.</summary>
        public string Picture => stage.Shown;
        public Sprite Portrait => stage.Portrait;
        public int PictureFrames => stage.FrameCount;
        /// <summary>O que está escrito no balão agora, ou vazio.</summary>
        public string Line { get; private set; } = string.Empty;
        public string Speaker { get; private set; } = string.Empty;
        public bool IsAsking => choices.style.display == DisplayStyle.Flex;

        /// <summary>Uma pessoa em cena. O corpo é dela; quem manda agora é o roteiro.</summary>
        sealed class Actor
        {
            public string Name;
            public Transform Body;
            public Rigidbody2D Physics;
            public CharacterView View;
            public NpcController Npc;
            public float Voice, Head;
            public Vector2 Look = Vector2.down;
            public bool IsWalking;
            /// <summary>De onde saiu: quem não tem rotina volta para lá no fim.</summary>
            public Vector2 Origin;
        }

        void Awake() => scenes = SceneScript.Parse(script.text);

        void Start()
        {
            screen = GetComponent<UIDocument>().rootVisualElement.Q("screen");
            bubble = screen.Q("speech");
            tail = screen.Q("speech-tail");
            arrow = screen.Q("speech-arrow");
            speaker = screen.Q<Label>("speech-name");
            text = screen.Q<Label>("speech-text");
            choices = screen.Q("choices");
            cover = screen.Q("scene-cover");
            title = screen.Q<Label>("scene-title");
            stage = new SceneStage(screen, faces, pictures);
            Hide();
        }

        public bool Has(string scene) => scenes.Has(scene);

        /// <summary>Todos os pontos em que o roteiro põe alguém ou para onde o manda, com a linha de Cenas.txt. Para os testes.</summary>
        public IEnumerable<(string scene, int line, string who, Vector2 point)> Marks() =>
            from scene in scenes.Names from step in scenes.StepsOf(scene) where step.Kind is StepKind.Place or StepKind.Walk select (scene, step.Line, step.Actor, PointOf(step));

        /// <summary>Todas as respostas do roteiro, como aparecem na tela. Para os testes.</summary>
        public IEnumerable<(int line, string words)> Answers() =>
            from scene in scenes.Names from step in scenes.StepsOf(scene) where step.Kind == StepKind.Ask from option in step.Options select (step.Line, option.text);

        /// <summary>Todas as falas do roteiro. Para os testes.</summary>
        public IEnumerable<(int line, string words)> Sayings() =>
            from scene in scenes.Names from step in scenes.StepsOf(scene) where step.Kind == StepKind.Say select (step.Line, step.Text);

        public void Play(string scene, Action done = null)
        {
            if (!IsPlaying) StartCoroutine(Run(scene, done));
        }

        /// <summary>Quem a cena não põe no lugar precisa já estar por perto: na rua, e não almoçando em casa.</summary>
        public bool IsCastHere(string scene) => Unplaced(scene).All(n => !n.IsInside && Vector2.Distance(n.transform.position, player.transform.position) <= InSight);

        /// <summary>Os moradores que a cena usa sem dizer onde estão.</summary>
        IEnumerable<NpcController> Unplaced(string scene)
        {
            var placed = new HashSet<string> { HeroActor };
            foreach (var step in scenes.StepsOf(scene))
            {
                if (step.Actor == null || !placed.Add(step.Actor) || step.Kind == StepKind.Place) continue;
                var npc = FindObjectsByType<NpcController>(FindObjectsSortMode.None).FirstOrDefault(n => string.Equals(n.name, step.Actor, StringComparison.OrdinalIgnoreCase));
                // quem não tem rotina, como a Lina, está onde a história a deixou
                if (npc == null || npc.Post != null || npc.IsFamily) continue;
                yield return npc;
            }
        }

        /// <summary>Ninguém conversa de longe: quem vai falar caminha até o herói antes da primeira fala.</summary>
        IEnumerator ComeOver(string scene)
        {
            // a cena que põe o herói em outro lugar cuida disso sozinha
            if (scenes.StepsOf(scene).Any(s => s.Kind == StepKind.Place && s.Actor == HeroActor)) yield break;
            foreach (var npc in Unplaced(scene).ToArray())
            {
                Vector2 hero = player.transform.position;
                float away = Vector2.Distance(npc.transform.position, hero);
                if (away <= TalkingDistance || away > InSight) continue;
                var self = Find(HeroActor);
                var actor = Find(npc.name.ToLowerInvariant());
                followed ??= HeroActor;
                foreach (var point in WayFinder.Find(actor.Body.position, hero, WayFinder.IsFree))
                {
                    self.Look = actor.Body.position - self.Body.position;
                    yield return Walk(actor, point, ComeSpeed);
                }
                actor.Look = self.Body.position - actor.Body.position;
                self.Look = -actor.Look;
            }
        }

        /// <summary>Uma marca da história, ou "Tem:item=3" para o que há na mochila.</summary>
        bool IsTrue(string mark)
        {
            if (!mark.StartsWith(HasPrefix)) return player.Story.Has(mark);
            var parts = mark[HasPrefix.Length..].Split('=');
            return bag.CountOf(parts[0]) >= int.Parse(parts[1]);
        }

        /// <summary>A resposta dada em uma pergunta de cena, ou nulo.</summary>
        public string AnswerTo(string question)
        {
            var start = ChoicePrefix + question + "=";
            return player.Story.ToArray().FirstOrDefault(f => f.StartsWith(start))?[start.Length..];
        }

        IEnumerator Run(string scene, Action done)
        {
            IsPlaying = true;
            skipping = false;
            player.Lock();
            screen.AddToClassList("in-scene");
            var steps = scenes.StepsOf(scene);
            GatherExtras(steps);
            yield return ComeOver(scene);
            for (int i = 0; i < steps.Count;)
            {
                var step = steps[i++];
                if (step.Kind == StepKind.Jump) i = scenes.MarkOf(scene, step.Target);
                else if (step.Kind == StepKind.JumpIf)
                {
                    if (IsTrue(step.Text)) i = scenes.MarkOf(scene, step.Target);
                }
                else if (step.Kind == StepKind.Ask)
                {
                    yield return Ask(step);
                    i = scenes.MarkOf(scene, answer);
                }
                else if (step.Kind == StepKind.Offer)
                {
                    yield return Ask(new SceneStep { Options = new() { ("Pode deixar.", Accepted), ("Agora não. Depois eu volto.", step.Target) } });
                    if (answer == Accepted) continue;
                    player.Story.Add("Adiada:" + step.Text);
                    player.Story.Remove(QuestBook.ScenePrefix + scene);
                    i = scenes.MarkOf(scene, step.Target);
                }
                else if (step.AtOnce) StartCoroutine(Perform(step));
                else yield return Perform(step);
            }
            while (moving > 0) yield return null;
            openedForLine = false;
            stage.Close();
            Hide();
            view.Focus = null;
            followed = null;
            cover.style.opacity = 0f;
            screen.RemoveFromClassList("in-scene");
            yield return new WaitForSeconds(skipping ? 0.1f : StepIn);
            // só agora: antes disso, quem tem lugar marcado em uma festa já sairia andando
            foreach (var actor in actors.Values) Free(actor);
            actors.Clear();
            foreach (var npc in extras)
            {
                npc.IsExtra = false;
                npc.SetAway(false);
            }
            extras = Array.Empty<NpcController>();
            player.Unlock();
            IsPlaying = false;
            done?.Invoke();
        }

        void Update()
        {
            if (!IsPlaying) return;
            // no pega-pega quem manda é o jogador, e Esc abre a pausa
            skipping |= !chasing && Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame;
            // parados, piscam e olham para onde o roteiro mandou; quem anda se anima no próprio passo
            foreach (var actor in actors.Values) if (!actor.IsWalking) actor.View.Tick(Vector2.zero, actor.Look, Time.deltaTime);
            foreach (var npc in extras) if (!npc.IsPuppet) npc.MakeRoom(Crowds);
        }

        void LateUpdate()
        {
            if (!IsPlaying) return;
            if (followed != null) view.Focus = Find(followed).Body.position;
            if (Line.Length > 0 && !stage.IsOpen) PlaceBubble();
        }

        // ---------------------------------------------------------------- pessoas
        /// <summary>Quem não é da cena para onde está e sai das marcas dela.</summary>
        void GatherExtras(IReadOnlyList<SceneStep> steps)
        {
            marks.Clear();
            foreach (var step in steps) if (step.Kind is StepKind.Place or StepKind.Walk) marks.Add(PointOf(step));
            marks.Add(player.transform.position);
            extras = FindObjectsByType<NpcController>(FindObjectsSortMode.None);
            foreach (var npc in extras) npc.IsExtra = true;
        }

        bool Crowds(Vector2 point) => marks.Any(m => IsTooClose(point, m)) || actors.Values.Any(a => IsTooClose(point, a.Body.position));

        static bool IsTooClose(Vector2 point, Vector2 mark) => Mathf.Abs(point.x - mark.x) < RoomBeside && point.y - mark.y < RoomBehind && mark.y - point.y < RoomInFront;

        Actor Find(string name)
        {
            if (actors.TryGetValue(name, out var known)) return known;
            Actor actor;
            if (name == HeroActor)
            {
                actor = new Actor { Name = player.HeroName, Body = player.transform, Physics = player.GetComponent<Rigidbody2D>(), View = player.GetComponent<CharacterView>(), Voice = player.Appearance.Feminine ? 1.16f : 0.92f, Head = 1.75f };
                player.IsPuppet = true;
                Loosen(actor, false);
            }
            else
            {
                var npc = FindObjectsByType<NpcController>(FindObjectsSortMode.None).First(n => string.Equals(n.name, name, StringComparison.OrdinalIgnoreCase));
                npc.IsPuppet = true;
                npc.StepOut();
                var data = npc.Talker.Dialogue;
                actor = new Actor { Name = data.SpeakerName, Body = npc.transform, Physics = npc.GetComponent<Rigidbody2D>(), View = npc.GetComponent<CharacterView>(), Npc = npc, Voice = data.Voice, Head = data.Voice > 1.4f ? 1.45f : 1.75f };
            }
            actor.Look = actor.View.Facing.Direction;
            actor.Origin = actor.Npc != null && actor.Npc.Post is { } post ? post : actor.Body.position;
            return actors[name] = actor;
        }

        /// <summary>Em cena, o herói é fixo como os moradores: quem estiver no caminho não o empurra. Fora dela, volta a esbarrar.</summary>
        static void Loosen(Actor hero, bool loose)
        {
            hero.Physics.linearVelocity = Vector2.zero;
            hero.Physics.bodyType = loose ? RigidbodyType2D.Dynamic : RigidbodyType2D.Kinematic;
        }

        void Free(Actor actor)
        {
            if (actor.Npc == null)
            {
                player.IsPuppet = false;
                Loosen(actor, true);
                return;
            }
            actor.Npc.IsPuppet = false;
            if (actor.Npc.IsFamily && actor.Npc.Resume()) return;
            // quem veio de outro mapa não tem caminho a pé: some de cena e aparece onde estava
            if (Vector2.Distance(actor.Origin, actor.Body.position) > AnotherMap) Put(actor, actor.Origin);
            // quem tem rotina caminha de volta a ela; quem mora na cena, como a Lina, só volta se saiu do lugar dela
            if (!actor.Npc.Resume() && Vector2.Distance(actor.Origin, actor.Body.position) > FarFromHome) Put(actor, actor.Origin);
        }

        /// <summary>Esta pessoa está em cena agora?</summary>
        public bool Directs(NpcController npc) => IsPlaying && actors.Values.Any(a => a.Npc == npc);

        Vector2 PointOf(SceneStep step)
        {
            var space = Array.Find(spaces, s => s.key == step.Space);
            if (space.key == null) throw new InvalidOperationException($"Cenas.txt, linha {step.Line}: não conheço o lugar {step.Space}");
            return space.corner + new Vector2(step.X, -step.Y) * space.unit;
        }

        /// <summary>Entende um ponto escrito como a:36,15.5. Falso quando é o nome de um objeto.</summary>
        public bool TryPoint(string text, out Vector2 point)
        {
            point = default;
            var parts = text.Split(':', ',');
            if (parts.Length != 3) return false;
            var space = Array.Find(spaces, s => s.key == parts[0]);
            if (space.key == null) return false;
            var culture = System.Globalization.CultureInfo.InvariantCulture;
            point = space.corner + new Vector2(float.Parse(parts[1], culture), -float.Parse(parts[2], culture)) * space.unit;
            return true;
        }

        static Vector2 LookOf(string side) => side switch
        {
            "norte" => Vector2.up, "leste" => Vector2.right, "oeste" => Vector2.left, "nordeste" => new Vector2(1f, 1f), "noroeste" => new Vector2(-1f, 1f), "sudeste" => new Vector2(1f, -1f), "sudoeste" => new Vector2(-1f, -1f), _ => Vector2.down
        };

        static void Put(Actor actor, Vector2 place)
        {
            actor.Body.position = place;
            actor.Physics.position = place;
            actor.Physics.linearVelocity = Vector2.zero;
        }

        // ---------------------------------------------------------------- ações
        IEnumerator Perform(SceneStep step)
        {
            // a caixa que abriu só para a fala sai da frente quando a cena se mexe
            if (openedForLine && step.Kind is StepKind.Walk or StepKind.Place or StepKind.Camera or StepKind.Dark or StepKind.Glimpse or StepKind.Carry or StepKind.Title or StepKind.Game or StepKind.Hammer or StepKind.Net or StepKind.Chase or StepKind.Snuff or StepKind.Stage)
            {
                openedForLine = false;
                stage.Close();
            }
            switch (step.Kind)
            {
                case StepKind.Say: yield return Say(step); break;
                case StepKind.Place:
                    Put(Find(step.Actor), PointOf(step));
                    if (step.Target != null) Find(step.Actor).Look = LookOf(step.Target);
                    break;
                case StepKind.Walk: yield return Walk(Find(step.Actor), PointOf(step), step.Number); break;
                case StepKind.Turn: Find(step.Actor).Look = step.Target is HeroActor || actors.ContainsKey(step.Target) ? (Vector2)(Find(step.Target).Body.position - Find(step.Actor).Body.position) : LookOf(step.Target); break;
                case StepKind.Wait: yield return Pause(step.Number); break;
                case StepKind.Camera: yield return Glide(PointOf(step), step.Number); break;
                case StepKind.Follow: followed = step.Actor; break;
                case StepKind.Sound: if (!skipping) SoundPlayer.Play((Sfx)Enum.Parse(typeof(Sfx), step.Target)); break;
                case StepKind.Emote: if (!skipping) ShowEmote(Find(step.Actor), step.Target); break;
                case StepKind.Glimpse: yield return Glimpse(step.Target, step.Number); break;
                case StepKind.Dark: yield return Cover(1f); break;
                case StepKind.Bright: yield return Cover(0f); break;
                case StepKind.Hour: time.Clock.SetHour(step.Number); break;
                case StepKind.Carry: GameObject.Find(step.Target.Replace('_', ' ')).transform.position = PointOf(step); break;
                case StepKind.Give: bag.Deliver(step.Target, (int)step.Number); break;
                case StepKind.Take: bag.TakeAway(step.Target, (int)step.Number); break;
                case StepKind.Pay: player.Inventory.Wallet.Add((int)step.Number); SoundPlayer.Play(Sfx.Coins); break;
                case StepKind.Remember: player.Story.Add(step.Target); break;
                case StepKind.Pass: time.Clock.SetHour(time.Clock.Hour + step.Number); break;
                case StepKind.Dawn: time.SleepUntilMorning(); break;
                case StepKind.Title: yield return ShowTitle(step.Text); break;
                case StepKind.Silence: music.Hush(step.Number); break;
                case StepKind.Empty:
                    foreach (var npc in extras) if (!npc.IsPuppet) npc.SetAway(true);
                    break;
                case StepKind.Relight: foreach (var glow in Glows()) glow.Snuff(false); break;
                case StepKind.Snuff: yield return SnuffAround(step.X, step.Number); break;
                case StepKind.Game: yield return SkipRope(step.Target); break;
                case StepKind.Chase: yield return Chase(step.Target); break;
                case StepKind.Hammer: yield return HammerIron(step.Target); break;
                case StepKind.Net: yield return PullNet(step.Target); break;
                case StepKind.Stage: if (!skipping || step.Target.Length == 0) stage.Open(step.Target); break;
            }
        }

        IEnumerator Pause(float seconds)
        {
            for (float t = 0f; t < seconds && !skipping; t += Time.deltaTime) yield return null;
        }

        /// <summary>Anda até um ponto, dando a volta no que estiver no meio. Se algo der errado no caminho, chega assim mesmo: a cena nunca espera para sempre.</summary>
        IEnumerator Walk(Actor actor, Vector2 goal, float speed)
        {
            moving++;
            actor.IsWalking = true;
            // conta o caminho por conta própria: se algo empurrar o corpo, ele ainda chega
            Vector2 here = actor.Body.position;
            if (Vector2.Distance(here, goal) > AnotherMap) here = goal; // estava em outro mapa: não atravessa o vazio a pé
            var route = skipping || here == goal ? new List<Vector2>() : WayFinder.Route(here, goal);
            float length = 0f;
            for (int i = 0; i < route.Count; i++) length += Vector2.Distance(i == 0 ? here : route[i - 1], route[i]);
            float limit = Time.time + length / Mathf.Max(0.1f, speed) * 1.5f + 2f;
            foreach (var point in route)
                while (!skipping && Time.time < limit && (here - point).sqrMagnitude > 0.0004f)
                {
                    var way = point - here;
                    here = Vector2.MoveTowards(here, point, speed * Time.deltaTime);
                    actor.Look = way;
                    Put(actor, here);
                    actor.View.Tick(way.normalized * speed, way, Time.deltaTime);
                    yield return null;
                }
            Put(actor, goal);
            actor.IsWalking = false;
            moving--;
        }

        IEnumerator Glide(Vector2 goal, float seconds)
        {
            followed = null;
            Vector2 from = view.Focus ?? player.transform.position;
            for (float t = 0f; t < seconds && !skipping; t += Time.deltaTime)
            {
                view.Focus = Vector2.Lerp(from, goal, Mathf.SmoothStep(0f, 1f, t / seconds));
                yield return null;
            }
            view.Focus = goal;
        }

        /// <summary>Algo que aparece só por um instante, como uma luz em uma janela vazia.</summary>
        IEnumerator Glimpse(string what, float seconds)
        {
            var image = GameObject.Find(what.Replace('_', ' ')).GetComponent<SpriteRenderer>();
            var before = image.color;
            image.color = Color.white;
            yield return Pause(seconds);
            image.color = before;
        }

        IEnumerator Cover(float target)
        {
            float value = 1f - target;
            while (!skipping && !Mathf.Approximately(value, target))
            {
                value = Mathf.MoveTowards(value, target, Time.deltaTime / 0.7f);
                cover.style.opacity = value;
                yield return null;
            }
            cover.style.opacity = target;
        }

        void ShowEmote(Actor actor, string emote)
        {
            var sprite = Array.Find(emotes, e => e.name == emote);
            if (sprite != null) FloatingIcon.Show(sprite, (Vector2)actor.Body.position + Vector2.up * (actor.Head - 0.3f));
        }

        // ---------------------------------------------------------------- balões
        static bool WantsNext() => Keyboard.current != null && (Keyboard.current.eKey.wasPressedThisFrame || Keyboard.current.spaceKey.wasPressedThisFrame || Keyboard.current.enterKey.wasPressedThisFrame) || Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame;

        /// <summary>Letreiro sobre a tela, com tempo para ler. Aparece mesmo para quem pulou a cena.</summary>
        IEnumerator ShowTitle(string words)
        {
            title.text = words;
            title.AddToClassList("showing");
            yield return new WaitForSeconds(TitleSeconds);
            title.RemoveFromClassList("showing");
            yield return new WaitForSeconds(0.7f);
        }

        static NightGlow[] Glows() => FindObjectsByType<NightGlow>(FindObjectsSortMode.None);

        /// <summary>Os lampiões se apagam um a um, dos mais longe para os mais perto.</summary>
        IEnumerator SnuffAround(float radius, float interval)
        {
            Vector2 center = player.transform.position;
            foreach (var glow in Glows().Where(g => g.IsLit && Vector2.Distance(g.transform.position, center) < radius).OrderByDescending(g => Vector2.Distance(g.transform.position, center)).ToArray())
            {
                glow.Snuff(true);
                yield return Pause(interval);
            }
        }

        /// <summary>As crianças batem a corda, e o Miguel conta em voz alta.</summary>
        IEnumerator SkipRope(string goodMark)
        {
            if (skipping) yield break;
            var hero = Find(HeroActor);
            var caller = Find("miguel");
            yield return rope.Play(hero.Body.position, p => Put(hero, p), n => Shout(caller, n.ToString()), () => skipping, n =>
            {
                if (n >= RopeGame.Good) player.Story.Add(goodMark);
            });
            Hide();
        }

        /// <summary>Na bigorna: o ferreiro bate, o jogador responde, e o Rowan conta.</summary>
        IEnumerator HammerIron(string goodMark)
        {
            if (skipping) yield break;
            Actor hero = Find(HeroActor), smith = Find("garrick"), caller = Find("rowan");
            var frames = player.Appearance.WeaponFrames(Items.WeaponStyle.Hammer);
            Vector2 stand = smith.Body.position;
            yield return hammer.Play(
                raised => Put(smith, stand + Vector2.up * (raised ? 0.0625f : 0f)),
                frame => { if (frame < 0) hero.View.ClearOverride(); else hero.View.Override(frames[Combat.HeroCombat.FrameIndex(0, hero.View.Facing.View, frame)]); },
                words => Shout(caller, words), () => skipping,
                n => { if (n >= HammerGame.Good) player.Story.Add(goodMark); });
            Put(smith, stand);
            hero.View.ClearOverride();
            Hide();
        }

        /// <summary>No trapiche: o Otávio solta, o jogador puxa, e a Marina conta. O anel fecha na boia, à frente dos dois.</summary>
        IEnumerator PullNet(string goodMark)
        {
            if (skipping) yield break;
            Actor hero = Find(HeroActor), fisher = Find("otavio"), caller = Find("marina");
            Vector2 stand = fisher.Body.position, mine = hero.Body.position, anvil = hammer.transform.position;
            hammer.transform.position = (stand + mine) / 2f + new Vector2(0f, 1.3f);
            yield return hammer.Play(
                loose => Put(fisher, stand + Vector2.left * (loose ? 0.0625f : 0f)),
                frame => Put(hero, mine + Vector2.right * (frame < 0 ? 0f : 0.125f)),
                words => Shout(caller, words), () => skipping,
                n => { if (n >= HammerGame.Good) player.Story.Add(goodMark); }, iron: false);
            hammer.transform.position = anvil;
            Put(fisher, stand);
            Put(hero, mine);
            Hide();
        }

        // a volta da praça, pelas mesmas ruas dos moradores
        static readonly string[] SquareRing = { "a:42,40.7", "a:37.4,37.2", "a:42.1,33.4", "a:46.6,37.2" };

        /// <summary>O Miguel foge pela praça, e o jogador corre atrás com os controles de sempre.</summary>
        IEnumerator Chase(string caughtMark)
        {
            if (skipping) yield break;
            Actor hero = Find(HeroActor), runner = Find("miguel");
            var ring = Array.ConvertAll(SquareRing, p => TryPoint(p, out var point) ? point : default);
            chasing = hero.IsWalking = runner.IsWalking = true;
            var before = followed;
            followed = null;
            view.Focus = null;
            player.IsPuppet = false;
            Loosen(hero, true);
            player.Unlock();
            yield return new ChaseGame(ring, runner.Body.position, hero.Body.position).Play(() => runner.Body.position, () => hero.Body.position, () => player.IsLocked, (place, pace) =>
            {
                Put(runner, place);
                runner.View.Tick(pace, pace == Vector2.zero ? hero.Body.position - runner.Body.position : pace, Time.deltaTime);
            }, () =>
            {
                SoundPlayer.Play(Sfx.Dodge);
                ShowEmote(runner, "nota");
            }, caught =>
            {
                if (caught) player.Story.Add(caughtMark);
            });
            player.Lock();
            player.IsPuppet = true;
            Loosen(hero, false);
            chasing = hero.IsWalking = runner.IsWalking = false;
            hero.Physics.linearVelocity = Vector2.zero;
            followed = before;
            runner.Look = hero.Body.position - runner.Body.position;
            hero.Look = -runner.Look;
        }

        void Shout(Actor actor, string words)
        {
            current = actor;
            speaker.text = Speaker = actor.Name;
            text.text = Line = words;
            bubble.style.display = tail.style.display = DisplayStyle.Flex;
            arrow.style.visibility = Visibility.Hidden;
        }

        IEnumerator Say(SceneStep step)
        {
            if (skipping) yield break;
            // no quadro, fala também quem só existe na lembrança
            if (!stage.IsOpen)
            {
                stage.Open(SceneStage.Talk);
                openedForLine = true;
            }
            bool onStage = stage.IsOpen, onlyVoice = stage.TryFace(step.Actor, out var face) && face.voice > 0f;
            var actor = onlyVoice ? null : Find(step.Actor);
            float tone = onlyVoice ? face.voice : actor.Voice;
            if (!onlyVoice) current = actor;
            Speaker = onlyVoice ? face.shownName : actor.Name;
            Line = TextTokens.Fill(step.Text, player.HeroName, player.Appearance.Feminine);
            if (onStage)
            {
                stage.Speak(step.Actor, Speaker, step.Mood);
                stage.Wait(false);
            }
            else
            {
                speaker.text = Speaker;
                bubble.style.display = tail.style.display = DisplayStyle.Flex;
                arrow.style.visibility = Visibility.Hidden;
            }
            float shown = 0f, nextSyllable = 0f;
            int spoken = 0;
            yield return null; // o aperto que fechou o balão anterior não pode adiantar este
            while (!skipping && shown < Line.Length)
            {
                shown = WantsNext() ? Line.Length : shown + Time.deltaTime * LettersPerSecond * Settings.GameSettings.DialogueSpeedFactor;
                int visible = Mathf.Min(Line.Length, (int)shown);
                string written = visible >= Line.Length ? Line : Line[..visible] + "<alpha=#00>" + Line[visible..];
                if (onStage) stage.Write(written);
                else text.text = written;
                if (visible < Line.Length && Time.time >= nextSyllable)
                    for (int i = spoken; i < visible; i++)
                    {
                        if (!Speech.StartsSyllable(Line, i)) continue;
                        nextSyllable = Time.time + SyllableGap;
                        SoundPlayer.Play(Sfx.Talk, 1f, tone * Speech.ToneAt(Line, i));
                        break;
                    }
                spoken = visible;
                yield return null;
            }
            if (onStage) stage.Wait(true);
            else arrow.style.visibility = Visibility.Visible;
            while (!skipping && !WantsNext()) yield return null;
            if (onStage) stage.Wait(false);
            HideBubble();
        }

        Actor current;

        /// <summary>O balão fica sobre a cabeça e nunca sai da tela; a ponta continua apontando para quem fala.</summary>
        void PlaceBubble()
        {
            Vector2 head = PanelPoint((Vector2)current.Body.position + Vector2.up * current.Head);
            float width = bubble.resolvedStyle.width, height = bubble.resolvedStyle.height;
            if (float.IsNaN(width) || width <= 0f) return;
            float left = Mathf.Clamp(head.x - width / 2f, ScreenEdge, ReferenceWidth - ScreenEdge - width), top = Mathf.Max(44f, head.y - height - BubbleGap);
            bubble.style.left = Mathf.Round(left);
            bubble.style.top = Mathf.Round(top);
            tail.style.left = Mathf.Round(Mathf.Clamp(head.x - 5f, left + 6f, left + width - 16f));
            tail.style.top = Mathf.Round(top + height - 2f);
        }

        /// <summary>De um ponto do mundo para a tela. Refaz a conta da câmera de pixel, que amplia em passos inteiros.</summary>
        Vector2 PanelPoint(Vector2 world)
        {
            var target = Camera.main.targetTexture;
            float wide = target != null ? target.width : Screen.width, tall = target != null ? target.height : Screen.height;
            float zoom = Mathf.Max(1, Mathf.Floor(Mathf.Min(wide / ReferenceWidth, tall / ReferenceHeight)));
            Vector2 offset = (world - (Vector2)Camera.main.transform.position) * (32f * zoom);
            float scale = Mathf.Min(wide / ReferenceWidth, tall / ReferenceHeight);
            return new Vector2(ReferenceWidth / 2f + offset.x / scale, ReferenceHeight / 2f - offset.y / scale);
        }

        void HideBubble()
        {
            Line = Speaker = string.Empty;
            bubble.style.display = tail.style.display = DisplayStyle.None;
        }

        void Hide()
        {
            HideBubble();
            choices.style.display = DisplayStyle.None;
        }

        // ---------------------------------------------------------------- escolhas
        IEnumerator Ask(SceneStep step)
        {
            answered = false;
            answer = step.Options[0].target;
            // quem pula a cena não pula a decisão
            if (skipping) skipping = false;
            choices.Clear();
            for (int i = 0; i < step.Options.Count; i++)
            {
                var (words, target) = step.Options[i];
                var button = new Button(() => Answer(target)) { name = "choice-" + (i + 1), text = $"{i + 1}. " + TextTokens.Fill(words, player.HeroName, player.Appearance.Feminine) };
                button.AddToClassList("wood-button");
                button.AddToClassList("choice");
                choices.Add(button);
            }
            // com a caixa escura aberta, as respostas ficam acima dela, sem tapar a pergunta
            choices.EnableInClassList("above-stage", stage.IsOpen);
            choices.style.display = DisplayStyle.Flex;
            yield return null;
            choices[0].Focus();
            while (!answered)
            {
                for (int i = 0; i < step.Options.Count && Keyboard.current != null; i++)
                    if (Keyboard.current[Key.Digit1 + i].wasPressedThisFrame) Answer(step.Options[i].target);
                yield return null;
            }
            choices.style.display = DisplayStyle.None;
            if (step.Target != null) player.Story.Add(ChoicePrefix + step.Target + "=" + answer);
        }

        /// <summary>Uma escolha rápida, fora de cena. Não fica guardada na história.</summary>
        public void Choose((string words, string id)[] options, Action<string> done)
        {
            if (!IsPlaying) StartCoroutine(Offer(options, done));
        }

        IEnumerator Offer((string, string)[] options, Action<string> done)
        {
            IsPlaying = true;
            skipping = false;
            player.Lock();
            yield return null; // a tecla que abriu não pode escolher
            yield return Ask(new SceneStep { Kind = StepKind.Ask, Options = options.ToList() });
            player.Unlock();
            IsPlaying = false;
            yield return null;
            yield return null;
            done(answer);
        }

        void Answer(string target)
        {
            answer = target;
            answered = true;
        }
    }
}
