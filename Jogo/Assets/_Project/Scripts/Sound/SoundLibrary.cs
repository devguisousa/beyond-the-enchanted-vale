using System;
using System.Collections.Generic;
using UnityEngine;

namespace EnchantedVale.Sound
{
    /// <summary>Efeitos do jogo. O nome de cada um é o começo do nome dos arquivos em Audio/Sfx. Novos entram no fim.</summary>
    public enum Sfx
    {
        None, Swing, HeavySwing, Hit, HeavyHit, Critical, Block, PerfectBlock, Bow, Crossbow, Knife,
        Cast, CastFire, CastWater, Impact, ImpactFire, ImpactWater, Charge, Eclipse,
        HeroHurt, HeroFall, Dodge, Eat, LevelUp, StepGrass, StepStone,
        Mine, RockBreak, Pick, Coins, Door, Click, Page, Bag, Forge, Smelt, Plant, Harvest, Water, Chest,
        Slam, Claw, SlimeVoice, SlimeDeath, FungusVoice, FungusBurst, FungusDeath, TrollVoice, TrollDeath, RootVoice, RootDeath,
        WolfVoice, WolfHowl, WolfDeath, GhostVoice, GhostDeath,
        Whisper, MusicBox, Heartbeat, FarBell, FarCreak, FarCry, Breath, StepsBehind,
        CastOrb, CastBird, CastBubble, CastRune, FireWall, Whirlpool, MeteorFall, MeteorHit, BubblePop, LeviathanRoar, ChargeFire, ChargeWater,
        SlimeMurmur, SlimeWarn, SlimeLeap, FungusMurmur, FungusWarn, TrollMurmur, TrollWarn, TrollStrike, HeavyStep,
        RootMurmur, RootWarn, RootStrike, WolfMurmur, WolfWarn, WolfBite, GhostMurmur, GhostWarn, GhostCry,
        Talk,
        ReadyArcane, ReadyFire, ReadyWater,
        Rustle, Flutter,
        Whistle, WhistleOff, WhistleBoth
    }

    /// <summary>Os arquivos de cada efeito. Vários para o mesmo som evitam a repetição cansativa.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Sound Library")]
    public sealed class SoundLibrary : ScriptableObject
    {
        [Serializable] public struct Entry { public Sfx id; public AudioClip[] clips; }

        [SerializeField] Entry[] entries;

        Dictionary<Sfx, AudioClip[]> byId;

        public AudioClip[] Of(Sfx id)
        {
            if (byId == null)
            {
                byId = new Dictionary<Sfx, AudioClip[]>();
                foreach (var e in entries) byId[e.id] = e.clips;
            }
            return byId.TryGetValue(id, out var clips) ? clips : Array.Empty<AudioClip>();
        }

        void OnValidate() => byId = null;
        void OnEnable() => byId = null;
    }
}
