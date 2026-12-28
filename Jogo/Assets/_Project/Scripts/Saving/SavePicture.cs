using UnityEngine;

namespace EnchantedVale.Saving
{
    /// <summary>Recorta o lugar onde o herói está, no tamanho exato do pixel do jogo, para a lista de jogos salvos.</summary>
    public static class SavePicture
    {
        public const int Width = 200, Height = 64;
        const int ViewWidth = 640, ViewHeight = 360;

        /// <summary>Em PNG, ou nulo se não há câmera. A interface não aparece.</summary>
        public static byte[] Take(Vector3 focus)
        {
            var camera = Camera.main;
            if (camera == null) return null;
            var view = RenderTexture.GetTemporary(ViewWidth, ViewHeight, 24);
            var previousTarget = camera.targetTexture;
            var previousActive = RenderTexture.active;
            var picture = new Texture2D(Width, Height, TextureFormat.RGB24, false);
            try
            {
                camera.targetTexture = view;
                camera.Render();
                Vector2 at = camera.WorldToViewportPoint(focus);
                int x = Mathf.Clamp(Mathf.RoundToInt(at.x * ViewWidth) - Width / 2, 0, ViewWidth - Width);
                int y = Mathf.Clamp(Mathf.RoundToInt(at.y * ViewHeight) - Height / 2, 0, ViewHeight - Height);
                RenderTexture.active = view;
                // a textura lê de baixo para cima em umas placas de vídeo e de cima para baixo em outras
                picture.ReadPixels(new Rect(x, SystemInfo.graphicsUVStartsAtTop ? ViewHeight - Height - y : y, Width, Height), 0, 0);
                return picture.EncodeToPNG();
            }
            finally
            {
                camera.targetTexture = previousTarget;
                RenderTexture.active = previousActive;
                RenderTexture.ReleaseTemporary(view);
                Object.Destroy(picture);
            }
        }
    }
}
