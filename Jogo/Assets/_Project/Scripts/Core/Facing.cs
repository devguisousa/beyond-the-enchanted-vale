using UnityEngine;

namespace EnchantedVale.Core
{
    /// <summary>Vistas desenhadas. As do lado oeste são espelhadas.</summary>
    public enum FacingView { South, SouthEast, East, NorthEast, North }

    /// <summary>Direção em que um personagem olha: a vista e se ela está espelhada.</summary>
    public readonly struct Facing
    {
        public readonly FacingView View;
        public readonly bool Mirrored;

        public Facing(FacingView view, bool mirrored)
        {
            View = view;
            Mirrored = mirrored;
        }

        /// <summary>Para onde aponta, como vetor de tamanho 1.</summary>
        public Vector2 Direction
        {
            get
            {
                float side = Mirrored ? -1f : 1f;
                return View switch
                {
                    FacingView.South => Vector2.down,
                    FacingView.SouthEast => new Vector2(side, -1f).normalized,
                    FacingView.East => new Vector2(side, 0f),
                    FacingView.NorthEast => new Vector2(side, 1f).normalized,
                    _ => Vector2.up
                };
            }
        }

        /// <summary>Converte um vetor em uma das 8 direções. Sem movimento, mantém a atual.</summary>
        public static Facing FromVector(Vector2 direction, Facing current)
        {
            if (direction.sqrMagnitude < 0.0001f) return current;

            // 0 = norte, 90 = leste, 180 = sul; o lado oeste usa o mesmo ângulo, espelhado
            float angle = Vector2.Angle(Vector2.up, direction);
            var view = angle < 22.5f ? FacingView.North
                : angle < 67.5f ? FacingView.NorthEast
                : angle < 112.5f ? FacingView.East
                : angle < 157.5f ? FacingView.SouthEast
                : FacingView.South;

            bool symmetric = view == FacingView.North || view == FacingView.South;
            return new Facing(view, !symmetric && direction.x < 0f);
        }
    }
}
