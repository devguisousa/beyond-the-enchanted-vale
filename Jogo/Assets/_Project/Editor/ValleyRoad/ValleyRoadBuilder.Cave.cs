using System;
using System.IO;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.EditorTools
{
    /// <summary>Primeira gruta, com as criaturas dela. Desenho, paredes e posições vêm de Arte/pixellab/caverna.py.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string CaveArt = Root + "/Art/Environments/Cave", MonsterArt = Root + "/Art/Characters/Monsters";
        const string CaveLayoutPath = Root + "/Editor/ValleyRoad/cave_layout.json";
        static readonly Vector2 CavePlace = new(220f, 0f);

        [Serializable] class CaveLayout { public float width, height; public CaveBox[] solids; public CaveSpot[] objects, monsters; }
        [Serializable] class CaveBox { public float x, y, width, height; }
        [Serializable] class CaveSpot { public string name; public float x, baseY; }

        static CaveLayout LoadCave() => JsonUtility.FromJson<CaveLayout>(File.ReadAllText(CaveLayoutPath));
        static Rect CaveArea()
        {
            var cave = LoadCave();
            return new Rect(CavePlace, new Vector2(cave.width, cave.height) / Ppu);
        }

        static void BuildCave(PlayerController hero, GameTime time, ScreenFader fader)
        {
            var cave = LoadCave();
            Vector3 At(float x, float y) => new(CavePlace.x + x / Ppu, CavePlace.y + (cave.height - y) / Ppu);
            var root = new GameObject("Cave").transform;

            var back = NewSprite("Background", ArtImporter.ImportSingle(CaveArt + "/gruta_fundo.png"), -100);
            back.transform.SetParent(root, false);
            back.transform.position = At(cave.width / 2f, cave.height / 2f);
            var walls = new GameObject("Walls");
            walls.transform.SetParent(root, false);
            foreach (var s in cave.solids)
            {
                var box = walls.AddComponent<BoxCollider2D>();
                box.size = new Vector2(s.width, s.height) / Ppu;
                box.offset = At(s.x + s.width / 2f, s.y + s.height / 2f);
            }

            foreach (var o in cave.objects) BuildCaveObject(root, o.name, At(o.x, o.baseY));
            for (int i = 0; i < cave.monsters.Length; i++)
            {
                var m = cave.monsters[i];
                // uma em cada três some à noite
                BuildMonster(root, m.name, At(m.x, m.baseY), hero, time, dayOnly: i % 3 == 2);
            }
            BuildCaveDoors(root, At(544, 738), At(544, 712), fader);

            SetReferences(hero.GetComponent<HeroCombat>(), ("time", time), ("fader", fader), ("wakePlace", GameObject.Find("House Inside Arrival").transform));
            var lamp = Glow(hero.transform, "Cave Lamp", hero.transform.position + Vector3.up * 0.8f, new Color(1f, 0.86f, 0.66f), 0.55f, 5.5f);
            lamp.enabled = false;
        }

        static void BuildCaveObject(Transform root, string name, Vector3 position)
        {
            const float sortLine = 4f;
            var sprite = NewSprite(name, ArtImporter.ImportSingle($"{CaveArt}/{name}.png", 0.5f, sortLine), 0);
            sprite.transform.SetParent(root, false);
            sprite.transform.position = position;
            if (name.StartsWith("cogumelos"))
            {
                sprite.sharedMaterial = unlit;
                Glow(sprite.transform, "Glow", position + Vector3.up * 0.3f, new Color(0.5f, 1f, 0.72f), 0.5f, 2.6f);
                return;
            }
            AddBox(sprite.gameObject, new Rect(-12f, 0f, 24f, 9f), sortLine);
            if (name == "cristal") Glow(sprite.transform, "Glow", position + Vector3.up * 0.6f, new Color(0.42f, 0.86f, 1f), 0.75f, 4.2f);
            if (name != "bau") return;
            var reach = Spot(root, "Chest", position + Vector3.down * (3f / Ppu), new Vector2(34f, 22f));
            var chest = reach.AddComponent<TreasureChest>();
            SetReferences(chest, ("item", CarrotItem()), ("image", sprite), ("opened", ArtImporter.ImportSingle(CaveArt + "/bau_aberto.png", 0.5f, sortLine)), ("prompt", AddPrompt(reach, 46f)));
            var data = new SerializedObject(chest);
            data.FindProperty("id").stringValue = "CaveChest1";
            data.FindProperty("coins").intValue = 40;
            data.FindProperty("item").objectReferenceValue = MushroomItem();
            data.FindProperty("count").intValue = 5;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static void BuildCaveDoors(Transform root, Vector3 exitPlace, Vector3 arrival, ScreenFader fader)
        {
            var mouth = layout.objects.First(o => o.name == "gruta");
            var outside = Marker("Cave Outside Arrival", ToWorld(mouth.x, mouth.baseY + 14));
            var inside = Marker("Cave Inside Arrival", arrival);
            var entrance = Spot(null, "Cave Entrance", ToWorld(mouth.x, mouth.baseY - 4), new Vector2(34f, 14f));
            Door(entrance, "Entrar na gruta", inside, Vector2.up, fader, 60f);
            var exit = Spot(root, "Cave Exit", exitPlace, new Vector2(60f, 20f));
            Door(exit, "Sair da gruta", outside, Vector2.down, fader, 4f);
            Glow(root, "Daylight", exitPlace, new Color(0.86f, 0.92f, 1f), 0.8f, 4.5f);
        }

        // ---------------------------------------------------------------- criaturas
        static void BuildMonster(Transform root, string name, Vector3 position, PlayerController hero, GameTime time, bool dayOnly)
        {
            const float cell = 48f;
            bool slime = name == "slime";
            var frames = ArtImporter.ImportSheet($"{MonsterArt}/{name}.png", (int)cell, new Vector2(0.5f, 5f / cell));
            var image = NewSprite(slime ? "Slime" : "Living Fungus", frames[0], 0);
            var go = image.gameObject;
            go.transform.SetParent(root, false);
            go.transform.position = position;
            var body = go.AddComponent<Rigidbody2D>();
            body.gravityScale = 0f;
            body.freezeRotation = true;
            body.interpolation = RigidbodyInterpolation2D.Interpolate;
            var feet = go.AddComponent<CapsuleCollider2D>();
            feet.direction = CapsuleDirection2D.Horizontal;
            feet.size = new Vector2(20f, 10f) / Ppu;
            feet.offset = new Vector2(0f, 3f) / Ppu;
            feet.sharedMaterial = SlipperyMaterial();

            var shadow = NewSprite("Shadow", ArtImporter.ImportSingle($"{MonsterArt}/{name}_sombra.png"), -40);
            shadow.transform.SetParent(go.transform, false);
            shadow.transform.localPosition = new Vector3(3f, 1f) / Ppu;
            SpriteRenderer Bar(string art, float pivotX, float x, int order)
            {
                var bar = NewSprite(art, ArtImporter.ImportSingle($"{MonsterArt}/{art}.png", pivotX), order);
                bar.sharedMaterial = unlit;
                bar.transform.SetParent(go.transform, false);
                bar.transform.localPosition = new Vector3(x, slime ? 27f : 34f) / Ppu;
                bar.enabled = false;
                return bar;
            }
            var bar = Bar("barra", 0.5f, 0f, 8);
            var fill = Bar("barra_cheia", 0f, -10f, 9);

            Enemy enemy = slime ? go.AddComponent<Slime>() : go.AddComponent<LivingFungus>();
            SetReferences(enemy, ("data", slime ? SlimeData() : FungusData()), ("hero", hero), ("time", time), ("shadow", shadow), ("bar", bar), ("barFill", fill));
            var data = new SerializedObject(enemy);
            SetArray(data.FindProperty("frames"), frames);
            data.FindProperty("dayOnly").boolValue = dayOnly;
            data.ApplyModifiedPropertiesWithoutUndo();
            if (slime) return;

            var cloudFrames = ImportCloud();
            var cloud = NewSprite("Spores", cloudFrames[0], 5);
            cloud.transform.SetParent(go.transform, false);
            cloud.transform.localPosition = new Vector3(0f, 14f) / Ppu;
            cloud.enabled = false;
            SetReferences(enemy, ("cloud", cloud));
            data = new SerializedObject(enemy);
            SetArray(data.FindProperty("cloudFrames"), cloudFrames);
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static Sprite[] ImportCloud() => Enumerable.Range(0, 6).Select(i => ArtImporter.ImportSingle($"{MonsterArt}/esporos_{i}.png")).ToArray();

        static EnemyData SlimeData() => EnemyKind("Slime", "Slime", 32f, 10f, false, 2.1f, 4.2f, 7f, 5.5f, (SlimeGoo(), 0.8f), (SlimeGoo(), 0.25f));
        static EnemyData FungusData() => EnemyKind("LivingFungus", "Fungo vivo", 46f, 16f, true, 1f, 3.2f, 3.6f, 2.4f, (MushroomItem(), 0.9f), (MushroomItem(), 0.35f));

        static EnemyData EnemyKind(string file, string displayName, float health, float damage, bool heavy, float speed, float sight, float territory, float recoil, params (ItemData item, float chance)[] drops)
        {
            var asset = LoadOrCreate<EnemyData>($"{Root}/ScriptableObjects/Enemies/{file}.asset");
            var data = new SerializedObject(asset);
            data.FindProperty("displayName").stringValue = displayName;
            data.FindProperty("health").floatValue = health;
            data.FindProperty("damage").floatValue = damage;
            data.FindProperty("heavy").boolValue = heavy;
            data.FindProperty("speed").floatValue = speed;
            data.FindProperty("sight").floatValue = sight;
            data.FindProperty("territory").floatValue = territory;
            data.FindProperty("recoil").floatValue = recoil;
            var list = data.FindProperty("drops");
            list.arraySize = drops.Length;
            for (int i = 0; i < drops.Length; i++)
            {
                list.GetArrayElementAtIndex(i).FindPropertyRelative("item").objectReferenceValue = drops[i].item;
                list.GetArrayElementAtIndex(i).FindPropertyRelative("chance").floatValue = drops[i].chance;
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(asset);
            return asset;
        }

        // ---------------------------------------------------------------- itens
        static ItemData OldSword() => Weapon(Item("old_sword", "Espada velha", "espada", ItemKind.Weapon, "A lâmina tem uns dentes, mas ainda corta.", 1), 12f, 1.35f, 11f, 0.34f);
        static ItemData WoodenShield() => Item("wooden_shield", "Escudo de madeira", "escudo", ItemKind.Shield, "Basta estar na mochila. Segure o botão direito para se defender.", 1);
        static ItemData SlimeGoo() => Item("slime_goo", "Gosma", "gosma", ItemKind.Material, "Gruda em tudo. O Orvell diz que serve para alguma coisa.", sellPrice: 4);
        static ItemData MushroomItem() => Food(Item("cave_mushroom", "Cogumelo da gruta", "cogumelo", ItemKind.Material, "Este não estava vivo. Provavelmente.", sellPrice: 7), 15);

        static ItemData Weapon(ItemData item, float damage, float reach, float energy, float seconds)
        {
            var data = new SerializedObject(item);
            data.FindProperty("damage").floatValue = damage;
            data.FindProperty("reach").floatValue = reach;
            data.FindProperty("energyCost").floatValue = energy;
            data.FindProperty("swingSeconds").floatValue = seconds;
            data.ApplyModifiedPropertiesWithoutUndo();
            return item;
        }

        static ItemData Food(ItemData item, int healing)
        {
            var data = new SerializedObject(item);
            data.FindProperty("healing").intValue = healing;
            data.ApplyModifiedPropertiesWithoutUndo();
            return item;
        }
    }
}
