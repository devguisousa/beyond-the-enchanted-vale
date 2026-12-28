using System.Collections.Generic;
using EnchantedVale.Progress;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>Página do caderno sobre o herói: nível, vida, energia e os três caminhos de talentos.</summary>
    public sealed class HeroPage
    {
        readonly VisualElement root, face, fill;
        readonly Label heroName, level, experience, stats, points, title, text;
        readonly Button learn;
        readonly Dictionary<Talent, Button> buttons = new();
        readonly Label[] branchTitles = new Label[3];
        HeroGrowth growth;
        Talent chosen;

        public HeroPage(VisualElement root, Sprite[] icons)
        {
            this.root = root;
            var side = Add(root, "hero-side");
            face = Add(side, "hero-face");
            heroName = Write(side, "hero-name");
            level = Write(side, "hero-level");
            var track = Add(side, "hero-track");
            fill = Add(track, "hero-fill");
            experience = Write(side, "hero-experience");
            stats = Write(side, "hero-stats");
            points = Write(side, "hero-points");
            var paths = Add(root, "hero-paths");
            for (int b = 0; b < 3; b++)
            {
                var column = Add(paths, null);
                column.AddToClassList("path");
                branchTitles[b] = Write(column, null);
                branchTitles[b].AddToClassList("path-title");
                var grid = Add(column, null);
                grid.AddToClassList("path-grid");
                foreach (var info in TalentInfo.All)
                    if ((int)info.Branch == b) grid.Add(buttons[info.Id] = TalentButton(info, icons[(int)info.Id]));
            }
            title = Write(root, "talent-title");
            text = Write(root, "talent-text");
            root.Add(learn = new Button { name = "talent-learn", text = "Aprender" });
            // segurar continua gastando pontos, para não clicar dezenas de vezes
            learn.clickable = new Clickable(Learn, 420, 90);
            learn.AddToClassList("wood-button");
        }

        public void Show(HeroGrowth hero, string name, Sprite portrait)
        {
            growth = hero;
            heroName.text = name;
            face.style.backgroundImage = new StyleBackground(portrait);
            Refresh();
        }

        void Learn()
        {
            growth.Learn(chosen);
            Refresh();
        }

        void Choose(Talent talent)
        {
            chosen = talent;
            Refresh();
        }

        void Refresh()
        {
            level.text = $"Nível {growth.Level}";
            fill.style.width = Length.Percent(growth.IsAtTop ? 100f : growth.Experience * 100f / growth.Needed);
            experience.text = growth.IsAtTop ? "Nível máximo" : $"{growth.Experience} / {growth.Needed}";
            stats.text = $"Vida {growth.MaxHealth:0}\nEnergia {growth.MaxEnergy:0}\nForça {Mathf.RoundToInt(growth.DamageWith(Items.ItemKind.Weapon) * 100f)}%\nMagia {Mathf.RoundToInt(growth.DamageWith(Items.ItemKind.Staff) * 100f)}%";
            points.text = growth.Points == 1 ? "1 ponto para usar" : growth.Points > 0 ? $"{growth.Points} pontos para usar" : "Sem pontos agora";
            for (int b = 0; b < 3; b++) branchTitles[b].text = TalentInfo.NameOf((Branch)b);
            foreach (var (talent, button) in buttons)
            {
                var info = TalentInfo.Of(talent);
                button.EnableInClassList("chosen", talent == chosen);
                button.EnableInClassList("locked", growth.SpentIn(info.Branch) < info.Needs && growth.RankOf(talent) == 0);
                button.EnableInClassList("ready", growth.CanLearn(talent));
                int rank = growth.RankOf(talent);
                button.Q("rank-fill").style.width = Length.Percent(rank * 100f / TalentInfo.MaxRank);
                button.EnableInClassList("complete", rank == TalentInfo.MaxRank);
                button.Q<Label>("rank").text = rank > 0 ? rank.ToString() : string.Empty;
            }
            ShowChosen();
        }

        void ShowChosen()
        {
            var info = TalentInfo.Of(chosen);
            int rank = growth.RankOf(chosen), missing = info.Needs - growth.SpentIn(info.Branch);
            title.text = $"{info.Name}   {rank}/{TalentInfo.MaxRank}" + (rank > 0 ? $"   agora {info.Amount(rank)}" : string.Empty);
            text.text = rank == TalentInfo.MaxRank ? info.Describe(rank)
                : missing > 0 ? $"{info.Describe(rank + 1)} Faltam {missing} {(missing == 1 ? "ponto" : "pontos")} em {TalentInfo.NameOf(info.Branch)}."
                : (rank > 0 ? "Próximo: " : string.Empty) + info.Describe(rank + 1);
            learn.SetEnabled(growth.CanLearn(chosen));
        }

        Button TalentButton(TalentInfo info, Sprite icon)
        {
            var button = new Button(() => Choose(info.Id)) { name = "talent-" + info.Id };
            button.AddToClassList("talent");
            var picture = new VisualElement { pickingMode = PickingMode.Ignore };
            picture.AddToClassList("talent-icon");
            picture.style.backgroundImage = new StyleBackground(icon);
            button.Add(picture);
            var track = Add(button, null);
            track.AddToClassList("rank-track");
            Add(track, "rank-fill");
            Write(button, "rank");
            return button;
        }

        static VisualElement Add(VisualElement parent, string name)
        {
            var element = new VisualElement { name = name, pickingMode = PickingMode.Ignore };
            parent.Add(element);
            return element;
        }

        static Label Write(VisualElement parent, string name)
        {
            var label = new Label { name = name, pickingMode = PickingMode.Ignore };
            parent.Add(label);
            return label;
        }
    }
}
