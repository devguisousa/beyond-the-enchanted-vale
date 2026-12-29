using System;
using EnchantedVale.Settings;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.Story
{
    /// <summary>
    /// O palco das conversas importantes e das lembranças: retrato grande de quem fala, um quadro ilustrado ao lado e a caixa escura embaixo.
    /// Só mostra; quem diz o que mostrar é o SceneDirector.
    /// </summary>
    public sealed class SceneStage
    {
        public const string Talk = "conversa";
        /// <summary>As expressões que um retrato pode ter, na ordem em que são desenhadas (Arte/pixellab/expressoes.py).</summary>
        public static readonly string[] Moods = { "feliz", "triste", "surpresa", "brava", "fechada", "calma" };
        const string Hero = "heroi";
        const float PictureFps = 5f;

        [Serializable]
        public struct Face
        {
            [Tooltip("O nome usado no roteiro.")] public string key;
            [Tooltip("Como aparece na caixa. Vazio: o nome da pessoa no jogo.")] public string shownName;
            public Sprite portrait;
            [Tooltip("Na ordem de Moods.")] public Sprite[] moods;
            public Color color;
            [Tooltip("Para quem não tem corpo no jogo.")] public float voice;
        }

        [Serializable]
        public struct Picture { public string key; public Sprite[] frames; }

        readonly Face[] faces;
        readonly Picture[] pictures;
        readonly VisualElement root, portrait, picture, arrow;
        readonly Label speaker, text;
        Sprite[] frames;

        public bool IsOpen { get; private set; }
        /// <summary>O retrato à mostra, ou nulo.</summary>
        public Sprite Portrait => portrait.ClassListContains("here") ? portrait.style.backgroundImage.value.sprite : null;
        /// <summary>Quantos desenhos o quadro à mostra tem.</summary>
        public int FrameCount => frames?.Length ?? 0;
        /// <summary>O quadro à mostra, ou vazio.</summary>
        public string Shown { get; private set; } = string.Empty;

        public SceneStage(VisualElement screen, Face[] faces, Picture[] pictures)
        {
            this.faces = faces;
            this.pictures = pictures;
            root = screen.Q("stage");
            portrait = root.Q("stage-portrait");
            picture = root.Q("stage-picture");
            arrow = root.Q("stage-arrow");
            speaker = root.Q<Label>("stage-name");
            text = root.Q<Label>("stage-text");
            picture.schedule.Execute(Animate).Every((long)(1000f / PictureFps));
            Close();
        }

        void Animate()
        {
            if (frames is { Length: > 1 } && IsOpen) picture.style.backgroundImage = new StyleBackground(frames[(int)(Time.time * PictureFps) % frames.Length]);
        }

        public bool TryFace(string key, out Face face)
        {
            face = Array.Find(faces, f => f.key == key);
            return face.key != null;
        }

        /// <param name="what">Talk, ou o nome de um quadro. Vazio fecha.</param>
        public void Open(string what)
        {
            if (string.IsNullOrEmpty(what))
            {
                Close();
                return;
            }
            IsOpen = true;
            root.style.display = DisplayStyle.Flex;
            root.EnableInClassList("memory", what != Talk);
            // sem ninguém ao lado, o quadro fica no meio
            root.AddToClassList("alone");
            Shown = what == Talk ? string.Empty : what;
            frames = what == Talk ? null : Array.Find(pictures, p => p.key == what).frames ?? throw new InvalidOperationException("Cenas.txt: não há o quadro " + what);
            picture.style.display = frames == null ? DisplayStyle.None : DisplayStyle.Flex;
            if (frames != null) picture.style.backgroundImage = new StyleBackground(frames[0]);
            portrait.RemoveFromClassList("here");
            Write(string.Empty);
            speaker.text = string.Empty;
        }

        public void Close()
        {
            IsOpen = false;
            Shown = string.Empty;
            root.style.display = DisplayStyle.None;
            portrait.RemoveFromClassList("here");
        }

        /// <summary>Quem fala agora. Sem retrato, como o protagonista, o rosto do outro continua à mostra, mais escuro: ele está ouvindo.</summary>
        /// <param name="mood">Uma de Moods, ou nulo para o rosto de sempre.</param>
        public void Speak(string key, string name, string mood = null)
        {
            bool known = TryFace(key, out var face);
            speaker.text = known && !string.IsNullOrEmpty(face.shownName) ? face.shownName : name;
            speaker.style.color = known && face.color.a > 0f ? face.color : new Color(0.86f, 0.78f, 0.62f);
            speaker.style.display = string.IsNullOrEmpty(speaker.text) ? DisplayStyle.None : DisplayStyle.Flex;
            if (known && face.portrait != null)
            {
                portrait.style.backgroundImage = new StyleBackground(mood == null || face.moods == null || face.moods.Length == 0 ? face.portrait : face.moods[Array.IndexOf(Moods, mood)]);
                portrait.AddToClassList("here");
                root.RemoveFromClassList("alone");
                portrait.RemoveFromClassList("listening");
            }
            // outra pessoa sem retrato: o rosto de antes não pode parecer o dela
            else if (key != Hero && !(known && face.voice > 0f)) portrait.RemoveFromClassList("here");
            else portrait.AddToClassList("listening");
        }

        public void Write(string value)
        {
            text.EnableInClassList("large", GameSettings.LargeText);
            text.text = value;
        }

        public void Wait(bool isWaiting) => arrow.style.visibility = isWaiting ? Visibility.Visible : Visibility.Hidden;
    }
}
