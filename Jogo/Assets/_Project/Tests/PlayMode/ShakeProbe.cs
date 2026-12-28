using UnityEngine;

namespace EnchantedVale.Tests
{
    /// <summary>Olha, depois da câmera, em que pixel da tela alguém que ela segue vai ser desenhado, e conta os tremores.</summary>
    [DefaultExecutionOrder(30000)]
    public sealed class ShakeProbe : MonoBehaviour
    {
        const float Ppu = 32f, Still = 0.0005f, Jump = 1f;

        public Transform Subject;
        public readonly System.Text.StringBuilder Log = new();
        Vector2 before, eyeBefore, gap;
        Vector2Int pixel;

        /// <summary>Quadros em que ele andou com a câmera junto.</summary>
        public int Frames { get; private set; }
        /// <summary>Quantas vezes ele pulou de pixel na tela, mesmo com a câmera presa nele.</summary>
        public int Shakes { get; private set; }

        void LateUpdate()
        {
            Vector2 here = Subject.position, eye = Camera.main.transform.position, away = eye - here;
            var now = Vector2Int.RoundToInt(here * Ppu) - Vector2Int.RoundToInt(eye * Ppu);
            float step = (here - before).magnitude;
            if ((eye - eyeBefore).magnitude > Still && step > Still && step < Jump && (away - gap).magnitude < 0.5f / Ppu)
            {
                Frames++;
                if (now != pixel) Shakes++;
                if (Frames < 60) Log.Append($"{here.x * Ppu:0.00},{here.y * Ppu:0.00}/{away.x * Ppu:0.00},{away.y * Ppu:0.00}{(now != pixel ? "!" : "")} ");
            }
            before = here;
            eyeBefore = eye;
            gap = away;
            pixel = now;
        }
    }
}
