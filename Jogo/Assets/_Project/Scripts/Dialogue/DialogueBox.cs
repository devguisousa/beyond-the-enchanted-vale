using System;
using System.Linq;
using EnchantedVale.Player;
using EnchantedVale.World;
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

        VisualElement root, portrait, arrow, hearts;
        Label speaker, text;
        DialogueSession session;
        Action closed;
        int openedFrame;

        public bool IsOpen => session != null;
        public DialogueSession Session => session;
        public int Day => time.Clock.Day;

        void OnEnable()
        {
            var document = GetComponent<UIDocument>().rootVisualElement;
            root = document.Q("dialogue");
            portrait = document.Q("portrait");
            arrow = document.Q("arrow");
            hearts = document.Q("hearts");
            speaker = document.Q<Label>("speaker");
            text = document.Q<Label>("text");
            root.style.display = DisplayStyle.None;
        }

        /// <param name="speakerPosition">Onde está quem fala, para a caixa não cobrir a cena.</param>
        /// <returns>Se a conversa conta como encontro.</returns>
        public bool Open(DialogueData data, bool alreadyMet, PlayerController player, Vector2 speakerPosition, Action onClosed)
        {
            bool feminine = player.Appearance != null && player.Appearance.Feminine;
            var lines = data.LinesFor(alreadyMet, time.Clock.Hour, player.Relations.LevelOf(data.Id), out bool isMeeting).Select(l => TextTokens.Fill(l, player.HeroName, feminine)).ToArray();
            session = new DialogueSession(lines, lettersPerSecond);
            closed = onClosed;
            openedFrame = Time.frameCount;
            speaker.text = data.SpeakerName;
            hearts.style.display = data.IsPerson ? DisplayStyle.Flex : DisplayStyle.None;
            int level = (int)player.Relations.LevelOf(data.Id);
            for (int i = 0; i < hearts.childCount; i++) hearts[i].EnableInClassList("full", i < level);
            portrait.style.display = data.Portrait != null ? DisplayStyle.Flex : DisplayStyle.None;
            portrait.style.backgroundImage = new StyleBackground(data.Portrait);
            root.EnableInClassList("on-top", Camera.main.WorldToViewportPoint(speakerPosition).y < 0.5f);
            root.style.display = DisplayStyle.Flex;
            Refresh();
            return isMeeting;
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
            arrow.style.visibility = session.LineComplete ? Visibility.Visible : Visibility.Hidden;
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
