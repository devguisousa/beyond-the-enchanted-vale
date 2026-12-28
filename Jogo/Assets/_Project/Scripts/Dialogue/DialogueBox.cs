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
    /// <summary>Caixa de diálogo na tela. Mostra uma conversa por vez.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class DialogueBox : MonoBehaviour
    {
        [SerializeField] InputActionReference advanceAction;
        [SerializeField] GameTime time;
        [SerializeField] float lettersPerSecond = 45f;

        VisualElement root, portrait, arrow;
        HeartRow hearts;
        Label speaker, text;
        const int LettersPerSound = 3;

        DialogueSession session;
        bool speaks;
        Action closed;
        int openedFrame, spoken;
        float voice = 1f;
        VisualElement frame;

        public bool IsOpen => session != null;
        public DialogueSession Session => session;
        public int Day => time.Clock.Day;

        void OnEnable()
        {
            var document = GetComponent<UIDocument>().rootVisualElement;
            root = document.Q("dialogue");
            frame = document.Q("frame");
            portrait = document.Q("portrait");
            arrow = document.Q("arrow");
            document.Q("heading").Add(hearts = new HeartRow());
            speaker = document.Q<Label>("speaker");
            text = document.Q<Label>("text");
            root.style.display = DisplayStyle.None;
        }

        /// <param name="speakerPosition">Onde está quem fala, para a caixa não cobrir a cena.</param>
        /// <returns>Se a conversa conta como encontro.</returns>
        public bool Open(DialogueData data, bool alreadyMet, PlayerController player, Vector2 speakerPosition, Action onClosed)
        {
            var lines = data.LinesFor(alreadyMet, time.Clock.Hour, player.Relations.LevelOf(data.Id), out bool isMeeting);
            Show(data, lines, player, speakerPosition, onClosed);
            return isMeeting;
        }

        /// <summary>Mostra falas avulsas de uma pessoa, como a resposta a um presente.</summary>
        public void Show(DialogueData data, IEnumerable<string> rawLines, PlayerController player, Vector2 speakerPosition, Action onClosed)
        {
            bool feminine = player.Appearance != null && player.Appearance.Feminine;
            var lines = rawLines.Select(l => TextTokens.Fill(l, player.HeroName, feminine)).ToArray();
            session = new DialogueSession(lines, lettersPerSecond * GameSettings.DialogueSpeedFactor);
            spoken = 0;
            // cada pessoa tem a própria altura de voz, sempre a mesma
            voice = 0.78f + data.Id.Sum(c => c) % 13 * 0.045f;
            speaks = data.IsPerson;
            text.EnableInClassList("large", GameSettings.LargeText);
            closed = onClosed;
            openedFrame = Time.frameCount;
            speaker.text = data.SpeakerName;
            hearts.style.display = data.IsPerson ? DisplayStyle.Flex : DisplayStyle.None;
            hearts.Show(player.Relations.Hearts(data.Id));
            portrait.style.display = data.Portrait != null ? DisplayStyle.Flex : DisplayStyle.None;
            portrait.style.backgroundImage = new StyleBackground(data.Portrait);
            root.EnableInClassList("on-top", Camera.main.WorldToViewportPoint(speakerPosition).y < 0.5f);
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

        /// <summary>A voz acompanha as letras, e se cala nas pausas.</summary>
        void Speak(string line, int visible)
        {
            if (visible < spoken) spoken = 0;
            if (!speaks || visible < spoken + LettersPerSound || visible > line.Length) return;
            spoken = visible;
            if (visible > 0 && char.IsLetter(line[visible - 1])) SoundPlayer.Play(Sfx.Talk, 1f, voice);
        }

        void Close()
        {
            session = null;
            root.style.display = DisplayStyle.None;
            var callback = closed;
            closed = null;
            callback?.Invoke();
        }
    }
}
