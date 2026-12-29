using System.Collections;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Tinta que se escreve sozinha no chão quando o herói chega perto, linha por linha. Não faz barulho nenhum.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class InkWriting : MonoBehaviour
    {
        const int LinePixels = 20, StepPixels = 4;

        [SerializeField] string id;
        [SerializeField] float reach = 3.4f, secondsPerStep = 0.028f;

        SpriteRenderer image;
        Sprite whole;
        Sprite[] parts;

        string Mark => "Tinta:" + id;

        void Awake()
        {
            image = GetComponent<SpriteRenderer>();
            whole = image.sprite;
            image.enabled = false;
        }

        IEnumerator Start()
        {
            var hero = WorldAnchor.Hero;
            if (!hero.Story.Has(Mark))
            {
                while (Vector2.Distance(hero.transform.position, transform.position) > reach || !hero.CanAct) yield return null;
                yield return Write();
                hero.Story.Add(Mark);
            }
            image.sprite = whole;
            image.enabled = true;
        }

        /// <summary>As linhas prontas ficam em uma peça, e a que está sendo escrita, em outra.</summary>
        IEnumerator Write()
        {
            var area = whole.rect;
            var line = new GameObject("Line").AddComponent<SpriteRenderer>();
            line.transform.SetParent(transform, false);
            line.sharedMaterial = image.sharedMaterial;
            line.sortingOrder = image.sortingOrder;
            int lines = Mathf.Max(1, Mathf.RoundToInt((area.height - 8f) / LinePixels));
            for (int k = 0; k < lines; k++)
            {
                float top = area.yMax - k * LinePixels, height = k == lines - 1 ? top - area.yMin : LinePixels;
                if (k > 0) Show(image, new Rect(area.x, top, area.width, area.yMax - top), area);
                for (float w = StepPixels; w < area.width; w += StepPixels)
                {
                    Show(line, new Rect(area.x, top - height, w, height), area);
                    yield return new WaitForSeconds(secondsPerStep);
                }
            }
            Destroy(line.gameObject);
        }

        /// <summary>Recorta um pedaço e o deixa no mesmo lugar que ele ocupa no desenho inteiro.</summary>
        void Show(SpriteRenderer target, Rect piece, Rect area)
        {
            if (target.sprite != null && target.sprite != whole) Destroy(target.sprite);
            var pivot = new Vector2((area.x + whole.pivot.x - piece.x) / piece.width, (area.y + whole.pivot.y - piece.y) / piece.height);
            target.sprite = Sprite.Create(whole.texture, piece, pivot, whole.pixelsPerUnit, 0, SpriteMeshType.FullRect);
            target.enabled = true;
        }
    }
}
