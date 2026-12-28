using System;
using System.Collections.Generic;
using EnchantedVale.Characters;
using EnchantedVale.Core;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.Menu
{
    /// <summary>A criação do protagonista: corpo, cores, penteado e acessório, com o resultado andando ao lado.</summary>
    public sealed class HeroEditor
    {
        sealed class Row { public string Key; public Func<int> Count; public Func<int, string> Name; public Func<int, Color32?> Swatch; public Label Value; public VisualElement Paint; }

        static readonly FacingView[] Turn = { FacingView.South, FacingView.SouthEast, FacingView.East, FacingView.NorthEast, FacingView.North };

        readonly GameCatalog catalog;
        readonly VisualElement picture;
        readonly List<Row> rows = new();
        readonly Dictionary<string, int> choice = new();
        readonly VisualElement bodies;
        HeroAppearance body, worn;
        int turned, step;

        public HeroAppearance Body => body;
        public HeroLook Look => new() { skin = choice["skin"], hair = choice["hair"], coat = choice["coat"], scarf = choice["scarf"], trousers = choice["trousers"], hairstyle = choice["hairstyle"], accessory = choice["accessory"] };

        /// <param name="onBody">Depois de escolher o corpo, para o foco ir ao nome.</param>
        public HeroEditor(VisualElement root, GameCatalog catalog, Action onBody)
        {
            this.catalog = catalog;
            picture = root.Q("hero-preview-picture");
            bodies = root.Q("appearance-row");
            foreach (var appearance in catalog.Appearances)
            {
                var button = new Button { name = "appearance-" + appearance.Id, text = appearance.DisplayName };
                button.AddToClassList("appearance");
                button.clicked += () =>
                {
                    Choose(appearance);
                    onBody();
                };
                bodies.Add(button);
            }
            var list = root.Q("look-rows");
            AddColor(list, "skin", "Pele", "pele");
            AddRow(list, new Row { Key = "hairstyle", Count = () => catalog.Wardrobe.Hairs.Count, Name = i => catalog.Wardrobe.Hairs[i] }, "Penteado");
            AddColor(list, "hair", "Cabelo", "cabelo");
            AddColor(list, "coat", "Casaco", "casaco");
            AddColor(list, "scarf", "Cachecol", "cachecol");
            AddColor(list, "trousers", "Calça", "calca");
            AddRow(list, new Row { Key = "accessory", Count = () => catalog.Wardrobe.Accessories.Count, Name = i => catalog.Wardrobe.Accessories[i] }, "Acessório");
            root.Q<Button>("look-random").clicked += Surprise;
            root.Q<Button>("hero-turn").clicked += () => { turned = (turned + 1) % Turn.Length; Paint(); };
            picture.schedule.Execute(() => { step++; Paint(); }).Every(110);
            Choose(catalog.Appearances[0]);
        }

        void AddColor(VisualElement list, string key, string title, string part) => AddRow(list, new Row
        {
            Key = key,
            Count = () => catalog.Wardrobe.PartOf(body.Art, part).options.Length,
            Name = i => catalog.Wardrobe.PartOf(body.Art, part).options[i].name,
            Swatch = i => { var tones = catalog.Wardrobe.PartOf(body.Art, part).options[i].to; return Wardrobe.ToColor(tones[tones.Length / 3]); },
        }, title);

        void AddRow(VisualElement list, Row row, string title)
        {
            choice[row.Key] = 0;
            var line = new VisualElement();
            line.AddToClassList("look-row");
            var label = new Label(title);
            label.AddToClassList("look-title");
            line.Add(label);
            line.Add(Arrow(row, "<", "back", -1));
            var middle = new VisualElement();
            middle.AddToClassList("look-value");
            if (row.Swatch != null)
            {
                middle.Add(row.Paint = new VisualElement());
                row.Paint.AddToClassList("look-swatch");
            }
            middle.Add(row.Value = new Label());
            line.Add(middle);
            line.Add(Arrow(row, ">", "next", 1));
            list.Add(line);
            rows.Add(row);
        }

        Button Arrow(Row row, string text, string direction, int by)
        {
            var arrow = new Button(() =>
            {
                int count = row.Count();
                choice[row.Key] = (choice[row.Key] + by + count) % count;
                Refresh();
            }) { name = $"look-{row.Key}-{direction}", text = text };
            arrow.AddToClassList("wood-button");
            arrow.AddToClassList("look-arrow");
            return arrow;
        }

        void Choose(HeroAppearance appearance)
        {
            body = appearance;
            foreach (var button in bodies.Children()) button.EnableInClassList("chosen", button.name == "appearance-" + appearance.Id);
            Refresh();
        }

        void Surprise()
        {
            foreach (var row in rows) choice[row.Key] = UnityEngine.Random.Range(0, row.Count());
            Refresh();
        }

        void Refresh()
        {
            foreach (var row in rows)
            {
                int now = choice[row.Key];
                row.Value.text = row.Name(now);
                if (row.Paint != null) row.Paint.style.backgroundColor = (Color)row.Swatch(now).Value;
            }
            Discard();
            worn = catalog.Dressed(body.Id, Look);
            Paint();
        }

        void Paint()
        {
            if (worn == null) return;
            picture.style.backgroundImage = new StyleBackground(worn.SpriteSet.Get(Gait.Walk, Turn[turned], step % CharacterSpriteSet.FramesPerCycle));
        }

        public void Discard()
        {
            if (worn != null) worn.Discard();
            worn = null;
        }
    }
}
