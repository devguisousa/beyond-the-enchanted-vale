using System.Collections.Generic;
using UnityEngine;

namespace EnchantedVale.NPCs
{
    /// <summary>
    /// Vizinhos que se encontram parados lado a lado se viram um para o outro e conversam um pouco, em balões.
    /// Quem está com o herói, trabalhando longe ou a caminho de algum lugar não entra.
    /// </summary>
    public sealed class Smalltalk : MonoBehaviour
    {
        const float Reach = 2.6f, LookEvery = 0.7f, ShortestTalk = 6f, LongestTalk = 11f, TurnSeconds = 1.9f, Rest = 22f;

        [SerializeField] NpcExpression[] people;

        sealed class Talk { public NpcExpression One, Other; public float End, NextTurn; public bool OtherSpeaks; }

        readonly List<Talk> talks = new();
        readonly Dictionary<NpcExpression, float> tiredUntil = new();
        float nextLook;

        public int Count => talks.Count;

        void Update()
        {
            for (int i = talks.Count - 1; i >= 0; i--) if (!Continue(talks[i])) End(i);
            if (Time.time < nextLook) return;
            nextLook = Time.time + LookEvery;
            for (int a = 0; a < people.Length; a++)
                for (int b = a + 1; b < people.Length; b++)
                    if (CanStart(people[a]) && CanStart(people[b]) && Near(people[a], people[b])) Start(people[a], people[b]);
        }

        static bool Near(NpcExpression a, NpcExpression b) => ((Vector2)(a.transform.position - b.transform.position)).sqrMagnitude < Reach * Reach;

        bool CanStart(NpcExpression who) => who.Npc.Partner == null && who.Npc.IsPaused && !(tiredUntil.TryGetValue(who, out float until) && Time.time < until);

        void Start(NpcExpression a, NpcExpression b)
        {
            a.Npc.Partner = b.Npc;
            b.Npc.Partner = a.Npc;
            talks.Add(new Talk { One = a, Other = b, End = Time.time + Random.Range(ShortestTalk, LongestTalk), OtherSpeaks = Random.value < 0.5f });
        }

        bool Continue(Talk talk)
        {
            if (Time.time > talk.End || !talk.One.Npc.IsFreeToTalk || !talk.Other.Npc.IsFreeToTalk) return false;
            if (Time.time < talk.NextTurn) return true;
            talk.NextTurn = Time.time + TurnSeconds;
            (talk.OtherSpeaks ? talk.Other : talk.One).Chat();
            talk.OtherSpeaks = !talk.OtherSpeaks;
            return true;
        }

        void End(int index)
        {
            var talk = talks[index];
            talks.RemoveAt(index);
            talk.One.Npc.Partner = talk.Other.Npc.Partner = null;
            tiredUntil[talk.One] = tiredUntil[talk.Other] = Time.time + Rest;
        }
    }
}
