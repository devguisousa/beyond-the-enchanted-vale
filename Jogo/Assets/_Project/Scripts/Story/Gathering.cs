using System;
using EnchantedVale.Characters;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>
    /// Uma festa: entre duas marcas da história, cada pessoa fica no seu lugar em vez de seguir a rotina, e o relógio só anda
    /// quando as cenas mandam. Quando acaba, todo mundo volta para casa a pé.
    /// </summary>
    public sealed class Gathering : MonoBehaviour
    {
        [Serializable]
        struct Spot
        {
            public NpcController who;
            public Vector2 place, look;
            [Tooltip("Opcional: depois desta marca, muda para o segundo lugar.")] public string moves;
            public Vector2 thenPlace, thenLook;
        }

        [SerializeField] string from, until;
        [Tooltip("O que se ouve ao tentar dormir no meio disso.")]
        [SerializeField] string excuse;
        [SerializeField] Spot[] spots;
        [SerializeField] PlayerController player;
        [SerializeField] SceneDirector director;
        [SerializeField] GameTime time;

        const float NoticeDistance = 1.7f;

        CharacterView[] views;
        bool isOn;

        void Start()
        {
            enabled = GameSession.IsStory;
            views = Array.ConvertAll(spots, s => s.who.GetComponent<CharacterView>());
        }

        void Update()
        {
            bool now = player.Story.Has(from) && !player.Story.Has(until);
            if (now != isOn)
            {
                isOn = now;
                time.IsHeld = now;
                time.Excuse = excuse;
                if (!now) Release();
            }
            if (!isOn || director.IsPlaying) return;
            for (int i = 0; i < spots.Length; i++)
            {
                var spot = spots[i];
                if (!string.IsNullOrEmpty(spot.moves) && player.Story.Has(spot.moves)) (spot.place, spot.look) = (spot.thenPlace, spot.thenLook);
                if (!spot.who.IsPuppet) Settle(spot);
                var toPlayer = (Vector2)player.transform.position - spot.place;
                views[i].Tick(Vector2.zero, spot.who.IsTalking || toPlayer.magnitude < NoticeDistance ? toPlayer : spot.look, Time.deltaTime);
            }
        }

        static void Settle(Spot spot)
        {
            spot.who.IsPuppet = true;
            spot.who.StepOut();
            var body = spot.who.GetComponent<Rigidbody2D>();
            spot.who.transform.position = body.position = spot.place;
        }

        void Release()
        {
            foreach (var spot in spots)
            {
                if (director.Directs(spot.who)) continue; // está em cena: quem libera é ela
                spot.who.IsPuppet = false;
                spot.who.Resume();
            }
        }
    }
}
