using UnityEngine;

namespace EnchantedVale.Dialogue
{
    /// <summary>A ordem é a da folha de retratos. Nova expressão entra sempre no fim.</summary>
    public enum Expression { Neutral, Happy, Sad, Scared, Angry, Surprised, Thoughtful, Suspicious, Crying, Moved }

    /// <summary>
    /// Como uma pessoa aparece no diálogo: um retrato por expressão, todos no mesmo enquadramento.
    /// É o único lugar para ajustar posição e fundo; nenhum script corrige retrato por conta própria.
    /// </summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Portrait Set")]
    public sealed class PortraitSet : ScriptableObject
    {
        /// <summary>Lado do quadro, em pixels da resolução base. A moldura da caixa tem esta medida por dentro.</summary>
        public const int Size = 64;

        [Tooltip("Um por expressão, na ordem de Expression.")]
        [SerializeField] Sprite[] faces;
        [Tooltip("Desloca o retrato dentro da moldura, em pixels inteiros. Positivo: direita e baixo.")]
        [SerializeField] Vector2Int offset;
        [SerializeField] Color backdrop = new Color32(54, 83, 92, 255);

        public Vector2Int Offset => offset;
        public Color Backdrop => backdrop;

        /// <summary>Expressão que a pessoa ainda não tem vira a neutra.</summary>
        public Sprite Face(Expression expression) => faces[(int)expression < faces.Length ? (int)expression : 0];

#if UNITY_EDITOR
        public void SetFaces(Sprite[] value) => faces = value;
#endif
    }
}
