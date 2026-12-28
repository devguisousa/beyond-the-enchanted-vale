using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using EnchantedVale.Settings;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace EnchantedVale.Forge
{
    /// <summary>
    /// Janela da ferraria. As peças ficam penduradas na parede; na folha de encomenda aparece o que
    /// muda e o que é preciso. Um botão só: derreter, fabricar, melhorar ou consertar.
    /// </summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class ForgeWindow : MonoBehaviour
    {
        enum Job { Smelt, Craft, Improve, Repair }

        /// <summary>Uma peça na parede: uma receita ou um espaço da mochila.</summary>
        readonly struct Piece
        {
            public readonly ItemStack Stack;
            public readonly ForgeCost Cost;
            public readonly int Index;

            public Piece(ItemStack stack, ForgeCost cost, int index)
            {
                Stack = stack;
                Cost = cost;
                Index = index;
            }
        }

        // medidas da parede desenhada em janela_ferraria.png
        const int PerRow = 5, MaxPieces = 15;
        const float PieceWidth = 58f, RowHeight = 51f;
        static readonly string[] Verbs = { "Derreter", "Fabricar", "Melhorar", "Consertar" };
        static readonly string[] Greetings = { "Trouxe minério? Joga aí que eu derreto.", "Escolhe. Se tiver o metal, sai hoje.", "Deixa eu ver o que dá pra melhorar.", "Me dá aqui. Já vi coisa pior." };

        VisualElement root, wall, parts;
        Label message, work, price;
        Button action;
        VisualElement coin;
        readonly Button[] tabs = new Button[4];
        ItemCard card;
        Pager pager;
        ForgeData forge;
        PlayerController player;
        Job job;
        int chosen, openedFrame;
        Piece[] pieces = Array.Empty<Piece>();

        public bool IsOpen => forge != null;
        Inventory Bag => player.Inventory.Items;
        Wallet Wallet => player.Inventory.Wallet;

        void Start()
        {
            root = GetComponent<UIDocument>().rootVisualElement.Q("forge");
            message = root.Q<Label>("forge-message");
            wall = root.Q("forge-wall");
            root.Q<Button>("forge-close").clicked += Close;
            for (int i = 0; i < tabs.Length; i++)
            {
                var target = (Job)i;
                tabs[i] = root.Q<Button>("forge-tab-" + i);
                tabs[i].clicked += () => ShowJob(target);
            }
            card = new ItemCard { name = "forge-card" };
            root.Q("forge-side").Add(card);
            card.Footer.Add(parts = new VisualElement { name = "forge-parts" });
            card.Footer.Add(action = new Button(Work) { name = "forge-action" });
            action.AddToClassList("wood-button");
            action.Add(work = Text(string.Empty, "add-text"));
            action.Add(coin = new VisualElement { pickingMode = PickingMode.Ignore });
            coin.AddToClassList("coin");
            action.Add(price = Text(string.Empty, "number"));
            root.Add(pager = new Pager("forge-pager", page => Choose(page * MaxPieces)));
            root.style.display = DisplayStyle.None;
        }

        public void Open(ForgeData data, PlayerController customer)
        {
            forge = data;
            player = customer;
            player.Lock();
            openedFrame = Time.frameCount;
            root.Q("forge-keeper").style.backgroundImage = new StyleBackground(data.Keeper);
            root.style.display = DisplayStyle.Flex;
            ShowJob(Job.Smelt);
        }

        void Update()
        {
            if (!IsOpen || Time.frameCount == openedFrame || Keyboard.current == null) return;
            if (Keyboard.current.escapeKey.wasPressedThisFrame || KeyMap.Pressed(Command.Bag)) Close();
        }

        void Close()
        {
            forge = null;
            root.style.display = DisplayStyle.None;
            player.Unlock();
        }

        void ShowJob(Job next)
        {
            job = next;
            chosen = 0;
            message.text = Greetings[(int)job];
            Refresh();
            if (pieces.Length > 0) root.Q<Button>("piece-0")?.Focus();
        }

        IEnumerable<Piece> Pieces()
        {
            if (job is Job.Smelt or Job.Craft)
                return (job == Job.Smelt ? forge.Smelting : forge.Crafting).Select((r, i) => new Piece(new ItemStack(r.result, 1), r.cost, i));
            var mine = Enumerable.Range(0, Bag.Capacity).Where(i => Smithing.CanWorkOn(Bag[i]));
            return job == Job.Improve
                ? mine.Where(i => Bag[i].Level < Quality.Max).Select(i => new Piece(Bag[i], forge.Upgrades[Bag[i].Level], i))
                : mine.Where(i => Bag[i].Endurance > 0 && Bag[i].Wear > 0).Select(i => new Piece(Bag[i], Smithing.RepairCost(Bag[i], forge), i));
        }

        void Work()
        {
            if (chosen >= pieces.Length) return;
            var piece = pieces[chosen];
            var result = job switch
            {
                Job.Smelt => Smithing.Make(Bag, Wallet, forge.Smelting[piece.Index]),
                Job.Craft => Smithing.Make(Bag, Wallet, forge.Crafting[piece.Index]),
                Job.Improve => Smithing.Improve(Bag, Wallet, piece.Index, forge),
                _ => Smithing.Repair(Bag, Wallet, piece.Index, forge)
            };
            if (result == ForgeResult.Done) SoundPlayer.Play(job == Job.Smelt ? Sfx.Smelt : Sfx.Forge);
            message.text = result switch
            {
                ForgeResult.Done => job switch { Job.Smelt => "Pronto. Cuidado que ainda tá quente.", Job.Craft => "Ficou boa. Essa eu assino.", Job.Improve => "Sente o peso. Mudou, né?", _ => "Nova de novo. Quase." },
                ForgeResult.NoCoins => "Ih, falta moeda. O carvão não sai de graça.",
                ForgeResult.NoIngredients => "Falta material. Na gruta tem.",
                ForgeResult.NoRoom => "Sua mochila tá cheia. Onde eu ponho?",
                _ => "Essa aí tá boa. Deixa quieta."
            };
            Refresh();
        }

        void Refresh()
        {
            for (int i = 0; i < tabs.Length; i++) tabs[i].EnableInClassList("active", i == (int)job);
            pieces = Pieces().ToArray();
            chosen = Mathf.Clamp(chosen, 0, Mathf.Max(0, pieces.Length - 1));
            wall.Clear();
            int page = chosen / MaxPieces;
            pager.Show(page, (pieces.Length + MaxPieces - 1) / MaxPieces);
            for (int i = 0; i < MaxPieces && page * MaxPieces + i < pieces.Length; i++)
            {
                var hung = Hang(page * MaxPieces + i);
                hung.style.left = i % PerRow * PieceWidth;
                hung.style.top = i / PerRow * RowHeight;
                wall.Add(hung);
            }
            if (pieces.Length == 0) wall.Add(Text(job == Job.Repair ? "Nada para consertar. Suas peças estão inteiras." : "Nenhuma peça para melhorar.", "shop-empty"));
            RefreshCard();
        }

        void RefreshCard()
        {
            bool any = chosen < pieces.Length;
            card.Footer.style.display = any ? DisplayStyle.Flex : DisplayStyle.None;
            if (!any)
            {
                card.Show(null, string.Empty);
                return;
            }
            var piece = pieces[chosen];
            card.Show(piece.Stack.Item, piece.Stack.Name, Details(piece.Stack), string.Empty);
            parts.Clear();
            foreach (var part in piece.Cost.ingredients) parts.Add(Part(part));
            var ready = Smithing.Check(Bag, Wallet, piece.Cost);
            work.text = ready switch { ForgeResult.NoIngredients => "Falta material", ForgeResult.NoCoins => "Faltam moedas", _ => Verbs[(int)job] };
            action.SetEnabled(ready == ForgeResult.Done);
            price.text = piece.Cost.coins.ToString();
        }

        string Details(ItemStack stack)
        {
            var item = stack.Item;
            if (job == Job.Repair) return $"Gastou {stack.Wear} de {stack.Endurance}.\nVolta a ficar inteira.";
            if (job == Job.Improve)
            {
                var better = new ItemStack(item, 1, 0, stack.Level + 1);
                string hits = stack.Endurance == 0 ? "Não quebra" : $"Resistência {stack.Endurance} > {better.Endurance}";
                return $"Qualidade: {Quality.Name(better.Level)}\n" + (item.Damage > 0f ? $"Dano {stack.Damage:0} > {better.Damage:0}\n" : string.Empty) + hits;
            }
            if (!item.IsForged) return $"{item.Description}\nVocê tem {Bag.CountOf(item)}.";
            return (item.Damage > 0f ? $"Dano {item.Damage:0}. " : string.Empty) + $"Força {item.Tier}. Resistência {item.Endurance}.\n{item.Description}";
        }

        void Choose(int index)
        {
            chosen = index;
            Refresh();
            root.Q<Button>("piece-" + index)?.Focus();
        }

        Button Hang(int index)
        {
            var piece = pieces[index];
            var hung = new Button(() => Choose(index)) { name = "piece-" + index };
            hung.AddToClassList("piece");
            hung.EnableInClassList("chosen", index == chosen);
            hung.EnableInClassList("lacking", Smithing.Check(Bag, Wallet, piece.Cost) != ForgeResult.Done);
            var icon = new VisualElement { pickingMode = PickingMode.Ignore };
            icon.AddToClassList("piece-icon");
            icon.style.backgroundImage = new StyleBackground(piece.Stack.Item.Icon);
            hung.Add(icon);
            hung.Add(new QualityMarks(piece.Stack));
            return hung;
        }

        VisualElement Part(Ingredient part)
        {
            int have = Bag.CountOf(part.item);
            var row = new VisualElement { pickingMode = PickingMode.Ignore, tooltip = part.item.DisplayName };
            row.AddToClassList("part");
            row.EnableInClassList("lacking", have < part.count);
            var icon = new VisualElement { pickingMode = PickingMode.Ignore };
            icon.AddToClassList("part-icon");
            icon.style.backgroundImage = new StyleBackground(part.item.Icon);
            row.Add(icon);
            row.Add(Text($"{have}/{part.count}", "part-count"));
            return row;
        }

        static Label Text(string content, string style)
        {
            var label = new Label(content) { pickingMode = PickingMode.Ignore };
            label.AddToClassList(style);
            return label;
        }
    }
}
