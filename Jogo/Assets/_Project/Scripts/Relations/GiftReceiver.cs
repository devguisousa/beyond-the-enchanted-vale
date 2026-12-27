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
        [SerializeField] ItemData[] loved;
        [SerializeField] ItemData[] liked;
        [SerializeField] ItemData[] disliked;
        [SerializeField, TextArea] string[] lovedLines;
        [SerializeField, TextArea] string[] likedLines;
        [SerializeField, TextArea] string[] dislikedLines;

        DialogueTrigger talker;

        public event Action<GiftTaste> Received;

        void Awake() => talker = GetComponent<DialogueTrigger>();

        public GiftTaste TasteFor(ItemData item) =>
            loved.Contains(item) ? GiftTaste.Loved : liked.Contains(item) ? GiftTaste.Liked : disliked.Contains(item) ? GiftTaste.Disliked : GiftTaste.Neutral;

        /// <summary>Texto da ação, ou nulo se agora não dá para presentear.</summary>
        public string HintFor(PlayerController player)
        {
            var held = player.Inventory.Selected;
            if (held.IsEmpty || held.Item.SellPrice <= 0 || !player.Relations.CanGift(talker.Dialogue.Id, talker.Day)) return null;
            return "Dar " + held.Item.DisplayName.ToLower();
        }

        public void Give(PlayerController player)
        {
            if (HintFor(player) == null) return;
            var taste = TasteFor(player.Inventory.Selected.Item);
            player.Inventory.Items.RemoveAt(player.Inventory.SelectedIndex);
            player.Relations.Gift(talker.Dialogue.Id, talker.Day, taste, talker.Dialogue.RelationLimit);
            talker.Say(player, taste switch
            {
                GiftTaste.Loved => lovedLines,
                GiftTaste.Disliked => dislikedLines,
                _ => likedLines
            }, () => Received?.Invoke(taste));
        }
    }
}
