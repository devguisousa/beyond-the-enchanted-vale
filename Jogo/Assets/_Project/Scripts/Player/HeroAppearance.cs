using System;
using EnchantedVale.Characters;
using EnchantedVale.Items;
using UnityEngine;

namespace EnchantedVale.Player
{
    /// <summary>Uma aparência do protagonista. Todas têm os mesmos quadros, na mesma ordem.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Hero Appearance")]
    public sealed class HeroAppearance : ScriptableObject
    {
        [Serializable] struct WeaponSheet { public WeaponStyle style; public Sprite[] frames; }

        [Tooltip("Estável: é ele que vai para o salvamento.")]
        [SerializeField] string id;
        [SerializeField] string displayName;
        [Tooltip("Como os textos se referem ao protagonista.")]
        [SerializeField] bool feminine;
        [SerializeField] Sprite picture;
        [SerializeField] CharacterSpriteSet spriteSet;
        [SerializeField] Sprite[] actionFrames;
        [Tooltip("Golpes de cada arma: oito quadros por vista, cinco vistas por movimento.")]
        [SerializeField] WeaponSheet[] weapons;
        [Tooltip("Especial da espada: dois movimentos seguidos.")]
        [SerializeField] Sprite[] specialFrames;
        [Tooltip("Doze espaços para comer e doze para a derrota.")]
        [SerializeField] Sprite[] lifeFrames;

        // só na cópia vestida: quem costura, e o que já ficou pronto
        Tailor tailor;
        bool dressedSet, dressedActions, dressedSpecial, dressedLife;
        readonly System.Collections.Generic.HashSet<WeaponStyle> dressedWeapons = new();

        public string Id => id;
        /// <summary>O nome das folhas deste corpo: é por ele que o guarda-roupa encontra os tons.</summary>
        public string Art => spriteSet.Get(Gait.Idle, Core.FacingView.South, 0).texture.name;
        public string DisplayName => displayName;
        public bool Feminine => feminine;
        public Sprite Picture => picture;
        public CharacterSpriteSet SpriteSet
        {
            get
            {
                if (tailor == null || dressedSet) return spriteSet;
                dressedSet = true;
                return spriteSet = spriteSet.Dressed(tailor.Dress);
            }
        }
        public Sprite[] ActionFrames => Worn(ref actionFrames, ref dressedActions);
        public Sprite[] SpecialFrames => Worn(ref specialFrames, ref dressedSpecial);
        public Sprite[] LifeFrames => Worn(ref lifeFrames, ref dressedLife);

        Sprite[] Worn(ref Sprite[] frames, ref bool done)
        {
            if (tailor == null || done) return frames;
            done = true;
            return frames = tailor.Dress(frames);
        }

        /// <summary>Uma cópia com as escolhas do jogador. As folhas são vestidas quando alguém precisa delas.</summary>
        public HeroAppearance Dressed(Tailor by)
        {
            var copy = Instantiate(this);
            copy.name = name;
            copy.tailor = by;
            copy.weapons = (WeaponSheet[])weapons.Clone();
            var first = copy.SpriteSet.Get(Gait.Idle, Core.FacingView.South, 0);
            // o retrato é um recorte do primeiro quadro parado
            copy.picture = by.Cut(first.texture, new Rect(first.rect.x + 18f, first.rect.yMax - 67f, 44f, 54f), new Vector2(0.5f, 0.5f), "retrato");
            return copy;
        }

        /// <summary>Veste o resto aos poucos, uma folha por passo, para não travar no primeiro golpe.</summary>
        public System.Collections.IEnumerator DressAll()
        {
            if (tailor == null) yield break;
            _ = ActionFrames;
            yield return null;
            _ = LifeFrames;
            yield return null;
            _ = SpecialFrames;
            foreach (var sheet in weapons)
            {
                yield return null;
                _ = WeaponFrames(sheet.style);
            }
        }

        public void Discard()
        {
            if (tailor == null) return;
            tailor.Discard();
            Destroy(spriteSet);
            Destroy(this);
        }

        public Sprite[] WeaponFrames(WeaponStyle style)
        {
            for (int i = 0; i < weapons.Length; i++)
            {
                if (weapons[i].style != style) continue;
                if (tailor != null && dressedWeapons.Add(style)) weapons[i].frames = tailor.Dress(weapons[i].frames);
                return weapons[i].frames;
            }
            throw new ArgumentOutOfRangeException(nameof(style), style, "Arma sem folha de golpes.");
        }
    }
}
