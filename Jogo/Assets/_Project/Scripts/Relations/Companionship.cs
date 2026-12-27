using System;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Relations
{
    /// <summary>Percebe quando o herói fica um tempo por perto, sem precisar falar nada.</summary>
    [RequireComponent(typeof(NpcController))]
    public sealed class Companionship : MonoBehaviour
    {
        public const float Distance = 2.2f;
        /// <summary>Em minutos do jogo, somados ao longo do dia.</summary>
        public const double MinutesNeeded = 20;
        const double LongestStep = 5; // dormir ou adiantar o relógio não conta

        [SerializeField] PlayerController player;
        [SerializeField] GameTime time;

        NpcController npc;
        double minutes, lastMinute;
        int day;

        /// <summary>O herói fez companhia hoje. O valor diz se rendeu um coração.</summary>
        public event Action<bool> Kept;

        void Awake() => npc = GetComponent<NpcController>();

        void Update()
        {
            double step = time.Clock.ElapsedMinutes - lastMinute;
            lastMinute = time.Clock.ElapsedMinutes;
            if (day != time.Clock.Day)
            {
                day = time.Clock.Day;
                minutes = 0;
            }
            string id = npc.Talker.Dialogue.Id;
            if (step is <= 0 or > LongestStep || npc.IsInside || !player.Relations.Knows(id) || player.Relations.KeptCompanyOn(id, day)) return;
            if (((Vector2)(player.transform.position - transform.position)).sqrMagnitude > Distance * Distance) return;
            minutes += step;
            if (minutes >= MinutesNeeded) Kept?.Invoke(player.Relations.KeepCompany(id, day, npc.Talker.Dialogue.RelationLimit));
        }
    }
}
