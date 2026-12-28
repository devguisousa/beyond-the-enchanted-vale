using System;
using System.Collections.Generic;
using EnchantedVale.Player;
using EnchantedVale.Settings;
using EnchantedVale.Sound;
using EnchantedVale.World;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>
    /// O mapa de papel da família. O que não foi visitado é só rascunho a carvão, sem nome; cada região ganha tinta na primeira visita.
    /// </summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class WorldMap : MonoBehaviour
    {
        const string Visited = "Mapa:";

        [Serializable]
        public struct Place
        {
            [Tooltip("Id da região, de Places.")] public string id;
            public Sprite ink;
            [Tooltip("Em pixels do desenho.")] public Vector2 center, name;
        }

        [SerializeField] PlayerController player;
        [SerializeField] MusicDirector places;
        [SerializeField] Sprite paper, pin;
        [SerializeField] Place[] regions;

        readonly Dictionary<string, (VisualElement ink, Label name)> drawn = new();
        VisualElement root, marker;
        string region;

        public bool IsOpen { get; private set; }

        void Start()
        {
            root = GetComponent<UIDocument>().rootVisualElement.Q("world-map");
            var sheet = root.Q("world-sheet");
            sheet.style.backgroundImage = new StyleBackground(paper);
            foreach (var place in regions)
            {
                var ink = new VisualElement { name = "ink-" + place.id, pickingMode = PickingMode.Ignore };
                ink.AddToClassList("world-ink");
                ink.style.backgroundImage = new StyleBackground(place.ink);
                sheet.Add(ink);
                var label = new Label(Places.NameOf(place.id)) { pickingMode = PickingMode.Ignore };
                label.AddToClassList("world-name");
                label.style.left = place.name.x - 80f;
                label.style.top = place.name.y;
                drawn[place.id] = (ink, label);
            }
            foreach (var (_, label) in drawn.Values) sheet.Add(label);
            sheet.Add(marker = new VisualElement { name = "world-pin", pickingMode = PickingMode.Ignore });
            marker.style.backgroundImage = new StyleBackground(pin);
            root.style.display = DisplayStyle.None;
        }

        public bool Knows(string id) => player.Story.Has(Visited + id);

        void Update()
        {
            var here = Places.RegionOf(places.PlaceAt(player.transform.position));
            // a ruína fica debaixo da gruta: no mapa, é o mesmo lugar
            if (here == "ruina") here = "gruta";
            if (here != null && here != region)
            {
                region = here;
                player.Story.Add(Visited + here);
            }
            if (Keyboard.current == null) return;
            if (IsOpen && (KeyMap.Pressed(Command.Map) || Keyboard.current.escapeKey.wasPressedThisFrame)) SetOpen(false);
            else if (!IsOpen && player.CanAct && KeyMap.Pressed(Command.Map)) SetOpen(true);
            if (IsOpen) marker.style.opacity = Time.unscaledTime % 1.1f < 0.75f ? 1f : 0.35f;
        }

        void SetOpen(bool open)
        {
            IsOpen = open;
            SoundPlayer.Play(Sfx.Page);
            root.style.display = open ? DisplayStyle.Flex : DisplayStyle.None;
            if (!open)
            {
                player.Unlock();
                return;
            }
            player.Lock();
            foreach (var place in regions)
            {
                var show = Knows(place.id) ? DisplayStyle.Flex : DisplayStyle.None;
                drawn[place.id].ink.style.display = drawn[place.id].name.style.display = show;
                if (place.id != region) continue;
                marker.style.left = place.center.x - 6f;
                marker.style.top = place.center.y - 13f;
            }
            root.Q<Label>("world-count").text = $"{Array.FindAll(regions, r => Knows(r.id)).Length} de {regions.Length} regiões";
        }
    }
}
