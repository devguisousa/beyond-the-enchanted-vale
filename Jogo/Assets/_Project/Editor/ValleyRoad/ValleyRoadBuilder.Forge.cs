using EnchantedVale.Combat;
using EnchantedVale.Forge;
using EnchantedVale.Items;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>Ferraria do Garrick: barras, peças que ele fabrica e quanto cada trabalho custa.</summary>
    public static partial class ValleyRoadBuilder
    {
        static ItemData CopperBar() => Item("copper_bar", "Barra de cobre", "barra_cobre", ItemKind.Material, "Mole de bater. Boa para cabo, fio e remendo.", sellPrice: 20);
        static ItemData IronBar() => Item("iron_bar", "Barra de ferro", "barra_ferro", ItemKind.Material, "Três pedras feias viram isto aqui.", sellPrice: 36);
        static ItemData IronSword() => Weapon(Item("iron_sword", "Espada de ferro", "espada_ferro", ItemKind.Weapon, "Reta, pesada e bem afiada. O Garrick caprichou.", 1), WeaponStyle.Sword, DamageKind.Physical, 20f, 1.4f, 0f, 0.42f, 160, 3);
        static ItemData IronShield() => Weapon(Item("iron_shield", "Escudo de ferro", "escudo_ferro", ItemKind.Shield, "Aguenta bem mais pancada que o de madeira.", 1), WeaponStyle.None, DamageKind.Physical, 0f, 0f, 0f, 0f, 180, 3);

        static ItemData[] ForgedItems() => new[] { CopperBar(), IronBar(), IronSword(), IronShield() };

        static void AddForge(GameObject smith)
        {
            var keeper = smith.AddComponent<BlacksmithKeeper>();
            SetReferences(keeper, ("forge", GarrickForge()), ("window", Object.FindFirstObjectByType<ForgeWindow>()));
            var data = new SerializedObject(keeper);
            var anvil = System.Linq.Enumerable.First(layout.objects, o => o.name == "bigorna");
            data.FindProperty("anvil").vector2Value = ToWorld(anvil.x, anvil.baseY);
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static ForgeData GarrickForge()
        {
            var weapons = MoreWeapons();
            ItemData Of(WeaponStyle style) => System.Array.Find(weapons, w => w.Style == style);
            var forge = LoadOrCreate<ForgeData>(Root + "/ScriptableObjects/Shops/Garrick.asset");
            var data = new SerializedObject(forge);
            data.FindProperty("keeper").objectReferenceValue = ArtImporter.ImportSingle(Root + "/Art/Characters/Garrick/garrick_rosto.png");
            data.FindProperty("repairMetal").objectReferenceValue = CopperBar();
            Recipes("smelting", (CopperBar(), 2, new[] { (CopperOre(), 3) }), (IronBar(), 4, new[] { (IronOre(), 3) }));
            Recipes("crafting",
                (IronSword(), 60, new[] { (IronBar(), 4), (CopperBar(), 1) }), (IronShield(), 50, new[] { (IronBar(), 3), (CopperBar(), 2) }),
                (Of(WeaponStyle.Daggers), 35, new[] { (IronBar(), 2), (CopperBar(), 1) }), (Of(WeaponStyle.Spear), 30, new[] { (IronBar(), 1), (CopperBar(), 2) }),
                (Of(WeaponStyle.Hammer), 55, new[] { (IronBar(), 4), (StoneItem(), 6) }), (Of(WeaponStyle.Bow), 40, new[] { (CopperBar(), 2), (SlimeGoo(), 4) }),
                (Of(WeaponStyle.Crossbow), 70, new[] { (IronBar(), 3), (CopperBar(), 2), (SlimeGoo(), 3) }), (Of(WeaponStyle.Knives), 25, new[] { (IronBar(), 2) }));
            var levels = new[] { (30, new[] { (CopperBar(), 2), (SlimeGoo(), 2) }), (70, new[] { (IronBar(), 2), (CopperBar(), 2) }), (150, new[] { (IronBar(), 5), (CopperBar(), 3), (MushroomItem(), 3) }) };
            var upgrades = data.FindProperty("upgrades");
            upgrades.arraySize = levels.Length;
            for (int i = 0; i < levels.Length; i++) Cost(upgrades.GetArrayElementAtIndex(i), levels[i].Item1, levels[i].Item2);
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(forge);
            return forge;

            void Recipes(string field, params (ItemData result, int coins, (ItemData item, int count)[] parts)[] recipes)
            {
                var list = data.FindProperty(field);
                list.arraySize = recipes.Length;
                for (int i = 0; i < recipes.Length; i++)
                {
                    list.GetArrayElementAtIndex(i).FindPropertyRelative("result").objectReferenceValue = recipes[i].result;
                    Cost(list.GetArrayElementAtIndex(i).FindPropertyRelative("cost"), recipes[i].coins, recipes[i].parts);
                }
            }

            static void Cost(SerializedProperty cost, int coins, (ItemData item, int count)[] parts)
            {
                cost.FindPropertyRelative("coins").intValue = coins;
                var list = cost.FindPropertyRelative("ingredients");
                list.arraySize = parts.Length;
                for (int i = 0; i < parts.Length; i++)
                {
                    list.GetArrayElementAtIndex(i).FindPropertyRelative("item").objectReferenceValue = parts[i].item;
                    list.GetArrayElementAtIndex(i).FindPropertyRelative("count").intValue = parts[i].count;
                }
            }
        }
    }
}
