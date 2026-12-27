using EnchantedVale.Items;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>Cartão de papel com o desenho, o nome e a descrição de um item. Usado na mochila e na loja.</summary>
    public sealed class ItemCard : VisualElement
    {
        readonly VisualElement picture = new();
        readonly Label title = new(), description = new(), note = new();

        /// <summary>Espaço no pé do cartão, para botões de quem o usa.</summary>
        public VisualElement Footer { get; } = new();

        public ItemCard()
        {
            AddToClassList("item-card");
            var frame = new VisualElement();
            frame.AddToClassList("card-frame");
            picture.AddToClassList("card-picture");
            title.AddToClassList("card-title");
            description.AddToClassList("card-description");
            note.AddToClassList("card-note");
            Footer.AddToClassList("card-footer");
            frame.Add(picture);
            var top = new VisualElement();
            top.AddToClassList("card-top");
            top.Add(frame);
            top.Add(title);
            Add(top);
            Add(description);
            Add(note);
            Add(Footer);
        }

        public void Show(ItemData item, string extra) =>
            Show(item, item == null ? string.Empty : item.DisplayName, item == null ? "Escolha um item para ver melhor." : item.Description, extra);

        public void Show(ItemData item, string name, string text, string extra)
        {
            picture.style.backgroundImage = item == null ? new StyleBackground(StyleKeyword.None) : new StyleBackground(item.Icon);
            title.text = name;
            description.text = text;
            note.text = extra;
        }
    }
}
