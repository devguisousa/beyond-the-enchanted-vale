using System.Collections.Generic;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Capim, flores e folhagem que se mexem quando o herói passa por dentro, com o farfalhar.</summary>
    public sealed class Undergrowth : MonoBehaviour
    {
        const float Width = 0.55f, Depth = 0.4f, SoundGap = 0.28f, SlowestStir = 0.5f;

        [SerializeField] PlayerController hero;
        [Tooltip("Plantas que balançam com o vento.")]
        [SerializeField] SpriteLoop[] plants;

        readonly Dictionary<Vector2Int, List<SpriteLoop>> cells = new();
        Vector2 last;
        float nextSound;

        /// <summary>Quantas plantas estão se mexendo agora por causa do herói.</summary>
        public int Stirred { get; private set; }

        void Start()
        {
            if (hero == null) hero = WorldAnchor.Hero;
            last = hero.transform.position;
            foreach (var plant in plants)
            {
                var cell = CellOf(plant.transform.position);
                if (!cells.TryGetValue(cell, out var list)) cells[cell] = list = new List<SpriteLoop>();
                list.Add(plant);
            }
        }

        static Vector2Int CellOf(Vector2 place) => Vector2Int.FloorToInt(place);

        void Update()
        {
            Vector2 here = hero.transform.position;
            Vector2 step = here - last;
            last = here;
            Stirred = 0;
            // teleporte não é passo, e quem está parado não mexe em nada
            if (step.sqrMagnitude > 1f || Time.deltaTime <= 0f || step.magnitude / Time.deltaTime < SlowestStir) return;
            var center = CellOf(here);
            for (int x = -1; x <= 1; x++)
                for (int y = -1; y <= 1; y++)
                    if (cells.TryGetValue(center + new Vector2Int(x, y), out var list))
                        foreach (var plant in list) Touch(plant, here, step.x);
            if (Stirred == 0 || Time.time < nextSound) return;
            nextSound = Time.time + SoundGap;
            SoundPlayer.Play(Sfx.Rustle, 0.5f);
        }

        void Touch(SpriteLoop plant, Vector2 here, float direction)
        {
            Vector2 offset = (Vector2)plant.transform.position - here;
            if (Mathf.Abs(offset.x) > Width || Mathf.Abs(offset.y) > Depth) return;
            plant.Stir(direction);
            Stirred++;
        }
    }
}
