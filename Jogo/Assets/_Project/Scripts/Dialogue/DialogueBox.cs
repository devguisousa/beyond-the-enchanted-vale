using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Player;
using EnchantedVale.UI;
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

        readonly PortraitMotion motion = new();
        VisualElement root, portrait, oldFace, newFace, arrow;
        PortraitSet portraits;
        Expression[] faces;
        Expression shownFace;
        HeartRow hearts;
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
            oldFace = document.Q("portrait-old");
            newFace = document.Q("portrait-new");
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
            var spoken = rawLines.Select(SpokenLine.Parse).ToArray();
            var lines = spoken.Select(l => TextTokens.Fill(l.Text, player.HeroName, feminine)).ToArray();
            session = new DialogueSession(lines, lettersPerSecond);
            closed = onClosed;
            openedFrame = Time.frameCount;
            speaker.text = data.SpeakerName;
            hearts.style.display = data.IsPerson ? DisplayStyle.Flex : DisplayStyle.None;
            hearts.Show(player.Relations.Hearts(data.Id));
            ShowPortrait(data, spoken.Select(l => l.Face).ToArray());
            root.EnableInClassList("on-top", Camera.main.WorldToViewportPoint(speakerPosition).y < 0.5f);
            root.style.display = DisplayStyle.Flex;
            Refresh();
        }

        void Update()
        {
            if (session == null) return;
            session.Tick(Time.deltaTime);
            motion.Tick(Time.deltaTime, !session.LineComplete);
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
            RefreshPortrait();
        }

        void ShowPortrait(DialogueData data, Expression[] lineFaces)
        {
            portraits = data.Portraits;
            faces = lineFaces;
            bool hasFace = portraits != null || data.Portrait != null;
            portrait.style.display = hasFace ? DisplayStyle.Flex : DisplayStyle.None;
            portrait.EnableInClassList("small-face", portraits == null);
            motion.Reset();
            oldFace.style.backgroundImage = new StyleBackground(StyleKeyword.None);
            if (portraits == null)
            {
                portrait.style.backgroundColor = StyleKeyword.Null;
                newFace.style.backgroundImage = new StyleBackground(data.Portrait);
                return;
            }
            portrait.style.backgroundColor = portraits.Backdrop;
            shownFace = faces[0];
            newFace.style.backgroundImage = new StyleBackground(portraits.Face(shownFace));
        }

        void RefreshPortrait()
        {
            if (portraits != null && faces[session.LineIndex] != shownFace)
            {
                // a expressão anterior fica por baixo enquanto a nova aparece: o rosto nunca some no meio
                oldFace.style.backgroundImage = new StyleBackground(portraits.Face(shownFace));
                shownFace = faces[session.LineIndex];
                newFace.style.backgroundImage = new StyleBackground(portraits.Face(shownFace));
                motion.ChangeFace();
            }
            newFace.style.opacity = motion.Fade;
            if (motion.Fade >= 1f) oldFace.style.backgroundImage = new StyleBackground(StyleKeyword.None);
            var offset = portraits != null ? portraits.Offset : Vector2Int.zero;
            oldFace.style.left = newFace.style.left = offset.x;
            oldFace.style.top = newFace.style.top = offset.y - motion.Lift;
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
