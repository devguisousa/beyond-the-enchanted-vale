using System;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using EnchantedVale.Relations;
using EnchantedVale.Saving;
using EnchantedVale.Settings;
using EnchantedVale.Sound;
using EnchantedVale.Story;
using EnchantedVale.World;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.Inner
{
    /// <summary>
    /// Liga a mente do protagonista ao jogo: o que ele vive mexe com ela, e ela devolve pensamentos, pesadelos e o que amanhece
    /// fora do lugar em casa. Sons e vultos perguntam a ela se hoje cabem. Só existe na história.
    /// </summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class InnerLife : MonoBehaviour
    {
        /// <summary>Algo de casa que amanhece errado, e volta ao lugar quando ele sai, sem ninguém comentar.</summary>
        [Serializable]
        struct Misplaced
        {
            public Feeling feeling;
            public GameObject shown;
            [Tooltip("O que some enquanto isso. Pode ficar vazio.")] public GameObject hidden;
            [Tooltip("Só depois desta marca.")] public string from;
            [Tooltip("A pessoa não pode estar em cima dele quando ele aparece.")] public bool isSolid;
        }

        const string Lina = "LinaFirstMeeting", LinaTaken = "LinaLevada", LinaBack = "LinaVolta", Home = "casa", Seen = "Cena:";
        /// <summary>O capítulo 1 é acolhedor: até ele acabar, nada mente, nada amanhece errado e não há pesadelo.</summary>
        const string Settled = "Capitulo:2";
        const string DreamOfLina = "pesadelo_lina";
        const float FirstThought = 40f, BetweenThoughts = 110f, QuietAfterStrange = 45f, ShortestRead = 2.6f, SecondsPerLetter = 0.065f, NightAbove = 0.6f, ElbowRoom = 0.85f;
        const int ThoughtsPerDay = 4;
        const double LongestStep = 5; // dormir ou adiantar o relógio não é ficar no escuro

        [SerializeField] TextAsset script;
        [SerializeField] PlayerController player;
        [SerializeField] GameTime time;
        [SerializeField] MusicDirector places;
        [SerializeField] Misplaced[] atHome;

        MindBook book;
        MindState mind;
        SceneDirector director;
        DialogueBox talk;
        Label label;
        float nextThought, hideAt, nextCheck;
        double lastMinute;
        int today, met, thoughtsToday;
        bool hadScene, lied, stale = true;
        DialogueData talkingTo;
        GameObject wrong, missing;

        /// <summary>O que está passando pela cabeça dele agora, ou vazio.</summary>
        public string Thinking { get; private set; } = string.Empty;
        /// <summary>O que está fora do lugar em casa, ou vazio.</summary>
        public string WrongAtHome => wrong == null ? string.Empty : wrong.name;

        bool IsLinaGone => player.Story.Has(LinaTaken) && !player.Story.Has(LinaBack);

        void Awake()
        {
            book = MindBook.Parse(script.text);
            mind = player.Mind;
            mind.IsAwake = enabled = GameSession.IsStory;
        }

        void Start()
        {
            director = GetComponent<SceneDirector>();
            talk = FindFirstObjectByType<DialogueBox>();
            label = GetComponent<UIDocument>().rootVisualElement.Q<Label>("thought");
            mind.Today = today = time.Clock.Day;
            lastMinute = time.Clock.ElapsedMinutes;
            nextThought = Time.time + FirstThought;
            // quem carregou um jogo já esteve com essas pessoas: não conta de novo
            met = MeetingsOn(today);
            var combat = player.GetComponent<HeroCombat>();
            combat.Fell += mind.Fainted;
            combat.Ate += mind.Ate;
            mind.Unsettled += KeepQuiet;
            player.Story.Changed += Reweigh;
            time.DayStarted += Dawn;
        }

        void OnDestroy()
        {
            if (mind == null || player == null || label == null) return;
            var combat = player.GetComponent<HeroCombat>();
            combat.Fell -= mind.Fainted;
            combat.Ate -= mind.Ate;
            mind.Unsettled -= KeepQuiet;
            player.Story.Changed -= Reweigh;
            time.DayStarted -= Dawn;
        }

        void Reweigh() => stale = true;

        /// <summary>O detalhe estranho não tem comentário, nem dentro da cabeça dele.</summary>
        void KeepQuiet()
        {
            nextThought = Mathf.Max(nextThought, Time.time + QuietAfterStrange);
            Hide();
        }

        void Weigh()
        {
            stale = false;
            foreach (Feeling feeling in Enum.GetValues(typeof(Feeling))) mind.Weigh(feeling, book.WeightOf(feeling, player.Story.Has));
        }

        void Update()
        {
            if (stale) Weigh();
            if (director.IsPlaying) hadScene = true;
            if (Thinking.Length > 0 && (Time.time > hideAt || director.IsPlaying)) Hide();
            Listen();
            if (Time.time < nextCheck) return;
            nextCheck = Time.time + 0.5f;
            Feel();
            if (wrong != null && places.PlaceAt(player.transform.position) != Home) SetRight();
            if (Time.time >= nextThought && player.CanAct && !places.IsFightOn) Think(string.Empty);
        }

        // ---------------------------------------------------------------- o que ele vive
        void Feel()
        {
            double step = time.Clock.ElapsedMinutes - lastMinute;
            lastMinute = time.Clock.ElapsedMinutes;
            if (step is > 0 and <= LongestStep && places.OdditiesHere().Length > 0) mind.StayInTheDark(step);
            int now = MeetingsOn(today);
            if (now > met) mind.Met(now - met);
            met = now;
        }

        int MeetingsOn(int day) => player.Relations.ToArray().Sum(p => TimesWith(p, day) * (p.person == Lina ? 2 : 1));
        static int TimesWith(RelationRecord p, int day) => (p.lastTalkDay == day ? 1 : 0) + (p.lastCompanyDay == day ? 1 : 0) + (p.lastGiftDay == day ? 1 : 0);

        void Dawn(int day)
        {
            Weigh();
            int company = player.Relations.ToArray().Count(p => TimesWith(p, today) > 0) + (hadScene ? 1 : 0);
            // a noite que a história conta também é uma noite dormida
            mind.Dawn(day, company, mind.SleptHome || director.IsPlaying);
            today = day;
            (met, thoughtsToday, hadScene) = (0, 0, false);
            SetRight();
            if (mind.SleptHome && player.Story.Has(Settled) && mind.TakesHomeTurn()) Misplace();
            mind.SleptHome = false;
        }

        // ---------------------------------------------------------------- a casa
        void Misplace()
        {
            foreach (var thing in atHome)
            {
                if (thing.feeling != mind.Strongest || thing.from.Length > 0 && !player.Story.Has(thing.from)) continue;
                if (thing.isSolid && Vector2.Distance(thing.shown.transform.position, player.transform.position) < ElbowRoom) continue;
                (wrong, missing) = (thing.shown, thing.hidden);
                wrong.SetActive(true);
                if (missing != null) missing.SetActive(false);
                mind.Unsettle();
                return;
            }
        }

        void SetRight()
        {
            if (wrong == null) return;
            wrong.SetActive(false);
            if (missing != null) missing.SetActive(true);
            wrong = missing = null;
        }

        // ---------------------------------------------------------------- pesadelos
        /// <summary>Deitou para dormir. Verdadeiro quando a noite não vai ser tranquila: o que vem depois espera o pesadelo.</summary>
        public bool TryDream(Action after)
        {
            if (!enabled || !GameSettings.Scenes || director.IsPlaying || !player.Story.Has(Settled)) return false;
            if (stale) Weigh();
            if (mind.Nightmare is not { } feeling) return false;
            string own = feeling switch { Feeling.Fear => "pesadelo_medo", Feeling.Guilt => "pesadelo_culpa", _ => "pesadelo_solidao" };
            string dream = IsLinaGone && !player.Story.Has(Seen + DreamOfLina) ? DreamOfLina : own;
            // sem ela em casa, a vila vazia já não é sonho
            if (player.Story.Has(Seen + dream) || IsLinaGone && dream == "pesadelo_solidao") return false;
            player.Story.Add(Seen + dream);
            SetRight();
            mind.Dreamed();
            director.Play(dream, after);
            return true;
        }

        // ---------------------------------------------------------------- pensamentos
        /// <summary>Quem puxa conversa também faz ele pensar.</summary>
        void Listen()
        {
            var with = talk.IsOpen ? talk.With : null;
            if (with == talkingTo) return;
            talkingTo = with;
            if (with != null && with.IsPerson) Think(with.Id);
        }

        void Think(string with)
        {
            nextThought = Mathf.Max(nextThought, Time.time + 5f);
            if (thoughtsToday >= ThoughtsPerDay || Thinking.Length > 0) return;
            bool night = DayLighting.DarknessAt(time.Clock.Hour) > NightAbove;
            var thought = book.Next(mind, places.PlaceAt(player.transform.position), with, night, player.Story.Has(Settled), lied, player.Story.Has);
            if (thought == null) return;
            mind.Think(thought.Id);
            thoughtsToday++;
            lied = thought.Lies;
            Thinking = label.text = TextTokens.Fill(thought.Text, player.HeroName, player.Appearance != null && player.Appearance.Feminine);
            label.AddToClassList("showing");
            hideAt = Time.time + ShortestRead + Thinking.Length * SecondsPerLetter;
            nextThought = hideAt + BetweenThoughts;
        }

        void Hide()
        {
            Thinking = string.Empty;
            label.RemoveFromClassList("showing");
        }
    }
}
