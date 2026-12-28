using System;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>Quem está escondido não aguenta ficar quieto: de tempos em tempos, o mais perto do herói solta um barulho.</summary>
    public sealed class HidingNoise : MonoBehaviour
    {
        [Serializable]
        struct Hidden
        {
            public NpcController who;
            [Tooltip("A marca de quem já foi achado.")] public string found;
            public Sprite balloon;
            public Sfx sound;
        }

        const float Every = 3.2f, Hearing = 11f, Seeing = 5f, SecondNote = 0.13f, Above = 1.3f;

        [SerializeField] string from, until;
        [SerializeField] Hidden[] children;
        [SerializeField] PlayerController player;
        [SerializeField] SceneDirector director;

        float wait = Every, echo;
        float echoVolume, echoTone;

        void Start() => enabled = GameSession.IsStory;

        void Update()
        {
            if (echo > 0f && (echo -= Time.deltaTime) <= 0f) SoundPlayer.Play(Sfx.Talk, echoVolume, echoTone);
            if (director.IsPlaying || !player.CanAct || !player.Story.Has(from) || player.Story.Has(until)) return;
            if ((wait -= Time.deltaTime) > 0f) return;
            wait = Every;
            int nearest = -1;
            float best = Hearing;
            for (int i = 0; i < children.Length; i++)
            {
                float distance = Vector2.Distance(children[i].who.transform.position, player.transform.position);
                if (player.Story.Has(children[i].found) || distance > best) continue;
                best = distance;
                nearest = i;
            }
            if (nearest < 0) return;
            var child = children[nearest];
            // de longe, só se ouve. De perto, um balão entrega o lugar
            if (best < Seeing) FloatingIcon.Show(child.balloon, (Vector2)child.who.transform.position + Vector2.up * Above);
            // quanto mais perto, mais alto. A risada são duas notas curtas, na voz da criança
            float volume = Mathf.Lerp(1f, 0.25f, best / Hearing), tone = child.who.Talker.Dialogue.Voice * 1.2f;
            SoundPlayer.Play(child.sound, volume, child.sound == Sfx.Talk ? tone : 1f);
            if (child.sound != Sfx.Talk) return;
            (echo, echoVolume, echoTone) = (SecondNote, volume, tone * 1.12f);
        }
    }
}
