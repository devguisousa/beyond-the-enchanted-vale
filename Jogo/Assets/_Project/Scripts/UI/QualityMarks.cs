using EnchantedVale.Items;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>Por cima do desenho de uma peça: um cravo por nível de qualidade e a barrinha de desgaste.</summary>
    public sealed class QualityMarks : VisualElement
    {
        readonly VisualElement studs = new(), track = new(), fill = new();

        public QualityMarks()
        {
            AddToClassList("quality");
            studs.AddToClassList("studs");
            track.AddToClassList("wear");
            fill.AddToClassList("wear-fill");
            track.Add(fill);
            Add(studs);
            Add(track);
            pickingMode = studs.pickingMode = track.pickingMode = fill.pickingMode = PickingMode.Ignore;
        }

        public QualityMarks(ItemStack stack) : this() => Show(stack);

        public void Show(ItemStack stack)
        {
            studs.Clear();
            for (int i = 0; i < stack.Level; i++)
            {
                var stud = new VisualElement { pickingMode = PickingMode.Ignore };
                stud.AddToClassList("stud");
                studs.Add(stud);
            }
            float left = stack.Condition;
            track.style.display = stack.IsEmpty || left >= 1f ? DisplayStyle.None : DisplayStyle.Flex;
            fill.style.width = Length.Percent(left * 100f);
            fill.style.backgroundColor = left > 0.5f ? new Color(0.55f, 0.78f, 0.42f) : left > 0.2f ? new Color(0.94f, 0.72f, 0.25f) : new Color(0.85f, 0.28f, 0.25f);
        }
    }
}
