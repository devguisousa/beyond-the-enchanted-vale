using System;
using System.Collections;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// Vitrais tapados com tábuas. Abertos na ordem certa, o altar corre para o lado. Na ordem errada, todos se fecham de uma vez,
    /// e o barulho se ouve na torre.
    /// </summary>
    public sealed class GlassPuzzle : MonoBehaviour
    {
        const float SlamDelay = 0.7f, MoveSeconds = 2.2f, SlamLoudness = 18f;

        [SerializeField] string mark;
        [Tooltip("Na ordem em que devem ser abertos.")]
        [SerializeField] StainedGlass[] panes;
        [SerializeField] Transform altar;
        [SerializeField] Vector2 slide;

        Vector3 home;
        bool isBusy;
        public bool IsSolved { get; private set; }
        public bool CanTouch => !IsSolved && !isBusy;

        void Start()
        {
            home = altar.position;
            foreach (var pane in panes) pane.Join(this);
            if (!WorldAnchor.Hero.Story.Has(mark)) return;
            IsSolved = true;
            foreach (var pane in panes) pane.SetOpen(true);
            altar.position = home + (Vector3)slide;
        }

        public void Opened(StainedGlass pane)
        {
            int open = panes.Count(p => p.IsOpen);
            if (panes[open - 1] != pane) StartCoroutine(Slam());
            else if (open == panes.Length) StartCoroutine(Open());
        }

        IEnumerator Slam()
        {
            isBusy = true;
            yield return new WaitForSeconds(SlamDelay);
            foreach (var pane in panes) pane.SetOpen(false);
            SoundPlayer.PlayAt(Sfx.Slam, transform.position);
            CameraShake.Kick(4f);
            Noise.Make(transform.position, SlamLoudness);
            isBusy = false;
        }

        IEnumerator Open()
        {
            IsSolved = true;
            WorldAnchor.Hero.Story.Add(mark);
            yield return new WaitForSeconds(0.8f);
            SoundPlayer.PlayAt(Sfx.HeavyStep, altar.position);
            for (float t = 0f; t < 1f; t += Time.deltaTime / MoveSeconds)
            {
                var place = home + (Vector3)slide * Mathf.SmoothStep(0f, 1f, t);
                altar.position = new Vector3(Mathf.Round(place.x * 32f) / 32f, place.y);
                CameraShake.Kick(1f);
                yield return null;
            }
            altar.position = home + (Vector3)slide;
            SoundPlayer.PlayAt(Sfx.RockBreak, altar.position);
        }
    }
}
