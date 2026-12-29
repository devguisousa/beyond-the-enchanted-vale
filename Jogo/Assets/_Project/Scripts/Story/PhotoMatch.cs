using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>
    /// A foto antiga sobre o lugar de hoje. Perto de onde ela foi tirada, o que sumiu aparece fora do lugar e apagado, e se encaixa
    /// conforme o herói chega ao ponto certo. Quando se encaixa, guarda a marca.
    /// </summary>
    public sealed class PhotoMatch : MonoBehaviour
    {
        const float Fits = 0.4f, Clearest = 0.72f, Slide = 0.3f, FadeSpeed = 1.6f, HoldSeconds = 0.5f;

        [SerializeField] PlayerController player;
        [SerializeField] SceneDirector director;
        [SerializeField] SpriteRenderer ghost;
        [Tooltip("De onde a foto foi tirada.")]
        [SerializeField] Vector2 spot;
        [SerializeField] float range = 6.5f;
        [SerializeField] string from, found, until;

        Vector2 home;
        float alpha, held;

        /// <summary>Quanto a foto está à mostra, de 0 a 1.</summary>
        public float Clarity => alpha;

        void Awake()
        {
            home = ghost.transform.position;
            ghost.enabled = false;
        }

        void Start() => enabled = GameSession.IsStory;

        void Update()
        {
            bool open = player.Story.Has(from) && !player.Story.Has(until);
            var offset = (Vector2)player.transform.position - spot;
            float distance = offset.magnitude;
            bool isFound = player.Story.Has(found);
            float goal = !open ? 0f : isFound ? Clearest : distance > range ? 0f : Mathf.Lerp(Clearest, 0.12f, distance / range);
            alpha = Mathf.MoveTowards(alpha, goal, FadeSpeed * Time.deltaTime);
            ghost.enabled = alpha > 0.01f;
            if (!ghost.enabled) return;
            var place = home + (isFound ? Vector2.zero : offset * Slide);
            ghost.transform.position = new Vector3(Mathf.Round(place.x * 32f) / 32f, Mathf.Round(place.y * 32f) / 32f);
            ghost.color = new Color(1f, 1f, 1f, alpha);
            if (isFound || !open || director.IsPlaying || !player.CanAct) return;
            held = distance < Fits ? held + Time.deltaTime : 0f;
            if (held < HoldSeconds) return;
            SoundPlayer.Play(Sfx.Page);
            player.Story.Add(found);
        }
    }
}
