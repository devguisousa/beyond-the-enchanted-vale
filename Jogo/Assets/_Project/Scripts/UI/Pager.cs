using System;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>Setas e número da página, para listas que não cabem na janela. Com uma página só, some.</summary>
    public sealed class Pager : VisualElement
    {
        readonly Label number = new();
        readonly Action<int> turn;
        int page, pages;

        public Pager(string name, Action<int> turn)
        {
            this.name = name;
            this.turn = turn;
            AddToClassList("pager");
            Add(Arrow("back", "<", -1));
            number.AddToClassList("number");
            Add(number);
            Add(Arrow("next", ">", 1));
        }

        public void Show(int page, int pages)
        {
            this.page = page;
            this.pages = pages;
            number.text = $"{page + 1}/{pages}";
            style.display = pages > 1 ? DisplayStyle.Flex : DisplayStyle.None;
        }

        Button Arrow(string direction, string text, int step)
        {
            var arrow = new Button(() => turn((page + step + pages) % pages)) { name = $"{name}-{direction}", text = text };
            arrow.AddToClassList("wood-button");
            return arrow;
        }
    }
}
