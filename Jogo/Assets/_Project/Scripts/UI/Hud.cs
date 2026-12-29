using EnchantedVale.Combat;
using EnchantedVale.Dialogue;
using EnchantedVale.Forge;
using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Progress;
using EnchantedVale.Shop;
using EnchantedVale.Sound;
using EnchantedVale.Story;
using EnchantedVale.World;
using EnchantedVale.Settings;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>Relógio, dica de ação, barra rápida e janela do inventário.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class Hud : MonoBehaviour
    {
        [SerializeField] PlayerController player;
        [SerializeField] PlayerInteractor interactor;
        [SerializeField] GameTime time;
        [SerializeField] QuestLog quests;
        [Tooltip("Todas as pessoas do jogo, para a página de relações.")]
        [SerializeField] DialogueData[] people;
        [SerializeField] MemoryArt memoryArt;
        [Tooltip("Desenho de cada talento, na ordem de Talent.")]
        [SerializeField] Sprite[] talentIcons;

        readonly SlotView[] hotbar = new SlotView[PlayerInventory.HotbarSize];
        readonly SlotView[] bag = new SlotView[PlayerInventory.Capacity];
        VisualElement hintRow, giftRow, gestureRow, window, bagPage, notebook, heroNotes, experience;
        Button bagTab, peopleTab, heroTab, diaryTab;
        VisualElement diaryNotes;
        DiaryPage diaryPage;
        Label goal;
        const float GoalSeconds = 7f;
        float goalLeft;
        string goalOwner;
        readonly System.Collections.Generic.List<(string quest, string text)> goals = new();
        Label level;
        PeoplePage peoplePage;
        int embroidered = -1;
        HeroPage heroPage;

        enum Page { Bag, Hero, People, Diary }
        Label gift, notice;
        VisualElement root, bottom, vitals, health, energy, special, specialHint, eatRow, hints;
        HeroCombat combat;
        DialogueBox talk;
        ShopWindow shop;
        StorageWindow storage;
        PlacedChests placed;
        Label eatHint;
        ForgeWindow forge;
        const float BannerDelay = 0.8f, BannerSeconds = 3.6f;

        float noticeUntil, savedUntil, bannerFrom = -99f;
        VisualElement banner;
        Label bannerTitle, bannerGains;
        Label saved;
        Label clock, hint, itemName, coins;
        PlayerInventory inventory;
        ItemCard card;
        int shownClock = -1;
        string shownHint;
        int picked = -1;

        public bool IsBagOpen { get; private set; }

        static Hud current;

        /// <summary>O mouse está sobre um botão ou janela: o clique é da interface, e não um golpe.</summary>
        public static bool IsPointerOverUi => current != null && Mouse.current != null && current.IsUiAt(PointerInPanel());

        public bool IsUiAt(Vector2 panelPoint) => root.panel.Pick(panelPoint) != null;

        static Vector2 PointerInPanel()
        {
            var mouse = Mouse.current.position.ReadValue();
            return RuntimePanelUtils.ScreenToPanel(current.root.panel, new Vector2(mouse.x, Screen.height - mouse.y));
        }

        void Start()
        {
            current = this;
            combat = player.GetComponent<HeroCombat>();
            inventory = player.Inventory;
            root = GetComponent<UIDocument>().rootVisualElement;
            bottom = root.Q("bottom");
            talk = FindFirstObjectByType<DialogueBox>();
            shop = FindFirstObjectByType<ShopWindow>();
            storage = GetComponent<StorageWindow>();
            placed = FindFirstObjectByType<PlacedChests>();
            forge = FindFirstObjectByType<ForgeWindow>();
            vitals = root.Q("vitals");
            health = root.Q("health-fill");
            energy = root.Q("energy-fill");
            foreach (var track in new[] { health.parent, energy.parent })
            {
                var stroke = new VisualElement { name = "vitals-stroke", pickingMode = PickingMode.Ignore };
                stroke.style.position = Position.Absolute;
                stroke.style.left = stroke.style.right = Length.Percent(-3f);
                stroke.style.top = Length.Percent(6f);
                stroke.style.height = Length.Percent(88f);
                stroke.style.rotate = new Rotate(strokes.Count == 0 ? -1.5f : 1f);
                stroke.style.backgroundColor = new Color(0.07f, 0.08f, 0.17f, 0.98f);
                stroke.style.display = DisplayStyle.None;
                track.Add(stroke);
                strokes.Add(stroke);
            }
            special = root.Q("special-fill");
            specialHint = root.Q("special-hint");
            notice = root.Q<Label>("notice");
            notice.text = string.Empty;
            saved = root.Q<Label>("saved-note");
            banner = root.Q("level-banner");
            bannerTitle = root.Q<Label>("level-title");
            bannerGains = root.Q<Label>("level-gains");
            player.Growth.LeveledUp += AnnounceLevel;
            eatRow = root.Q("eat-row");
            eatHint = root.Q<Label>("eat-hint");
            eatRow.style.display = DisplayStyle.None;
            inventory.Received += ShowNotice;
            inventory.Warned += ShowWarning;
            clock = root.Q<Label>("clock");
            hint = root.Q<Label>("hint");
            hintRow = root.Q("hint-row");
            hints = root.Q("hints");
            window = root.Q("bag");
            itemName = root.Q<Label>("item-name");
            coins = root.Q<Label>("coins");
            window.style.display = DisplayStyle.None;
            hintRow.style.visibility = Visibility.Hidden;
            gift = root.Q<Label>("gift-hint");
            giftRow = root.Q("gift-row");
            giftRow.style.display = DisplayStyle.None;
            (gestureRow = root.Q("gesture-row")).style.display = DisplayStyle.None;
            bagPage = root.Q("bag-page");
            notebook = root.Q("notebook");
            peoplePage = new PeoplePage(root.Q<ScrollView>("people-list"), root.Q("person-card"), people, memoryArt);
            (bagTab = root.Q<Button>("tab-bag")).clicked += () => ShowPage(Page.Bag);
            (peopleTab = root.Q<Button>("tab-people")).clicked += () => ShowPage(Page.People);
            (heroTab = root.Q<Button>("tab-hero")).clicked += () => ShowPage(Page.Hero);
            (diaryTab = root.Q<Button>("tab-diary")).clicked += () => ShowPage(Page.Diary);
            diaryNotes = root.Q("diary-notes");
            diaryPage = new DiaryPage(root.Q<ScrollView>("diary"));
            diaryTab.style.display = quests.enabled ? DisplayStyle.Flex : DisplayStyle.None;
            goal = root.Q<Label>("goal");
            quests.GoalChanged += AnnounceGoal;
            heroNotes = root.Q("hero-notes");
            heroPage = new HeroPage(heroNotes, talentIcons);
            level = root.Q<Label>("level");
            experience = root.Q("experience-fill");

            var bar = root.Q("hotbar");
            for (int i = 0; i < hotbar.Length; i++)
            {
                int index = i;
                bar.Add(hotbar[i] = new SlotView((i + 1).ToString()));
                hotbar[i].RegisterCallback<PointerDownEvent>(_ =>
                {
                    if (player.CanAct) inventory.Select(index);
                });
            }
            root.Q("bag-side").Add(card = new ItemCard { name = "bag-card" });
            BuildDiscard();
            var grid = root.Q("bag-grid");
            for (int i = 0; i < bag.Length; i++)
            {
                int index = i;
                grid.Add(bag[i] = new SlotView(null));
                bag[i].RegisterCallback<PointerDownEvent>(_ => ClickSlot(index));
                // com um item pego, o cartão é dele: passar por cima dos outros até os botões não troca
                bag[i].RegisterCallback<PointerEnterEvent>(_ =>
                {
                    if (picked < 0) ShowCard(index);
                });
            }

            inventory.Items.Changed += RefreshItems;
            inventory.SelectionChanged += RefreshItems;
            inventory.Wallet.Changed += RefreshCoins;
            RefreshItems();
            RefreshCoins();
            KeyMap.Changed += NameKeys;
            NameKeys();
        }

        void NameKeys()
        {
            root.Q<Label>("gift-key").text = KeyMap.NameOf(Command.Gift);
            root.Q<Label>("gesture-key").text = KeyMap.NameOf(Command.Gesture);
            root.Q<Label>("eat-key").text = KeyMap.NameOf(Command.Eat);
            root.Q<Label>("special-hint").text = KeyMap.NameOf(Command.Special);
        }

        void OnDestroy()
        {
            KeyMap.Changed -= NameKeys;
            if (quests != null) quests.GoalChanged -= AnnounceGoal;
            if (inventory == null) return;
            inventory.Items.Changed -= RefreshItems;
            inventory.SelectionChanged -= RefreshItems;
            inventory.Wallet.Changed -= RefreshCoins;
            inventory.Received -= ShowNotice;
            inventory.Warned -= ShowWarning;
            player.Growth.LeveledUp -= AnnounceLevel;
        }

        readonly System.Collections.Generic.List<VisualElement> strokes = new();

        /// <summary>O Metrius risca a vida e a energia: elas continuam lá, mas não dá para ler.</summary>
        public void StrikeOut(bool value)
        {
            foreach (var stroke in strokes) stroke.style.display = value ? DisplayStyle.Flex : DisplayStyle.None;
        }

        /// <summary>As barras aparecem com a espada na mão ou quando falta vida ou energia.</summary>
        void RefreshVitals()
        {
            var state = combat.Vitals;
            heroTab.EnableInClassList("news", player.Growth.Points > 0);
            bool visible = !player.IsLocked && (combat.Weapon != null || combat.Held(ItemKind.Staff) != null || !state.IsFull);
            vitals.style.display = visible ? DisplayStyle.Flex : DisplayStyle.None;
            if (visible)
            {
                health.style.width = Length.Percent(state.Health / state.MaxHealth * 100f);
                energy.style.width = Length.Percent(state.Energy / state.MaxEnergy * 100f);
                level.text = player.Growth.Level.ToString();
                experience.style.width = Length.Percent(player.Growth.IsAtTop ? 100f : player.Growth.Experience * 100f / player.Growth.Needed);
                special.style.width = Length.Percent(combat.Special.Value / SpecialGauge.Max * 100f);
                // cheia, a barra de especial pulsa; com pouca vida, a de vida
                bool beat = Time.time * 3f % 1f < 0.5f;
                special.EnableInClassList("bright", combat.Special.IsFull && beat);
                health.EnableInClassList("bright", state.Health < state.MaxHealth * 0.3f && beat);
                specialHint.style.display = combat.Special.IsFull ? DisplayStyle.Flex : DisplayStyle.None;
            }
            var held = inventory.Selected;
            bool canPlace = placed.IsHolding && player.CanAct;
            eatHint.text = canPlace ? "Colocar" : "Comer";
            eatRow.style.display = canPlace || !held.IsEmpty && held.Item.Healing > 0 && state.Health < state.MaxHealth && player.CanAct ? DisplayStyle.Flex : DisplayStyle.None;
            if (notice.text.Length > 0 && Time.time > noticeUntil) notice.text = string.Empty;
            saved.EnableInClassList("showing", Time.time < savedUntil);
            banner.EnableInClassList("showing", Time.time >= bannerFrom && Time.time < bannerFrom + BannerSeconds && !player.IsLocked);
            notice.style.display = notice.text.Length > 0 ? DisplayStyle.Flex : DisplayStyle.None;
        }

        void AnnounceGoal(string quest, string text)
        {
            diaryTab.AddToClassList("news");
            // acabou: o objetivo antigo não pode continuar na tela nem na fila
            if (text == null)
            {
                goals.RemoveAll(g => g.quest == quest);
                if (goalOwner == quest) goalLeft = 0f;
                return;
            }
            // a mesma missão de novo, como ao juntar galhos: troca o texto em vez de entrar na fila
            if (goalLeft > 0f && goalOwner == quest)
            {
                goal.text = text;
                goalLeft = GoalSeconds * 0.6f;
                return;
            }
            goals.RemoveAll(g => g.quest == quest);
            goals.Add((quest, text));
        }

        /// <summary>O objetivo aparece no canto e some. Só conta o tempo em que dá para ler: não durante uma cena.</summary>
        void RefreshGoal()
        {
            bool canShow = !player.IsLocked && !IsBagOpen;
            if (goalLeft <= 0f && canShow && goals.Count > 0)
            {
                (goalOwner, goal.text) = goals[0];
                goals.RemoveAt(0);
                // objetivos seguidos passam mais depressa, para não formar fila
                goalLeft = goals.Count > 0 ? GoalSeconds * 0.6f : GoalSeconds;
            }
            if (canShow && goalLeft > 0f) goalLeft -= Time.deltaTime;
            goal.EnableInClassList("showing", canShow && goalLeft > 0f);
        }

        /// <summary>A faixa do nível espera o efeito estourar antes de descer.</summary>
        void AnnounceLevel(int levels)
        {
            bannerFrom = Time.time + BannerDelay;
            bannerTitle.text = $"Nível {player.Growth.Level}";
            int now = player.Growth.Level, before = now - levels;
            bannerGains.text = $"+{HeroGrowth.HealthAt(now) - HeroGrowth.HealthAt(before):0} vida   +{HeroGrowth.EnergyAt(now) - HeroGrowth.EnergyAt(before):0} energia   +{levels} {(levels == 1 ? "talento" : "talentos")}";
        }

        void ShowNotice(ItemData item, int count, int coins)
        {
            notice.text = $"+{count} {item.DisplayName}" + (coins > 0 ? $"\n+{coins} moedas" : string.Empty);
            noticeUntil = Time.time + 2f;
        }

        /// <summary>Um aviso pequeno no canto: o jogo salvou sozinho.</summary>
        public void ShowSaved() => savedUntil = Time.time + 2f;

        void ShowWarning(string message)
        {
            notice.text = message;
            noticeUntil = Time.time + 3f;
        }

        void Update()
        {
            ReadInput();
            RefreshGiftHint();
            gestureRow.style.display = interactor.GestureHint == null ? DisplayStyle.None : DisplayStyle.Flex;
            RefreshVitals();
            RefreshGoal();
            int stitched = peoplePage.CountOf(player);
            // a primeira conta é o que já veio do jogo salvo
            if (embroidered >= 0 && stitched > embroidered) peopleTab.AddToClassList("news");
            embroidered = stitched;
            // conversas, a banca e a ferraria ocupam a parte de baixo da tela
            root.Q("screen").EnableInClassList("talking", talk.IsOpen);
            bottom.style.display = talk.IsOpen || shop.IsOpen || forge.IsOpen || storage.IsOpen ? DisplayStyle.None : DisplayStyle.Flex;

            clock.style.display = GameSettings.ShowClock ? DisplayStyle.Flex : DisplayStyle.None;
            hints.style.display = GameSettings.ShowHints ? DisplayStyle.Flex : DisplayStyle.None;
            // o relógio muda de 10 em 10 minutos
            int now = time.Clock.Day * 144 + (int)(time.Clock.Hour * 6f);
            if (now != shownClock)
            {
                shownClock = now;
                int minutes = (int)(time.Clock.Hour * 6f) * 10;
                clock.text = $"Dia {time.Clock.Day}   {minutes / 60:00}:{minutes % 60:00}";
            }
            if (interactor.Hint != shownHint)
            {
                shownHint = interactor.Hint;
                hint.text = shownHint;
                hintRow.style.visibility = shownHint == null ? Visibility.Hidden : Visibility.Visible;
            }
        }

        void ShowPage(Page page)
        {
            if (page != Page.Bag) SoundPlayer.Play(Sfx.Page);
            bagPage.style.display = page == Page.Bag ? DisplayStyle.Flex : DisplayStyle.None;
            notebook.style.display = page == Page.People ? DisplayStyle.Flex : DisplayStyle.None;
            diaryNotes.style.display = page == Page.Diary ? DisplayStyle.Flex : DisplayStyle.None;
            heroNotes.style.display = page == Page.Hero ? DisplayStyle.Flex : DisplayStyle.None;
            bagTab.EnableInClassList("active", page == Page.Bag);
            peopleTab.EnableInClassList("active", page == Page.People);
            heroTab.EnableInClassList("active", page == Page.Hero);
            diaryTab.EnableInClassList("active", page == Page.Diary);
            if (page == Page.Diary)
            {
                diaryTab.RemoveFromClassList("news");
                diaryPage.Refresh(quests, player);
            }
            if (page == Page.People)
            {
                peopleTab.RemoveFromClassList("news");
                peoplePage.Refresh(player, time.Clock.Day);
            }
            if (page == Page.Hero) heroPage.Show(player.Growth, player.HeroName, player.Appearance.Picture);
        }

        void RefreshCoins() => coins.text = inventory.Wallet.Coins.ToString();

        void RefreshGiftHint()
        {
            if (interactor.GiftHint == gift.text) return;
            gift.text = interactor.GiftHint;
            giftRow.style.display = string.IsNullOrEmpty(gift.text) ? DisplayStyle.None : DisplayStyle.Flex;
        }

        void ReadInput()
        {
            var keyboard = Keyboard.current;
            if (keyboard == null) return;
            bool toggle = KeyMap.Pressed(Command.Bag) || keyboard.iKey.wasPressedThisFrame;
            if (IsBagOpen)
            {
                if (toggle || keyboard.escapeKey.wasPressedThisFrame) SetBagOpen(false);
                return;
            }
            if (!player.CanAct) return;
            if (toggle)
            {
                SetBagOpen(true);
                return;
            }
            for (int i = 0; i < PlayerInventory.HotbarSize; i++)
                if (keyboard[Key.Digit1 + i].wasPressedThisFrame) inventory.Select(i);
            float wheel = Mouse.current?.scroll.ReadValue().y ?? 0f;
            if (wheel != 0f) inventory.Select(inventory.SelectedIndex - (int)Mathf.Sign(wheel));
        }

        void SetBagOpen(bool open)
        {
            IsBagOpen = open;
            SoundPlayer.Play(Sfx.Bag);
            picked = -1;
            isSure = false;
            window.style.display = open ? DisplayStyle.Flex : DisplayStyle.None;
            if (open) ShowCard(inventory.SelectedIndex);
            if (open) ShowPage(Page.Bag);
            if (open) player.Lock();
            else player.Unlock();
            RefreshItems();
        }

        void ShowCard(int index)
        {
            var stack = inventory.Items[index];
            RefreshDiscard();
            if (stack.IsEmpty)
            {
                card.Show(null, string.Empty);
                return;
            }
            string wear = stack.Endurance > 0 ? $"Resistência {stack.Endurance - stack.Wear}/{stack.Endurance}" : stack.Item.IsForged ? "Não quebra" : string.Empty;
            if (stack.Item.Tier > 0) wear = $"Força {stack.Item.Tier}   {wear}".TrimEnd();
            card.Show(stack.Item, stack.Name, stack.Item.Description, stack.Item.Damage > 0f ? $"Dano {stack.Damage:0}   {wear}" : wear.Length > 0 ? wear : stack.Item.SellPrice > 0 ? $"A Cecília paga {stack.Item.SellPrice} em cada." : string.Empty);
        }

        // ---------------------------------------------------------------- soltar e jogar fora
        int amount = 1;
        bool isSure;
        VisualElement amountRow;
        Label amountText, keepNote;
        Button less, more, all, drop, trash;

        void BuildDiscard()
        {
            Button Wood(string name, string text, System.Action onClick)
            {
                var button = new Button(onClick) { name = name, text = text };
                button.AddToClassList("wood-button");
                return button;
            }
            amountRow = new VisualElement { name = "discard-amount" };
            amountRow.Add(less = Wood("discard-less", "-", () => SetAmount(amount - 1)));
            amountRow.Add(amountText = new Label { name = "discard-count" });
            amountRow.Add(more = Wood("discard-more", "+", () => SetAmount(amount + 1)));
            amountRow.Add(all = Wood("discard-all", "Tudo", () => SetAmount(int.MaxValue)));
            var row = new VisualElement { name = "discard-row" };
            row.Add(drop = Wood("bag-drop", "Soltar", DropPicked));
            row.Add(trash = Wood("bag-trash", "Lixo", TrashPicked));
            keepNote = new Label("Isto não dá para largar por aí.") { name = "discard-keep" };
            card.Footer.Add(amountRow);
            card.Footer.Add(row);
            card.Footer.Add(keepNote);
        }

        void SetAmount(int value)
        {
            amount = value;
            isSure = false;
            RefreshDiscard();
        }

        /// <summary>Os botões só aparecem com um item pego, e nunca para o que é da história.</summary>
        void RefreshDiscard()
        {
            var stack = picked < 0 ? default : inventory.Items[picked];
            bool canDiscard = !stack.IsEmpty && !stack.Item.IsKeepsake;
            amount = Mathf.Clamp(amount, 1, Mathf.Max(1, stack.Count));
            amountRow.style.display = canDiscard && stack.Count > 1 ? DisplayStyle.Flex : DisplayStyle.None;
            drop.style.display = trash.style.display = canDiscard ? DisplayStyle.Flex : DisplayStyle.None;
            keepNote.style.display = !stack.IsEmpty && !canDiscard ? DisplayStyle.Flex : DisplayStyle.None;
            amountText.text = amount.ToString();
            less.SetEnabled(amount > 1);
            more.SetEnabled(amount < stack.Count);
            all.SetEnabled(amount < stack.Count);
            trash.text = isSure ? "Certeza?" : "Lixo";
        }

        void DropPicked()
        {
            var stack = inventory.Items[picked];
            Loot.Leave(new ItemStack(stack.Item, amount, stack.Wear, stack.Level), player.transform.position + Vector3.down * 0.3f, player); // à frente dos pés, para se ver
            SoundPlayer.Play(Sfx.Bag);
            TakePicked();
        }

        /// <summary>Some de vez, então pergunta antes: só o segundo clique joga fora.</summary>
        void TrashPicked()
        {
            if (!isSure)
            {
                isSure = true;
                RefreshDiscard();
                return;
            }
            SoundPlayer.Play(Sfx.Rustle);
            TakePicked();
        }

        void TakePicked()
        {
            int index = picked, count = amount;
            isSure = false;
            amount = 1;
            if (inventory.Items[index].Count == count) picked = -1;
            inventory.Items.RemoveAt(index, count);
            ShowCard(index);
        }

        // primeiro clique pega, segundo solta
        void ClickSlot(int index)
        {
            amount = 1;
            isSure = false;
            if (picked < 0) picked = inventory.Items[index].IsEmpty ? -1 : index;
            else
            {
                int from = picked;
                picked = -1;
                inventory.Items.Move(from, index);
            }
            ShowCard(index);
            RefreshItems();
        }

        void RefreshItems()
        {
            for (int i = 0; i < hotbar.Length; i++) hotbar[i].Show(inventory.Items[i], i == inventory.SelectedIndex);
            for (int i = 0; i < bag.Length; i++) bag[i].Show(inventory.Items[i], i == picked);
            var shown = IsBagOpen && picked >= 0 ? inventory.Items[picked] : inventory.Selected;
            itemName.text = shown.Name;
            itemName.style.display = string.IsNullOrEmpty(shown.Name) ? DisplayStyle.None : DisplayStyle.Flex;
        }
    }
}
