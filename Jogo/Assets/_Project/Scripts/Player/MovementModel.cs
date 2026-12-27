using System;
using UnityEngine;

namespace EnchantedVale.Player
{
    [Serializable]
    public struct MovementSettings
    {
        [Tooltip("Unidades por segundo.")] public float walkSpeed;
        [Tooltip("Unidades por segundo.")] public float runSpeed;
        [Tooltip("Na vista 3/4, subir e descer cobre menos tela.")] public float verticalScale;
        [Tooltip("Segundos para quase atingir a velocidade.")] public float accelerationTime;
        [Tooltip("Segundos para quase parar.")] public float brakingTime;

        public static MovementSettings Default => new()
        {
            walkSpeed = 1.8f, runSpeed = 3.8f, verticalScale = 0.86f, accelerationTime = 0.07f, brakingTime = 0.045f
        };
    }

    /// <summary>Regra de movimento, sem depender de cena: dá para testar sozinha.</summary>
    public sealed class MovementModel
    {
        readonly MovementSettings settings;

        public MovementModel(MovementSettings settings) => this.settings = settings;

        public Vector2 NextVelocity(Vector2 current, Vector2 input, bool running, float deltaTime)
        {
            // na diagonal não pode ser mais rápido
            var direction = Vector2.ClampMagnitude(input, 1f);
            var target = direction * (running ? settings.runSpeed : settings.walkSpeed);
            target.y *= settings.verticalScale;

            float time = direction == Vector2.zero ? settings.brakingTime : settings.accelerationTime;
            float blend = 1f - Mathf.Exp(-deltaTime / Mathf.Max(0.0001f, time));
            var next = Vector2.Lerp(current, target, blend);
            return direction == Vector2.zero && next.sqrMagnitude < 0.0004f ? Vector2.zero : next;
        }
    }
}
