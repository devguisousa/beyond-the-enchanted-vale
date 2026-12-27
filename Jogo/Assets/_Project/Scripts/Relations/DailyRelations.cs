using EnchantedVale.Player;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Relations
{
    /// <summary>Avisa as relações quando um dia começa.</summary>
    public sealed class DailyRelations : MonoBehaviour
    {
        [SerializeField] GameTime time;
        [SerializeField] PlayerController player;

        void OnEnable() => time.DayStarted += StartDay;
        void OnDisable() => time.DayStarted -= StartDay;
        void StartDay(int day) => player.Relations.StartDay(day);
    }
}
