using EnchantedVale.Relations;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>Fileira de dez corações.</summary>
    public sealed class HeartRow : VisualElement
    {
        public HeartRow()
        {
            AddToClassList("hearts");
            for (int i = 0; i < Relationships.MaxHearts; i++)
            {
                var heart = new VisualElement();
                heart.AddToClassList("heart");
                Add(heart);
            }
        }

        public void Show(int hearts)
        {
            for (int i = 0; i < childCount; i++) this[i].EnableInClassList("full", i < hearts);
        }
    }
}
