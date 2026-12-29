using System;
using System.Collections;
using EnchantedVale.Player;
using EnchantedVale.UI;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace EnchantedVale.World
{
    /// <summary>
    /// Carrega a região em que o herói entra e descarrega a que ele deixou. O vale, o vilarejo, as casas e a gruta ficam na cena principal,
    /// que nunca sai da memória.
    /// </summary>
    public sealed class RegionLoader : MonoBehaviour
    {
        public const string ScenePrefix = "Region_";

        [Serializable] public struct Region { public string id; public Rect area; }

        static RegionLoader current;

        [SerializeField] PlayerController player;
        [SerializeField] ScreenFader fader;
        [SerializeField] DayLighting lighting;
        [SerializeField] Region[] regions;

        /// <summary>A região carregada agora, ou nulo.</summary>
        public string Loaded { get; private set; }
        public bool IsBusy { get; private set; }

        void Awake() => current = this;

        /// <param name="via">A porta por onde passa, quando o destino é um lugar que se explora por dentro.</param>
        public static void Travel(string from, string to, string via = null)
        {
            if (current == null || current.IsBusy) return;
            current.IsBusy = true;
            current.player.Lock();
            current.fader.FadeWhile(current.Move(from, to, via), () =>
            {
                current.player.Unlock();
                current.IsBusy = false;
            });
        }

        bool IsRegion(string id) => Array.Exists(regions, r => r.id == id);

        string RegionAt(Vector2 point)
        {
            foreach (var region in regions) if (region.area.Contains(point)) return region.id;
            return null;
        }

        IEnumerator Move(string from, string to, string via)
        {
            if (IsRegion(to)) yield return Load(to);
            var door = via == null ? null : PlaceDoor.Between(to, from, via);
            var gate = via == null ? RegionGate.Between(to, from) : null;
            if (door != null) player.Teleport(door.Arrival, door.Look);
            else if (gate == null) Debug.LogError($"[Vale] Falta o portão de {to} para {from}");
            else player.Teleport(gate.Arrival, gate.Inward);
            if (Loaded != null && Loaded != to) yield return Unload(Loaded);
            Loaded = IsRegion(to) ? to : null;
        }

        IEnumerator Load(string id)
        {
            yield return SceneManager.LoadSceneAsync(ScenePrefix + id, LoadSceneMode.Additive);
            lighting.FindGlows();
        }

        IEnumerator Unload(string id)
        {
            yield return SceneManager.UnloadSceneAsync(ScenePrefix + id);
            // fechar a cena não solta os desenhos dela: sem isto, a memória cresce a cada região visitada
            yield return Resources.UnloadUnusedAssets();
            lighting.FindGlows();
        }

        /// <summary>Um jogo salvo dentro de uma região: carrega antes de devolver o controle.</summary>
        public void Restore()
        {
            var id = RegionAt(player.transform.position);
            if (id == null || id == Loaded || IsBusy) return;
            IsBusy = true;
            player.Lock();
            StartCoroutine(Wake(id));
        }

        IEnumerator Wake(string id)
        {
            yield return Load(id);
            Loaded = id;
            player.Unlock();
            IsBusy = false;
        }

        /// <summary>Quem desmaia longe acorda em casa: a região fica para trás.</summary>
        void Update()
        {
            if (IsBusy || Loaded == null || RegionAt(player.transform.position) == Loaded) return;
            IsBusy = true;
            StartCoroutine(LeaveBehind());
        }

        IEnumerator LeaveBehind()
        {
            yield return Unload(Loaded);
            Loaded = null;
            IsBusy = false;
        }
    }
}
