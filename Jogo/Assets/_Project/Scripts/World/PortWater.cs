using System;
using System.Collections;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// A água do porto afundado, em três alturas. Alta, só os patamares ficam de fora; média, aparecem a arcada e o armazém; baixa,
    /// dá para andar no chão. Uma jangada só liga dois patamares quando a água está na altura deles.
    /// </summary>
    public sealed class PortWater : MonoBehaviour
    {
        const string FirstWheel = "Porto:roda1", Low = "Porto:agua_baixa";
        const float Seconds = 2.2f;

        [Serializable] sealed class Raft
        {
            public SpriteRenderer image;
            [Tooltip("Em que nível da água ela serve de ponte.")] public int level;
            [Tooltip("Fecham as pontas quando ela não está na altura.")] public Collider2D[] ends;
            [NonSerialized] public Vector3 place;
        }

        static PortWater current;

        [Tooltip("Baixa, média e alta, nesta ordem.")]
        [SerializeField] SpriteRenderer[] waters;
        [Tooltip("Fecham a arcada e o armazém com a água alta.")] [SerializeField] Collider2D[] overMid;
        [Tooltip("Fecham o chão enquanto ele está debaixo d'água.")] [SerializeField] Collider2D[] overFloor;
        [SerializeField] Rect[] mid, floor;
        [SerializeField] Raft[] rafts;
        [Tooltip("O que só se vê com a água média ou baixa.")] [SerializeField] GameObject[] midThings;
        [Tooltip("O que só se vê com a água baixa.")] [SerializeField] GameObject[] floorThings;

        PlayerController hero;

        /// <summary>2 alta, 1 média, 0 baixa.</summary>
        public int Level { get; private set; } = 2;
        public bool IsMoving { get; private set; }

        /// <summary>Este ponto está debaixo d'água agora?</summary>
        public static bool Covers(Vector2 point) => current != null && (current.Level >= 1 && current.floor.Any(r => r.Contains(point)) || current.Level == 2 && current.mid.Any(r => r.Contains(point)));

        int Wanted => !hero.Story.Has(FirstWheel) ? 2 : hero.Story.Has(Low) ? 0 : 1;

        void Awake()
        {
            current = this;
            foreach (var raft in rafts) raft.place = raft.image.transform.position;
        }

        void OnDestroy()
        {
            if (current == this) current = null;
        }

        void Start()
        {
            hero = WorldAnchor.Hero;
            // a água só segura quem não é dela
            foreach (var drowned in FindObjectsByType<Drowned>(FindObjectsSortMode.None))
                foreach (var barrier in overMid.Concat(overFloor)) Physics2D.IgnoreCollision(drowned.GetComponent<Collider2D>(), barrier);
            Level = Wanted;
            Settle();
        }

        /// <summary>A primeira roda leva da alta à média, e de volta. A segunda, da média à baixa.</summary>
        public void Turn(bool first)
        {
            if (IsMoving) return;
            var story = hero.Story;
            if (first && story.Has(FirstWheel))
            {
                story.Remove(FirstWheel);
                story.Remove(Low);
            }
            else if (first) story.Add(FirstWheel);
            else if (story.Has(Low)) story.Remove(Low);
            else story.Add(Low);
            StartCoroutine(Move(Wanted));
        }

        IEnumerator Move(int next)
        {
            IsMoving = true;
            int before = Level;
            SoundPlayer.Play(Sfx.Whirlpool);
            CameraShake.Kick(2f);
            // subindo, fecha antes de cobrir; descendo, só abre quando secou
            if (next > before) Close(next);
            for (float t = 0f; t < 1f; t += Time.deltaTime / Seconds)
            {
                // em degraus: água não some como fumaça
                float step = Mathf.Ceil(t * 6f) / 6f;
                for (int i = 0; i < waters.Length; i++) waters[i].color = new Color(1f, 1f, 1f, i == next ? step : i == before ? 1f - step : 0f);
                foreach (var raft in rafts) raft.image.transform.position = raft.place + Vector3.up * Mathf.Lerp(Float(raft, before), Float(raft, next), step);
                yield return null;
            }
            Level = next;
            Settle();
            IsMoving = false;
        }

        static float Float(Raft raft, int level) => level >= raft.level ? 0f : -0.8f * (raft.level - level);

        void Close(int level)
        {
            foreach (var c in overMid) c.enabled = level == 2;
            foreach (var c in overFloor) c.enabled = level >= 1;
            foreach (var raft in rafts)
                foreach (var end in raft.ends) end.enabled = level != raft.level;
        }

        void Settle()
        {
            for (int i = 0; i < waters.Length; i++) waters[i].color = new Color(1f, 1f, 1f, i == Level ? 1f : 0f);
            foreach (var raft in rafts) raft.image.transform.position = raft.place + Vector3.up * Float(raft, Level);
            foreach (var thing in midThings) thing.SetActive(Level <= 1);
            foreach (var thing in floorThings) thing.SetActive(Level == 0);
            Close(Level);
        }
    }
}
