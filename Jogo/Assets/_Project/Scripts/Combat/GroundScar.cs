using System.Collections.Generic;
using EnchantedVale.Items;
using EnchantedVale.Settings;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// A marca que um feitiço ou uma pancada forte deixa no chão: runa partida, queimado, poça ou rachadura.
    /// Acende, esfria e se desfaz sozinha em cerca de três segundos.
    /// </summary>
    public static class GroundScar
    {
        // acima das sombras e do piso, abaixo de tudo o que fica em pé e dos outros efeitos de chão
        const int Order = -21, MostAtOnce = 24;
        const float SmallBelow = 1.3f, WideAbove = 2.2f, CrowdDistance = 0.45f, CrowdSeconds = 0.6f, Squash = 0.62f;

        static readonly List<Effect> marks = new();
        public static int Count
        {
            get
            {
                marks.RemoveAll(m => m == null);
                return marks.Count;
            }
        }

        // o editor entra no modo de jogo sem recarregar o código, então limpa à mão
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear() => marks.Clear();

        /// <param name="radius">Tamanho do golpe, em tiles. Os muito largos deixam também marcas menores em volta.</param>
        public static void Leave(EffectLibrary library, DamageKind kind, Vector2 point, float radius)
        {
            if (!GameSettings.GroundMarks) return;
            var clips = library.scars[(int)kind];
            if (!Mark(library, radius < SmallBelow ? clips.small : clips.large, point) || radius < WideAbove) return;
            int around = Mathf.RoundToInt(radius);
            float turn = Random.value * 360f;
            for (int i = 0; i < around; i++)
            {
                // espalhadas em desordem, para o estrago não parecer desenhado
                float angle = (turn + (i + Random.Range(-0.3f, 0.3f)) * 360f / around) * Mathf.Deg2Rad;
                Vector2 away = new Vector2(Mathf.Cos(angle), Mathf.Sin(angle) * Squash) * (radius * Random.Range(0.62f, 0.95f));
                Mark(library, clips.small, point + away);
            }
        }

        /// <summary>Não empilha marcas no mesmo lugar e ao mesmo tempo.</summary>
        static bool Mark(EffectLibrary library, EffectClip clip, Vector2 point)
        {
            marks.RemoveAll(m => m == null);
            foreach (var mark in marks) if (mark.Elapsed < CrowdSeconds && Vector2.Distance(mark.transform.position, point) < CrowdDistance) return false;
            if (marks.Count >= MostAtOnce)
            {
                marks[0].Stop();
                marks.RemoveAt(0);
            }
            marks.Add(Effect.Play(library, clip, point, Order, flip: Random.value < 0.5f));
            return true;
        }
    }
}
