using System;
using System.Collections;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>
    /// Pega-pega: alguém foge em volta de um circuito de pontos, sempre para longe de quem corre atrás. Escapa por um triz duas vezes, com uma arrancada, e cansa aos poucos.
    /// Se o herói fica para trás, ele para e espera, porque fugir sozinho não tem graça.
    /// </summary>
    public sealed class ChaseGame
    {
        const float Fresh = 5.8f, Tired = 2.3f, TiresAfter = 4f, TiresOver = 18f, Reach = 0.95f, Waits = 5.5f, Cut = 3f, GivesUp = 70f, TooFar = 24f, SlipSpeed = 7f, SlipSeconds = 0.8f;
        /// <summary>Quantas vezes ele escapa por um triz antes de ser pego.</summary>
        public const int Slips = 2;

        readonly Vector2[] ring;
        int before = -1, slips;
        float slipping;

        /// <summary>O ponto do circuito para onde ele vai agora.</summary>
        public int Goal { get; private set; }

        public ChaseGame(Vector2[] ring, Vector2 runner, Vector2 hunter)
        {
            this.ring = ring;
            // a primeira arrancada é para o ponto que ele alcança com mais folga
            for (int i = 1; i < ring.Length; i++) if (Lead(i, runner, hunter) > Lead(Goal, runner, hunter)) Goal = i;
        }

        float Lead(int point, Vector2 runner, Vector2 hunter) => Vector2.Distance(ring[point], hunter) - Vector2.Distance(ring[point], runner);

        public static float SpeedAt(float seconds) => Mathf.Lerp(Fresh, Tired, (seconds - TiresAfter) / TiresOver);

        /// <summary>Para onde ir neste instante: no ponto, escolhe o vizinho mais longe do caçador. Com a passagem cortada, dá meia-volta.</summary>
        public Vector2 Next(Vector2 runner, Vector2 hunter)
        {
            if ((ring[Goal] - runner).sqrMagnitude < 0.01f)
            {
                int left = (Goal + ring.Length - 1) % ring.Length, right = (Goal + 1) % ring.Length;
                before = Goal;
                Goal = Vector2.Distance(ring[left], hunter) > Vector2.Distance(ring[right], hunter) ? left : right;
            }
            else if (before >= 0 && Vector2.Distance(runner, hunter) < Cut && Lead(Goal, runner, hunter) < 0f && Lead(before, runner, hunter) > 0f) (Goal, before) = (before, Goal);
            return ring[Goal];
        }

        /// <summary>O herói encostou nele. Falso enquanto ele ainda consegue escapar.</summary>
        public bool Touch(Vector2 runner, Vector2 hunter)
        {
            if (slipping > 0f) return false;
            if (slips++ >= Slips) return true;
            slipping = SlipSeconds;
            before = -1;
            for (int i = 0; i < ring.Length; i++) if (Vector2.Distance(ring[i], hunter) > Vector2.Distance(ring[Goal], hunter)) Goal = i;
            return false;
        }

        /// <summary>Um passo da fuga, de um instante para o outro.</summary>
        public Vector2 Run(Vector2 runner, Vector2 hunter, float ran, float seconds)
        {
            float speed = slipping > 0f ? SlipSpeed : SpeedAt(ran);
            slipping -= seconds;
            return Vector2.MoveTowards(runner, Next(runner, hunter), speed * seconds);
        }

        /// <param name="paused">Com a mochila ou a pausa aberta, ninguém corre.</param>
        /// <param name="move">Leva o fugitivo a um ponto, com a velocidade de agora.</param>
        /// <param name="slipped">Escapou por um triz.</param>
        /// <param name="done">Verdadeiro se o herói o pegou. Falso se desistiu.</param>
        public IEnumerator Play(Func<Vector2> runner, Func<Vector2> hunter, Func<bool> paused, Action<Vector2, Vector2> move, Action slipped, Action<bool> done)
        {
            float ran = 0f, passed = 0f;
            while (passed < GivesUp)
            {
                yield return null;
                if (paused()) continue;
                Vector2 here = runner(), chaser = hunter();
                float distance = Vector2.Distance(here, chaser);
                passed += Time.deltaTime;
                if (distance < Reach)
                {
                    int escaped = slips;
                    if (Touch(here, chaser))
                    {
                        done(true);
                        yield break;
                    }
                    if (slips > escaped) slipped();
                }
                if (distance > TooFar) break;
                if (distance > Waits)
                {
                    move(here, Vector2.zero);
                    continue;
                }
                ran += Time.deltaTime;
                var next = Run(here, chaser, ran, Time.deltaTime);
                move(next, (next - here) / Mathf.Max(Time.deltaTime, 0.0001f));
            }
            done(false);
        }
    }
}
