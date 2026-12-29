using System.Linq;
using EnchantedVale.Farming;
using EnchantedVale.Forge;
using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Progress;
using EnchantedVale.Saving;
using EnchantedVale.Shop;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.EditorTools
{
    /// <summary>Parte do construtor que cuida de tempo, horta, itens e interface.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string PlotName = "canteiro";
        const string FarmingArt = Root + "/Art/Farming";

        static GameTime BuildTime(PlayerController hero)
        {
            var time = new GameObject("Game Time").AddComponent<GameTime>();
            SetReferences(time, ("player", hero));
            return time;
        }

        static ScreenFader BuildHud(PlayerController hero, GameTime time)
        {
            // imagens usadas só pelo estilo: precisam da importação de pixel art
            foreach (var file in System.IO.Directory.GetFiles(Root + "/Art/UI/Frames", "*.png")) ArtImporter.ImportSingle(file.Replace('\\', '/'));
            ArtImporter.ImportSingle(FarmingArt + "/icone_moeda.png");
            var go = new GameObject("HUD");
            var document = go.AddComponent<UIDocument>();
            document.panelSettings = GamePanel();
            document.visualTreeAsset = AssetDatabase.LoadAssetAtPath<VisualTreeAsset>(Root + "/UI/Hud/Hud.uxml");
            var hud = go.AddComponent<Hud>();
            SetReferences(hud, ("player", hero), ("interactor", hero.GetComponent<PlayerInteractor>()), ("time", time));
            var data = new SerializedObject(hud);
            SetArray(data.FindProperty("talentIcons"), TalentInfo.All.Select(t => ArtImporter.ImportSingle($"{FarmingArt}/icone_{t.Icon}.png")).ToArray<Object>());
            data.ApplyModifiedPropertiesWithoutUndo();
            go.AddComponent<ShopWindow>();
            go.AddComponent<ForgeWindow>();
            go.AddComponent<StorageWindow>();
            return go.AddComponent<ScreenFader>();
        }

        static Garden BuildGarden(GameTime time)
        {
            var parent = new GameObject("Garden");
            var garden = parent.AddComponent<Garden>();
            var prefab = PlotPrefab();
            var plots = layout.objects.Where(o => o.name == PlotName).Select(o =>
            {
                var plot = (GameObject)PrefabUtility.InstantiatePrefab(prefab, parent.transform);
                plot.transform.position = ToWorld(o.x, o.baseY - 13);
                SetReferences(plot.GetComponent<SoilPlot>(), ("garden", garden));
                return plot.GetComponent<SoilPlot>();
            }).ToArray<Object>();

            SetReferences(garden, ("time", time));
            var data = new SerializedObject(garden);
            SetArray(data.FindProperty("plots"), plots);
            SetArray(data.FindProperty("crops"), AllCrops());
            data.ApplyModifiedPropertiesWithoutUndo();
            return garden;
        }

        static GameObject PlotPrefab()
        {
            var dry = ArtImporter.ImportSingle(FarmingArt + "/canteiro_seco.png");
            var root = new GameObject("Soil Plot");
            var area = root.AddComponent<BoxCollider2D>();
            area.isTrigger = true;
            area.size = new Vector2(30f, 24f) / Ppu;

            var soil = Child(root, "Soil", dry, -80, 0f);
            var selection = Child(root, "Selection", ArtImporter.ImportSingle(FarmingArt + "/canteiro_selecao.png"), -70, 0f);
            selection.sharedMaterial = unlit;
            var plant = Child(root, "Plant", null, 0, -5f);
            SetReferences(root.AddComponent<SoilPlot>(), ("soil", soil), ("plant", plant), ("selection", selection), ("drySoil", dry),
                ("wetSoil", ArtImporter.ImportSingle(FarmingArt + "/canteiro_molhado.png")), ("waterIcon", ArtImporter.ImportSingle(FarmingArt + "/icone_gota.png")));
            return SavePrefab(root, Root + "/Prefabs/Environment/SoilPlot.prefab");
        }

        static SpriteRenderer Child(GameObject root, string name, Sprite sprite, int order, float y)
        {
            var renderer = NewSprite(name, sprite, order);
            renderer.transform.SetParent(root.transform, false);
            renderer.transform.localPosition = new Vector3(0f, y) / Ppu;
            return renderer;
        }

        // ------------------------------------------------------------ dados
        // o que é da história e não se acha de novo: a mochila não deixa soltar nem jogar fora
        static readonly System.Collections.Generic.HashSet<string> Keepsakes = new() { "watering_can", "old_sword", "wooden_shield", "bread", "wooden_horse", "frost_flower", "moon_cap", "cloth_scrap", "parcel", "door_lock", "old_photo", "notebook", "chapel_key", "crank", "ember_grimoire", "key_piece" };

        static ItemData Item(string id, string displayName, string icon, ItemKind kind, string description, int maxStack = 99, int sellPrice = 0)
        {
            var item = LoadOrCreate<ItemData>($"{Root}/ScriptableObjects/Items/{id}.asset");
            var data = new SerializedObject(item);
            data.FindProperty("id").stringValue = id;
            data.FindProperty("displayName").stringValue = displayName;
            data.FindProperty("description").stringValue = description;
            data.FindProperty("icon").objectReferenceValue = ArtImporter.ImportSingle($"{FarmingArt}/icone_{icon}.png");
            data.FindProperty("kind").enumValueIndex = (int)kind;
            data.FindProperty("maxStack").intValue = maxStack;
            data.FindProperty("sellPrice").intValue = sellPrice;
            data.FindProperty("keepsake").boolValue = Keepsakes.Contains(id);
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(item);
            return item;
        }

        static ItemData WateringCan() => Item("watering_can", "Regador", "regador", ItemKind.WateringCan, "Está meio amassado, mas não vaza.", 1);
        static ItemData CarrotSeeds() => Item("carrot_seeds", "Sementes de cenoura", "sementes_cenoura", ItemKind.Seed, "Regando todo dia, dá em três dias. Boa para começar.");
        static ItemData KaleSeeds() => Item("kale_seeds", "Sementes de couve", "sementes_couve", ItemKind.Seed, "Leva quatro dias regados. O Bento jura que é fácil.");
        static ItemData TomatoSeeds() => Item("tomato_seeds", "Sementes de tomate", "sementes_tomate", ItemKind.Seed, "Leva cinco dias regados. Não devolve semente.");
        static ItemData PumpkinSeeds() => Item("pumpkin_seeds", "Sementes de abóbora", "sementes_abobora", ItemKind.Seed, "Leva sete dias regados. Demora, mas vende bem.");

        static ItemData CarrotItem() => Food(Item("carrot", "Cenoura", "cenoura", ItemKind.Material, "Ainda com terra. É só passar uma água.", sellPrice: 5), 12);
        static ItemData KaleItem() => Food(Item("kale", "Couve", "couve", ItemKind.Material, "Folha grande, sem nenhum bicho. Quase nenhum.", sellPrice: 8), 14);
        static ItemData TomatoItem() => Food(Item("tomato", "Tomate", "tomate", ItemKind.Material, "Bem vermelho. Cuidado para não amassar.", sellPrice: 12), 18);
        static ItemData PumpkinItem() => Food(Item("pumpkin", "Abóbora", "abobora", ItemKind.Material, "Pesada. A Maelis faria um doce com isso.", sellPrice: 22), 32);

        static ItemData AppleItem() => Food(Item("apple", "Maçã", "maca", ItemKind.Material, "Do pomar do Bosque. Uma mordida, e o resto do caminho fica menor.", sellPrice: 4), 10);
        static ItemData BreadItem() => Item("bread", "Pão da Cecília", "pao", ItemKind.Material, "Ainda quente. Não é para você.");
        static ItemData WoodenHorse() => Item("wooden_horse", "Cavalinho de madeira", "cavalinho", ItemKind.Material, "Tinha um nome na barriga. Alguém raspou.", 1);
        static ItemData FrostFlower() => Item("frost_flower", "Flor-de-geada", "geada", ItemKind.Material, "Gelada, mesmo no sol. Três pétalas na água quente, uma vez só.", 5);
        static ItemData MoonCap() => Item("moon_cap", "Chapéu-de-lua", "lua", ItemKind.Material, "Um cogumelo azul. Às vezes pisca. Melhor não comentar.");
        static ItemData ClothScrap() => Item("cloth_scrap", "Retalho", "retalho", ItemKind.Material, "Macio de tão velho. Veio com uma história.");
        static ItemData Parcel() => Item("parcel", "Caixa da Cecília", "encomenda", ItemKind.Material, "Sal, agulha e fita azul. Falta a boneca.", 1);
        static ItemData DoorLock() => Item("door_lock", "Tranca do Garrick", "tranca", ItemKind.Material, "Pesada, para uma porta tão pequena. Já estava pronta.", 1);
        static ItemData BandstandPhoto() => Item("old_photo", "Foto do coreto", "foto", ItemKind.Material, "A praça em dia de festa. A data foi cortada com tesoura.", 1);
        static ItemData Notebook() => Item("notebook", "Caderno velho", "caderno", ItemKind.Material, "Três letras diferentes. Regra um: ninguém lê.", 1);
        static ItemData ChapelKey() => Item("chapel_key", "Chave da sacristia", "chave_capela", ItemKind.Material, "Fria e molhada. O cordão é novo.", 1);
        static ItemData Crank() => Item("crank", "Manivela", "manivela", ItemKind.Material, "De ferro, com o cabo gasto por uma mão só.", 1);
        static ItemData WoodenDog() => Item("wooden_dog", "Cachorro de madeira", "cachorro", ItemKind.Material, "Uma orelha em pé e outra caída. O nome está embaixo, bem fundo.", 1);
        static ItemData Certificates() => Item("certificates", "As duas certidões", "certidoes", ItemKind.Material, "O mesmo dia, a mesma letra, dois finais. O nome foi raspado.", 1);
        static ItemData RoundKey() => Item("round_key", "Pedra redonda", "chave_redonda", ItemKind.Material, "Três pedaços e um aro de ferro. Continua gelada, menos onde o aro encosta.", 1);
        static ItemData KeyPiece() => Item("key_piece", "Pedaço de pedra redonda", "pedaco_chave", ItemKind.Material, "Um terço de alguma coisa. Fica gelado até no bolso.", 3);
        static ItemData FatherSoup() => Food(Item("father_soup", "Sopa do pai", "sopa", ItemKind.Material, "Salgada, do jeito certo. Esquenta até o que não é frio."), 60);
        static ItemData WoodenChest() => Item("wooden_chest", "Baú de madeira", "bau", ItemKind.Material, "Do Thorne, e não range. Na mão, dá para pôr em casa ou no terreno.", 5);
        static ItemData WoodItem() => Item("wood", "Galho seco", "galho", ItemKind.Material, "Seco e firme. O Thorne ia gostar.");

        static Object[] AllItems() => new Object[] { AppleItem(), BreadItem(), WoodenHorse(), WoodItem(), FrostFlower(), MoonCap(), ClothScrap(), Parcel(), DoorLock(), BandstandPhoto(), Notebook(), ChapelKey(), Crank(), KeyPiece(), RoundKey(), WoodenDog(), Certificates(), FatherSoup(), WoodenChest(), WateringCan(), CarrotSeeds(), KaleSeeds(), CarrotItem(), KaleItem(), TomatoSeeds(), TomatoItem(), PumpkinSeeds(), PumpkinItem(), OldSword(), WoodenShield(), OldStaff(), SlimeGoo(), MushroomItem(), StoneItem(), CopperOre(), IronOre() }.Concat(MoreWeapons()).Concat(ForgedItems()).ToArray();

        static Object[] AllCrops() => new Object[]
        {
            Crop("cenoura", "Carrot", CarrotSeeds(), CarrotItem(), 3, 1), Crop("couve", "Kale", KaleSeeds(), KaleItem(), 4, 1),
            Crop("tomate", "Tomato", TomatoSeeds(), TomatoItem(), 5, 0), Crop("abobora", "Pumpkin", PumpkinSeeds(), PumpkinItem(), 7, 0),
        };

        static ShopData CeciliaShop()
        {
            var shop = LoadOrCreate<ShopData>(Root + "/ScriptableObjects/Shops/Cecilia.asset");
            var data = new SerializedObject(shop);
            data.FindProperty("displayName").stringValue = "Banca da Cecília";
            data.FindProperty("keeper").objectReferenceValue = ArtImporter.ImportSingle(Root + "/Art/Characters/Cecilia/cecilia_rosto.png");
            var offers = new (ItemData item, int price)[] { (CarrotSeeds(), 4), (KaleSeeds(), 6), (TomatoSeeds(), 9), (PumpkinSeeds(), 15) };
            var list = data.FindProperty("offers");
            list.arraySize = offers.Length;
            for (int i = 0; i < offers.Length; i++)
            {
                list.GetArrayElementAtIndex(i).FindPropertyRelative("item").objectReferenceValue = offers[i].item;
                list.GetArrayElementAtIndex(i).FindPropertyRelative("price").intValue = offers[i].price;
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(shop);
            return shop;
        }

        static CropData Crop(string art, string file, ItemData seed, ItemData harvest, int days, int seedsReturned)
        {
            var crop = LoadOrCreate<CropData>($"{Root}/ScriptableObjects/Crops/{file}.asset");
            var data = new SerializedObject(crop);
            data.FindProperty("id").stringValue = file.ToLowerInvariant();
            data.FindProperty("seed").objectReferenceValue = seed;
            data.FindProperty("harvest").objectReferenceValue = harvest;
            data.FindProperty("daysToGrow").intValue = days;
            data.FindProperty("seedsReturned").intValue = seedsReturned;
            SetArray(data.FindProperty("stages"), ArtImporter.ImportSheet($"{FarmingArt}/planta_{art}.png", 16, new Vector2(0.5f, 0f)).ToArray<Object>());
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(crop);
            return crop;
        }

        static void SetStartingItems(PlayerInventory inventory)
        {
            var data = new SerializedObject(inventory);
            Fill("startingItems", (WateringCan(), 1), (CarrotSeeds(), 9), (KaleSeeds(), 6), (OldSword(), 1), (WoodenShield(), 1));
            Fill("storyItems", (CarrotSeeds(), 9), (KaleSeeds(), 6));
            // no teste, todas as armas já vêm na mochila
            Fill("testItems", MoreWeapons().Prepend(OldStaff()).Select(w => (w, 1)).ToArray());
            data.ApplyModifiedPropertiesWithoutUndo();

            void Fill(string field, params (ItemData item, int count)[] items)
            {
                var list = data.FindProperty(field);
                list.arraySize = items.Length;
                for (int i = 0; i < items.Length; i++)
                {
                    list.GetArrayElementAtIndex(i).FindPropertyRelative("item").objectReferenceValue = items[i].item;
                    list.GetArrayElementAtIndex(i).FindPropertyRelative("count").intValue = items[i].count;
                }
            }
        }

        static void SetArray(SerializedProperty array, params Object[] values)
        {
            array.arraySize = values.Length;
            for (int i = 0; i < values.Length; i++) array.GetArrayElementAtIndex(i).objectReferenceValue = values[i];
        }
    }
}
