using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Player;
using EnchantedVale.UI;
using EnchantedVale.World;
using EnchantedVale.Settings;
using EnchantedVale.Sound;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace EnchantedVale.Dialogue
{
    /// <summary>As conversas do dia a dia, no mesmo palco das cenas: caixa escura embaixo e o retrato de quem fala à direita. Mostra uma por vez.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class DialogueBox : MonoBehaviour
    {
        [SerializeField] InputActionReference advanceAction;
        [SerializeField] GameTime time;
        [SerializeField] float lettersPerSecond = 45f;

        VisualElement root, portrait, arrow;
        Label speaker, text;
        // mais juntas que isto, as sílabas se embolam
        const float SyllableGap = 0.105f;

        DialogueSession session;
        bool speaks;
        Action closed;
        int openedFrame, spoken;
        float voice = 1f, nextSyllable;
        VisualElement frame;

        public bool IsOpen => session != null;
        /// <summary>O retrato à mostra, ou nulo.</summary>
        public Sprite Portrait { get; private set; }
        public DialogueSession Session => session;
        /// <summary>Com quem, ou com o quê, é a conversa aberta.</summary>
        public DialogueData With { get; private set; }
        public int Day => time.Clock.Day;

        void OnEnable()
        {
            var document = GetComponent<UIDocument>().rootVisualElement;
            root = document.Q("dialogue");
            frame = document.Q("frame");
            portrait = document.Q("portrait");
            arrow = document.Q("arrow");
            speaker = document.Q<Label>("speaker");
            text = document.Q<Label>("text");
            root.style.display = DisplayStyle.None;
        }

        /// <returns>Se a conversa conta como encontro.</returns>
        public bool Open(DialogueData data, bool alreadyMet, PlayerController player, Action onClosed)
        {
            var lines = data.LinesFor(alreadyMet, time.Clock.Hour, player.Relations.LevelOf(data.Id), out bool isMeeting);
            // o que aconteceu no vilarejo vem antes da conversa de sempre, mas nunca antes de se conhecer
            if (alreadyMet && DialogueTrigger.News?.Invoke(data.Id) is { } news) lines = news;
            Show(data, lines, player, onClosed);
            return isMeeting;
        }

        /// <summary>Mostra falas avulsas de uma pessoa, como a resposta a um presente.</summary>
        public void Show(DialogueData data, IEnumerable<string> rawLines, PlayerController player, Action onClosed)
        {
            bool feminine = player.Appearance != null && player.Appearance.Feminine;
            var lines = rawLines.Select(l => TextTokens.Fill(l, player.HeroName, feminine)).ToArray();
            session = new DialogueSession(lines, lettersPerSecond * GameSettings.DialogueSpeedFactor);
            With = data;
            spoken = 0;
            voice = data.Voice;
            nextSyllable = 0f;
            speaks = data.IsPerson;
            text.EnableInClassList("large", GameSettings.LargeText);
            closed = onClosed;
            openedFrame = Time.frameCount;
            speaker.text = data.SpeakerName;
            speaker.style.color = data.NameColor;
            Portrait = data.LargePortrait;
            root.EnableInClassList("thing", !data.IsPerson);
            if (Portrait != null) portrait.style.backgroundImage = new StyleBackground(Portrait);
            // a classe entra um instante depois, para o retrato deslizar como nas cenas
            portrait.RemoveFromClassList("here");
            if (Portrait != null) portrait.schedule.Execute(() => portrait.EnableInClassList("here", IsOpen && Portrait != null)).StartingIn(16);
            root.style.display = DisplayStyle.Flex;
            frame.AddToClassList("arriving");
            frame.schedule.Execute(() => frame.RemoveFromClassList("arriving")).StartingIn(16);
            Refresh();
        }

        void Update()
        {
            if (session == null) return;
            session.Tick(Time.deltaTime);
            // o aperto que abriu a conversa não pode pular a primeira fala
            if (Time.frameCount > openedFrame && advanceAction.action.WasPressedThisFrame()) session.Next();
            if (session.IsFinished) Close();
            else Refresh();
        }

        void Refresh()
        {
            // o resto da fala fica transparente, para as palavras não pularem de linha ao aparecer
            var line = session.Line;
            int visible = session.VisibleLetters;
            text.text = visible >= line.Length ? line : line[..visible] + "<alpha=#00>" + line[visible..];
            Speak(line, visible);
            arrow.style.visibility = session.LineComplete ? Visibility.Visible : Visibility.Hidden;
        }

        /// <summary>Uma nota por sílaba, com a melodia da frase. Cala nas pausas e quando a fala é adiantada.</summary>
        void Speak(string line, int visible)
        {
            if (visible < spoken) spoken = 0;
            int from = spoken;
            spoken = visible;
            if (!speaks || visible >= line.Length || Time.unscaledTime < nextSyllable) return;
            for (int i = from; i < visible; i++)
            {
                if (!Speech.StartsSyllable(line, i)) continue;
                nextSyllable = Time.unscaledTime + SyllableGap;
                SoundPlayer.Play(Sfx.Talk, 1f, voice * Speech.ToneAt(line, i));
                return;
            }
        }

        void Close()
        {
            session = null;
            Portrait = null;
            root.style.display = DisplayStyle.None;
            var callback = closed;
            closed = null;
            callback?.Invoke();
        }
    }
}
