using System;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.Items;
using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.Relations
{
    /// <summary>Pessoa que aceita presentes, com o seu gosto e as suas respostas.</summary>
    [RequireComponent(typeof(DialogueTrigger))]
    public sealed class GiftReceiver : MonoBehaviour
    {
        const int ThanksCount = 2;

        [SerializeField] ItemData[] loved;
        [SerializeField] ItemData[] liked;
        [SerializeField] ItemData[] disliked;
        [Tooltip("O que a pessoa dá em troca, em outro dia.")]
        [SerializeField] ItemData thanks;
        [SerializeField, TextArea] string[] lovedLines;
        [SerializeField, TextArea] string[] likedLines;
        [SerializeField, TextArea] string[] dislikedLines;

        const string TastePrefix = "Gosto:";

        DialogueTrigger talker;

        public event Action<GiftTaste> Received;

        void Awake() => talker = GetComponent<DialogueTrigger>();

        /// <summary>O que o herói já descobriu, dando de presente, que a pessoa gosta.</summary>
        public static string[] KnownTastes(Saving.StoryFlags story, string person)
        {
            var start = TastePrefix + person + "=";
            return story.ToArray().Where(f => f.StartsWith(start)).Select(f => f[start.Length..]).ToArray();
        }

        public GiftTaste TasteFor(ItemData item) =>
            loved.Contains(item) ? GiftTaste.Loved : liked.Contains(item) ? GiftTaste.Liked : disliked.Contains(item) ? GiftTaste.Disliked : GiftTaste.Neutral;

        /// <summary>Texto da ação, ou nulo se agora não dá para presentear.</summary>
        public string HintFor(PlayerController player)
        {
            var held = player.Inventory.Selected;
            if (held.IsEmpty || held.Item.SellPrice <= 0 || !player.Relations.CanGift(talker.Dialogue.Id, talker.Day)) return null;
            return "Dar " + held.Item.DisplayName.ToLower();
        }

        /// <summary>Entrega a retribuição, se houver uma guardada e lugar na mochila. Devolve o aviso, ou nulo.</summary>
        public string Repay(PlayerController player)
        {
            string id = talker.Dialogue.Id;
            if (!player.Relations.WantsToRepay(id, talker.Day) || !player.Inventory.Items.CanAdd(thanks, ThanksCount)) return null;
            player.Inventory.Items.Add(thanks, ThanksCount);
            player.Relations.Repaid(id);
            return $"{talker.Dialogue.SpeakerName} te deu {ThanksCount} {thanks.DisplayName.ToLower()}.";
        }

        public void Give(PlayerController player)
        {
            if (HintFor(player) == null) return;
            var item = player.Inventory.Selected.Item;
            var taste = TasteFor(item);
            player.Inventory.Items.RemoveAt(player.Inventory.SelectedIndex);
            if (taste is GiftTaste.Loved or GiftTaste.Liked) player.Story.Add(TastePrefix + talker.Dialogue.Id + "=" + item.DisplayName.ToLower());
            player.Relations.Gift(talker.Dialogue.Id, talker.Day, item.Id, taste, talker.Dialogue.RelationLimit);
            talker.Say(player, taste switch
            {
                GiftTaste.Loved => lovedLines,
                GiftTaste.Disliked => dislikedLines,
                _ => likedLines
            }, () => Received?.Invoke(taste));
        }
    }
}
