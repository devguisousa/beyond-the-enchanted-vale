using System.Linq;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.EditorTools
{
    /// <summary>Interior da casa. Fica na mesma cena, longe do mapa: a horta e o relógio seguem vivos lá fora.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string InteriorArt = Root + "/Art/Environments/FamilyHouseInterior";
        static readonly Vector2 RoomOrigin = new(100f, 0f);
        static readonly Vector2 RoomSize = new(416f, 288f);

        // nome, centro x e base y na sala, e área sólida relativa ao centro e à base
        static readonly (string name, float x, float baseY, Rect solid)[] Furniture =
        {
            ("cama_heroi", 42, 160, new Rect(-21, 0, 42, 62)),
            ("cama_lina", 118, 160, new Rect(-21, 0, 42, 62)),
            ("bau", 168, 116, new Rect(-17, 0, 34, 20)),
            ("fogao", 370, 118, new Rect(-32, 0, 64, 32)),
            ("estante", 270, 108, new Rect(-25, 0, 50, 22)),
            ("mesa", 312, 206, new Rect(-32, 0, 64, 32)),
            ("cadeira", 262, 200, new Rect(-10, 0, 20, 14)),
        };

        static Vector3 InRoom(float px, float pyFromTop, float z = 0f) =>
            new(RoomOrigin.x + px / Ppu, RoomOrigin.y + (RoomSize.y - pyFromTop) / Ppu, z);

        static void BuildInterior(PlayerController hero, GameTime time, ScreenFader fader, SaveManager saves)
        {
            var room = new GameObject("House Interior").transform;
            Place(room, "Room", "interior_fundo", RoomSize.x / 2f, RoomSize.y / 2f, -100);
            Place(room, "Rug", "tapete", 208, 177, -90);
            foreach (var (name, x, baseY, solid) in Furniture)
            {
                const float sortLine = 4f;
                var piece = NewSprite(name, ArtImporter.ImportSingle($"{InteriorArt}/{name}.png", 0.5f, sortLine), 0);
                piece.transform.SetParent(room, false);
                piece.transform.position = InRoom(x, baseY - sortLine);
                AddBox(piece.gameObject, solid, sortLine);
                if (name != "fogao") continue;
                LightHearth(piece, InteriorArt + "/fogao_fogo", sortLine);
            }

            var walls = new GameObject("Walls").AddComponent<EdgeCollider2D>();
            walls.transform.SetParent(room, false);
            walls.points = new Vector2[] { InRoom(13, 95), InRoom(403, 95), InRoom(403, 272), InRoom(13, 272), InRoom(13, 95) };

            var warm = new Color(1f, 0.6f, 0.28f);
            var fireLight = RoomLight(room, "Fire Light", 370, 92, warm, 0.85f, 9.5f);
            fireLight.gameObject.AddComponent<FireFlicker>();
            var candle = RoomLight(room, "Table Light", 312, 172, warm, 0.7f, 8f);
            SetReferences(candle.gameObject.AddComponent<NightGlow>(), ("lamp", candle));
            // à noite, o clarão da lareira se espalha pelo cômodo: aconchego perto do fogo, sombra nos cantos
            foreach (var (name, x, y, strength, radius) in new[] { ("Hearth Glow", 316f, 150f, 0.75f, 11f), ("Far Glow", 120f, 170f, 0.42f, 8f) })
            {
                var glow = RoomLight(room, name, x, y, warm, strength, radius);
                SetReferences(glow.gameObject.AddComponent<NightGlow>(), ("lamp", glow));
            }

            var bed = Spot(room, "Hero Bed", InRoom(42, 128), new Vector2(46f, 66f));
            SetReferences(bed.AddComponent<Bed>(), ("time", time), ("fader", fader), ("saves", saves), ("prompt", AddPrompt(bed, 48f)));

            Examine(room, "foto", InRoom(229, 86), 26f, 66f);
            Examine(room, "bau_pai", InRoom(168, 124), 34f, 46f);
            // depois que a história o esvazia, o mesmo baú serve para guardar
            var store = Spot(room, "Home Chest", InRoom(168, 124), new Vector2(34f, 14f));
            var chest = store.AddComponent<HomeChest>();
            SetReferences(chest, ("locked", room.Find("bau_pai").gameObject), ("player", hero), ("prompt", AddPrompt(store, 46f)));
            var chestData = new SerializedObject(chest);
            chestData.FindProperty("mark").stringValue = "Cena:bau_vazio";
            chestData.ApplyModifiedPropertiesWithoutUndo();
            SetReferences(saves, ("chest", chest), ("placed", BuildPlacedChests(hero)));
            var barrel = layout.objects.First(o => o.name == "barril");
            Examine(null, "barril_pai", ToWorld(barrel.x, barrel.baseY - 2f), 34f, 46f);
            // galhos e pedras para o telhado: no vale e, os últimos de cada linha, no vilarejo
            Vector3 InValley(float x, float y) => new(x, layout.height / Ppu - y);
            float top = VillageOrigin.y + LoadLayout(VillageLayoutPath).height / Ppu;
            Gather(hero, time, "galho", WoodItem(), InValley(19.6f, 22.9f), InValley(22.5f, 23.2f), InValley(29.6f, 20f), InValley(38.4f, 22.8f), InValley(45.2f, 12.4f), InValley(48.6f, 15.5f), new(39f, top - 47.8f), new(45f, top - 47.9f), new(36.4f, top - 41f));
            Gather(hero, time, "seixos", StoneItem(), InValley(10.4f, 23.6f), InValley(22.4f, 20.5f), InValley(29f, 22.9f), InValley(34.8f, 22.9f), InValley(46f, 17.4f), InValley(41.5f, 20.4f), new(24.5f, top - 37.3f), new(33f, top - 45.4f));
            Examine(room, "desenhos", InRoom(181, 86), 48f, 66f);
            // a receita da sopa, que a Lina prega em cima da cama dela depois do capítulo 5
            var recipe = NewSprite("Recipe", ArtImporter.ImportSingle(InteriorArt + "/receita.png", 0.5f, 0f), -95);
            recipe.transform.SetParent(room, false);
            recipe.transform.position = InRoom(120, 62);
            During(recipe.gameObject, "Receita", "");
            Examine(room, "receita", InRoom(150, 104), 26f, 66f);
            During(room.Find("receita").gameObject, "Receita", "");
            BuildDoors(room, fader);
            var lina = BuildNpc("Lina", Root + "/Art/Characters/Lina", "lina", 0.95f, 0.72f, 50f, TextFor("lina"), hero,
                InRoom(176, 200), InRoom(200, 150, 3f), InRoom(240, 146), InRoom(258, 124, 4f), InRoom(240, 146), InRoom(176, 200, 3.5f));
            AddExpression(lina, "Lina", hero, time);
        }

        /// <summary>O fogo em repetição dentro da lareira, com o próprio estalo de luz.</summary>
        static void LightHearth(SpriteRenderer hearth, string art, float sortLine)
        {
            var frames = Enumerable.Range(0, 16).Select(i => ArtImporter.ImportSingle($"{art}_{i:00}.png", 0.5f, sortLine)).ToArray();
            var fire = NewSprite("Fire", frames[0], 1);
            fire.sharedMaterial = unlit;
            fire.transform.SetParent(hearth.transform, false);
            Animate(fire.gameObject, frames, 10f);
        }

        static void BuildDoors(Transform room, ScreenFader fader)
        {
            var house = layout.objects.First(o => o.name == "casa");
            var outside = Marker("House Outside Arrival", ToWorld(house.x, house.baseY + 36));
            var inside = Marker("House Inside Arrival", InRoom(RoomSize.x / 2f, 250));

            var entrance = Spot(null, "House Door", ToWorld(house.x, house.baseY - 4), new Vector2(34f, 22f));
            Door(entrance, "Entrar", inside, Vector2.up, fader, 74f);
            var exit = Spot(room, "Exit Door", InRoom(RoomSize.x / 2f, 268), new Vector2(40f, 18f));
            Door(exit, "Sair", outside, Vector2.down, fader, 4f);
        }

        static void Door(GameObject go, string hint, Transform destination, Vector2 look, ScreenFader fader, float promptHeight)
        {
            var door = go.AddComponent<Doorway>();
            SetReferences(door, ("destination", destination), ("fader", fader), ("prompt", AddPrompt(go, promptHeight)));
            var data = new SerializedObject(door);
            data.FindProperty("hint").stringValue = hint;
            data.FindProperty("arrivalLook").vector2Value = look;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Os baús que o jogador põe. O modelo fica guardado, desligado, e cada baú novo é uma cópia dele.</summary>
        static PlacedChests BuildPlacedChests(PlayerController hero)
        {
            var owner = new GameObject("Placed Chests").AddComponent<PlacedChests>();
            var model = NewSprite("Chest Model", ArtImporter.ImportSingle(CaveArt + "/bau.png", 0.5f, 4f), 0);
            model.transform.SetParent(owner.transform, false);
            AddBox(model.gameObject, new Rect(-15f, 0f, 30f, 12f), 4f);
            var reach = model.gameObject.AddComponent<BoxCollider2D>();
            reach.isTrigger = true;
            reach.size = new Vector2(34f, 26f) / Ppu;
            var chest = model.gameObject.AddComponent<PlacedChest>();
            SetReferences(chest, ("prompt", AddPrompt(model.gameObject, 44f)));
            model.gameObject.SetActive(false);
            SetReferences(owner, ("item", WoodenChest()), ("template", chest), ("player", hero));
            var data = new SerializedObject(owner);
            var zones = data.FindProperty("zones");
            zones.arraySize = 2;
            zones.GetArrayElementAtIndex(0).rectValue = new Rect(RoomOrigin, RoomSize / Ppu);
            zones.GetArrayElementAtIndex(1).rectValue = new Rect(0f, 0f, layout.width / (float)Ppu, layout.height / (float)Ppu);
            data.ApplyModifiedPropertiesWithoutUndo();
            return owner;
        }

        static void Examine(Transform room, string text, Vector3 position, float width, float promptHeight, string hint = "Examinar")
        {
            var spot = Spot(room, text, position, new Vector2(width, 14f));
            SetReferences(AddDialogue(spot, promptHeight, hint), ("dialogue", TextFor(text)));
        }

        static GameObject Spot(Transform parent, string name, Vector3 position, Vector2 pixels)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.position = position;
            var area = go.AddComponent<BoxCollider2D>();
            area.isTrigger = true;
            area.size = pixels / Ppu;
            return go;
        }

        static Transform Marker(string name, Vector3 position)
        {
            var go = new GameObject(name);
            go.transform.position = position;
            return go.transform;
        }

        static void Place(Transform room, string name, string art, float x, float centerY, int order)
        {
            var sprite = NewSprite(name, ArtImporter.ImportSingle($"{InteriorArt}/{art}.png"), order);
            sprite.transform.SetParent(room, false);
            sprite.transform.position = InRoom(x, centerY);
        }

        static Light2D RoomLight(Transform room, string name, float x, float y, Color color, float intensity, float radius)
        {
            var light = NewLight(room.gameObject, name, Light2D.LightType.Point, color, intensity);
            light.transform.position = InRoom(x, y);
            light.pointLightInnerRadius = 0.3f;
            light.pointLightOuterRadius = radius;
            light.falloffIntensity = 0.55f;
            return light;
        }
    }
}
