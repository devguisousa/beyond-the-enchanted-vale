using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.Sound;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>
    /// Leva a história adiante: percebe o que aconteceu, toca o encontro certo e diz qual é o objetivo de agora. Só existe na história.
    /// </summary>
    public sealed class QuestLog : MonoBehaviour
    {
        const string PlacePrefix = "Lugar:", FirstDawn = "primeira_manha", Beginning = "inicio";

        [SerializeField] TextAsset script;
        [SerializeField] PlayerController player;
        [SerializeField] SceneDirector director;
        [SerializeField] GameTime time;
        [SerializeField] MusicDirector places;
        [SerializeField] GameCatalog catalog;

        readonly Dictionary<string, Transform> spots = new();
        readonly Dictionary<string, string> goals = new();
        QuestBook book;
        string region;
        bool isDirty = true;

        public QuestBook Book => book;
        /// <summary>Um objetivo mudou: a missão e o texto novo, ou nulo quando ela acabou.</summary>
        public event Action<string, string> GoalChanged;

        bool Has(string mark) => player.Story.Has(mark);
        int CountOf(string item) => player.Inventory.Items.CountOf(catalog.Item(item));

        void Awake()
        {
            book = QuestBook.Parse(script.text);
            enabled = GameSession.IsStory;
        }

        void Start()
        {
            // jogo salvo antes de existirem missões: quem já dormiu na casa não volta à primeira noite
            player.Story.Add(Beginning);
            if (time.Clock.Day > 1) player.Story.Add(FirstDawn);
            DialogueTrigger.Interceptor = TryMeet;
            DialogueTrigger.Awaited = IsAwaited;
            time.DayStarted += Dawn;
            player.Story.Changed += Touch;
            player.Inventory.Items.Changed += Touch;
        }

        void OnDestroy()
        {
            if (DialogueTrigger.Interceptor == TryMeet) DialogueTrigger.Interceptor = null;
            if (DialogueTrigger.Awaited == IsAwaited) DialogueTrigger.Awaited = null;
            time.DayStarted -= Dawn;
            if (player == null) return;
            player.Story.Changed -= Touch;
            player.Inventory.Items.Changed -= Touch;
        }

        void Touch() => isDirty = true;

        /// <summary>Uma marca por vez dependeria da ordem do arquivo: primeiro vê quais valem, depois guarda todas.</summary>
        void Dawn(int day)
        {
            foreach (var meeting in book.Meetings.Where(m => m.Kind == MeetingKind.Dawn && m.Allows(Has)).ToArray()) player.Story.Add(meeting.Target);
        }

        bool IsAwaited(DialogueTrigger trigger) => book.Meetings.Any(m => m.Kind == MeetingKind.Talk && m.Target == trigger.Dialogue.Id && IsReady(m));

        bool TryMeet(DialogueTrigger trigger, PlayerController hero)
        {
            var id = trigger.Dialogue.Id;
            foreach (var meeting in book.Meetings)
            {
                if (meeting.Kind is not (MeetingKind.Talk or MeetingKind.Always) || meeting.Target != id || !IsReady(meeting)) continue;
                Play(meeting);
                return true;
            }
            return false;
        }

        /// <summary>Deitou na cama. Verdadeiro quando a noite tem outros planos.</summary>
        public bool TrySleep()
        {
            var meeting = enabled ? book.Meetings.FirstOrDefault(m => m.Kind == MeetingKind.Sleep && IsReady(m)) : null;
            if (meeting != null) Play(meeting);
            return meeting != null;
        }

        bool IsReady(Meeting meeting) =>
            (meeting.Kind == MeetingKind.Always || !Has(QuestBook.ScenePrefix + meeting.Scene)) && meeting.Allows(Has) && meeting.Items.All(i => CountOf(i.item) >= i.count);

        void Play(Meeting meeting)
        {
            if (director.IsPlaying) return; // sem isso, a marca ficaria guardada sem a cena ter acontecido
            if (meeting.Kind != MeetingKind.Always) player.Story.Add(QuestBook.ScenePrefix + meeting.Scene);
            director.Play(meeting.Scene);
        }

        void Update()
        {
            if (director.IsPlaying) return;
            var here = Places.RegionOf(places.PlaceAt(player.transform.position));
            if (here != null && here != region) player.Story.Add(PlacePrefix + (region = here));
            if (player.CanAct) MeetNearby();
            if (isDirty && player.CanAct) Refresh();
        }

        void MeetNearby()
        {
            float hour = time.Clock.Hour;
            foreach (var meeting in book.Meetings)
            {
                if (meeting.Kind == MeetingKind.When && Has(meeting.Target) && IsReady(meeting))
                {
                    Play(meeting);
                    return;
                }
                if (meeting.Kind != MeetingKind.Near || hour < meeting.FromHour || hour >= meeting.ToHour || !IsReady(meeting)) continue;
                if (Vector2.Distance(PlaceOf(meeting.Target), player.transform.position) > meeting.Radius) continue;
                if (!director.IsCastHere(meeting.Scene)) continue;
                Play(meeting);
                return;
            }
        }

        Vector2 PlaceOf(string target) => director.TryPoint(target, out var point) ? point : SpotOf(target).position;

        Transform SpotOf(string name)
        {
            if (!spots.TryGetValue(name, out var spot)) spots[name] = spot = GameObject.Find(name).transform;
            return spot;
        }

        /// <summary>Compara os objetivos de agora com os de antes e avisa o que mudou.</summary>
        void Refresh()
        {
            isDirty = false;
            foreach (var quest in book.Quests)
            {
                var goal = GoalOf(quest);
                goals.TryGetValue(quest.Id, out var before);
                if (goal == before) continue;
                goals[quest.Id] = goal;
                GoalChanged?.Invoke(quest.Id, goal);
            }
        }

        /// <summary>O objetivo de agora, ou nulo se a missão não começou ou já acabou.</summary>
        public string GoalOf(Quest quest)
        {
            if (!quest.HasStarted(Has)) return null;
            int now = quest.StepNow(Has);
            return now < quest.Steps.Count ? QuestBook.Fill(quest.Steps[now], Has, CountOf) : null;
        }

        /// <summary>O que o jogador respondeu em um passo do diário, ou nulo.</summary>
        public string AnswerOf(QuestStep step) => step.Options.Where(o => Has(step.AnswerMark(o.id))).Select(o => o.text).FirstOrDefault();

        /// <summary>O passo de agora, se ele espera uma resposta no diário.</summary>
        public QuestStep Asking(Quest quest)
        {
            int now = quest.HasStarted(Has) ? quest.StepNow(Has) : quest.Steps.Count;
            return now < quest.Steps.Count && quest.Steps[now].Options.Count > 0 ? quest.Steps[now] : null;
        }

        public void Answer(QuestStep step, string id)
        {
            player.Story.Add(step.AnswerMark(id));
            player.Story.Add(step.Marks[0]);
        }

        /// <summary>O que está escrito no diário: missões em andamento primeiro, as mais novas no alto.</summary>
        public IEnumerable<(Quest quest, string goal, string[] notes)> Pages() =>
            from entry in book.Quests.Select((quest, order) => (quest, order))
            where entry.quest.HasStarted(Has)
            let now = entry.quest.StepNow(Has)
            let isOver = now >= entry.quest.Steps.Count
            orderby isOver, -entry.order
            select (entry.quest, GoalOf(entry.quest), entry.quest.Steps.Take(now + 1).SelectMany(s => AnswerOf(s) is { } said ? new[] { s.Note, "Eu acredito: " + char.ToLowerInvariant(said[0]) + said[1..] } : new[] { s.Note }).Concat(isOver ? new[] { entry.quest.Ending } : Array.Empty<string>()).ToArray());
    }
}
