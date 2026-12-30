using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// Algo que muda quando ninguém está olhando: a estátua baixa as mãos, a porta se abre, o banco ganha mais um.
    /// Só acontece com quem já viu de perto, para a pessoa duvidar da própria memória.
    /// </summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class ChangesUnseen : MonoBehaviour
    {
        const float SeenWithin = 5f, HalfWidth = 11.5f, HalfHeight = 8.5f, AwaySeconds = 4f;
        const string Flag = "Mudou:";

        [SerializeField] Sprite changed;
        [Tooltip("Único e estável: vai para o jogo salvo.")]
        [SerializeField] string id;

        float away;
        bool seen;

        public bool HasChanged { get; private set; }

        void Start()
        {
            if (WorldAnchor.Hero.Story.Has(Flag + id)) Change();
        }

        void Update()
        {
            if (HasChanged) return;
            Vector2 toHero = WorldAnchor.Hero.transform.position - transform.position;
            if (toHero.magnitude < SeenWithin) seen = true;
            // longe o bastante para o desenho inteiro estar fora da tela
            bool hidden = Mathf.Abs(toHero.x) > HalfWidth || Mathf.Abs(toHero.y) > HalfHeight;
            away = seen && hidden ? away + Time.deltaTime : 0f;
            if (away < AwaySeconds || !WorldAnchor.Hero.Mind.AllowsChange) return;
            WorldAnchor.Hero.Mind.Unsettle();
            WorldAnchor.Hero.Story.Add(Flag + id);
            Change();
        }

        void Change()
        {
            HasChanged = true;
            GetComponent<SpriteRenderer>().sprite = changed;
        }
    }
}
