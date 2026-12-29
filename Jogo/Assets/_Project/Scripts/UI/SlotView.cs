using EnchantedVale.Items;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>Um espaço com item: desenho, quantidade, qualidade e desgaste. Usado na mochila, na barra e no baú.</summary>
    public sealed class SlotView : VisualElement
    {
        readonly VisualElement icon = new();
        readonly Label count = new();
        readonly QualityMarks marks = new();

        public SlotView(string key)
        {
            AddToClassList("slot");
            icon.AddToClassList("slot-icon");
            count.AddToClassList("slot-count");
            icon.pickingMode = count.pickingMode = PickingMode.Ignore;
            Add(icon);
            Add(count);
            Add(marks);
            if (key == null) return;
            var label = new Label(key);
            label.AddToClassList("slot-key");
            Add(label);
        }

        public bool IsEmpty { get; private set; } = true;

        public void Show(ItemStack stack, bool selected)
        {
            EnableInClassList("selected", selected);
            IsEmpty = stack.IsEmpty;
            icon.style.backgroundImage = stack.IsEmpty ? new StyleBackground(StyleKeyword.None) : new StyleBackground(stack.Item.Icon);
            marks.Show(stack);
            icon.style.opacity = stack.IsBroken ? 0.4f : 1f;
            count.text = stack.IsEmpty || stack.Item.MaxStack == 1 ? string.Empty : stack.Count.ToString();
        }
    }
}
