using System;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using EnchantedVale.Story;
using UnityEngine;

namespace EnchantedVale.Relations
{
    public enum Gesture { Wave, Praise, Hug }

    /// <summary>
    /// Responde a um aceno, a um elogio e a um abraço, do jeito da pessoa e conforme o que ela está vivendo. Abraço pede
    /// intimidade, menos nos momentos em que ela precisa de um. Com criança, o abraço vira um "toca aqui".
    /// </summary>
    [RequireComponent(typeof(DialogueTrigger))]
    public sealed class GestureReceiver : MonoBehaviour
    {
        [Serializable]
        public struct Moment
        {
            public string[] needs;
            public Gesture gesture;
            [TextArea] public string line;
        }

        const string Nothing = "nada";

        [SerializeField, TextArea] string wave, praise, hug, shy;
        [SerializeField] bool highFive;
        [SerializeField] Moment[] moments;

        DialogueTrigger talker;

        /// <summary>O gesto feito, e se foi bem recebido.</summary>
        public event Action<Gesture, bool> Received;

        void Awake() => talker = GetComponent<DialogueTrigger>();

        public string HintFor(PlayerController player) => player.Relations.Knows(talker.Dialogue.Id) ? "Gesto" : null;

        public void Ask(PlayerController player)
        {
            var options = new[] { ("Acenar", nameof(Gesture.Wave)), ("Elogiar", nameof(Gesture.Praise)), (highFive ? "Toca aqui!" : "Abraçar", nameof(Gesture.Hug)), ("Deixa pra lá", Nothing) };
            FindFirstObjectByType<SceneDirector>().Choose(options, chosen =>
            {
                if (chosen != Nothing) Give(player, Enum.Parse<Gesture>(chosen));
            });
        }

        public void Give(PlayerController player, Gesture gesture)
        {
            string id = talker.Dialogue.Id;
            // o que ela está vivendo agora vale mais que o jeito de sempre. O último da lista é o mais recente
            var moment = moments.LastOrDefault(m => m.gesture == gesture && m.needs.All(n => n[0] == '!' ? !player.Story.Has(n[1..]) : player.Story.Has(n)));
            bool isClose = highFive || player.Relations.LevelOf(id) >= RelationLevel.Friend;
            bool welcome = gesture != Gesture.Hug || isClose || moment.line != null;
            string line = moment.line ?? gesture switch { Gesture.Wave => wave, Gesture.Praise => praise, _ => isClose ? hug : shy };
            if (welcome) player.Relations.Greet(id, talker.Day, gesture, talker.Dialogue.RelationLimit);
            talker.Say(player, new[] { line }, () => Received?.Invoke(gesture, welcome));
        }
    }
}
