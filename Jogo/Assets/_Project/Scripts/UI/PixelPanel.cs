using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>
    /// Deixa a interface com o mesmo tamanho de pixel do mundo e dentro da área que a câmera mostra.
    /// A Pixel Perfect Camera só usa ampliações inteiras; se a interface acompanhasse a altura da janela,
    /// em telas como 1366x768 ela sairia borrada, maior que o cenário e por cima das bordas pretas.
    /// </summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class PixelPanel : MonoBehaviour
    {
        /// <summary>Resolução base do jogo, igual à da câmera.</summary>
        public const int Width = 640, Height = 360;

        UIDocument document;
        Vector2Int applied;

        void OnEnable()
        {
            document = GetComponent<UIDocument>();
            applied = default;
        }

        void Update()
        {
            var panel = document.panelSettings;
            var target = panel.targetTexture;
            var screen = target != null ? new Vector2Int(target.width, target.height) : new Vector2Int(Screen.width, Screen.height);
            if (screen == applied) return;
            applied = screen;

            panel.scaleMode = PanelScaleMode.ConstantPixelSize;
            panel.scale = ZoomFor(screen);
            var margin = MarginFor(screen);
            var style = document.rootVisualElement.style;
            style.position = Position.Absolute;
            style.left = style.right = margin.x;
            style.top = style.bottom = margin.y;
        }

        /// <summary>A mesma conta da Pixel Perfect Camera.</summary>
        public static int ZoomFor(Vector2Int screen) => Mathf.Max(1, Mathf.Min(screen.x / Width, screen.y / Height));

        /// <summary>Largura das bordas pretas de cada lado, já na medida da interface.</summary>
        public static Vector2 MarginFor(Vector2Int screen)
        {
            float zoom = ZoomFor(screen);
            return new Vector2(Mathf.Max(0f, (screen.x / zoom - Width) / 2f), Mathf.Max(0f, (screen.y / zoom - Height) / 2f));
        }
    }
}
