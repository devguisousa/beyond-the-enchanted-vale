using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.Menu
{
    /// <summary>
    /// Os créditos sobem devagar e recomeçam. O texto vem de Creditos.txt: "# " abre uma parte, e " | " separa a obra do autor.
    /// </summary>
    public sealed class CreditsPanel
    {
        const float Speed = 17f, WheelStep = 16f;
        const long TickMs = 33;

        readonly VisualElement panel, window, roll;
        readonly Button back;
        IVisualElementScheduledItem motion;
        Action closed;
        float offset;

        public bool IsOpen => panel.style.display == DisplayStyle.Flex;

        public CreditsPanel(VisualElement root, TextAsset text)
        {
            panel = root.Q("credits");
            window = root.Q("credits-window");
            roll = root.Q("credits-roll");
            back = root.Q<Button>("credits-back");
            back.clicked += Close;
            foreach (var raw in text.text.Split('\n'))
            {
                string line = raw.Trim();
                if (line.Length > 0) roll.Add(Row(line));
            }
            window.RegisterCallback<WheelEvent>(e => offset += Mathf.Sign(e.delta.y) * WheelStep);
            panel.style.display = DisplayStyle.None;
        }

        static VisualElement Row(string line)
        {
            if (line.StartsWith("# "))
            {
                var heading = new Label(line.Substring(2));
                heading.AddToClassList("credits-heading");
                return heading;
            }
            var parts = line.Split(" | ");
            if (parts.Length == 1)
            {
                var single = new Label(line);
                single.AddToClassList("credits-line");
                return single;
            }
            var row = new VisualElement();
            row.AddToClassList("credits-row");
            var work = new Label(parts[0]);
            var author = new Label(parts[1]);
            author.AddToClassList("credits-author");
            row.Add(work);
            row.Add(author);
            return row;
        }

        public void Open(Action whenClosed)
        {
            closed = whenClosed;
            // a primeira linha já aparece dentro da janela
            offset = 0f;
            panel.style.display = DisplayStyle.Flex;
            Move(0f);
            motion ??= panel.schedule.Execute(state => Move(state.deltaTime / 1000f)).Every(TickMs);
            motion.Resume();
            back.Focus();
        }

        void Move(float seconds)
        {
            float height = roll.resolvedStyle.height, below = -window.resolvedStyle.height;
            offset += Speed * seconds;
            // passou tudo, ou a roda do mouse voltou demais: entra por baixo
            if (height > 0f && (offset > height || offset < below)) offset = below;
            roll.style.translate = new Translate(0f, -Mathf.Round(offset));
        }

        void Close()
        {
            motion?.Pause();
            panel.style.display = DisplayStyle.None;
            closed?.Invoke();
        }
    }
}
