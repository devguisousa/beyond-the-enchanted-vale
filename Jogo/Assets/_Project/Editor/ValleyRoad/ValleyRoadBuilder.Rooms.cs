using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>Salas do vilarejo que dá para visitar. O desenho e os móveis vêm de Arte/pixellab/salas.py.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string RoomArt = Root + "/Art/Environments/Rooms";
        const string RoomsLayoutPath = Root + "/Editor/ValleyRoad/rooms_layout.json";

        [Serializable] class RoomList { public Room[] rooms; }
        [Serializable] class Room { public string name; public float width, height; public Furnishing[] furniture; }
        [Serializable] class Furnishing { public string name; public float x, baseY, width, depth; }

        // canto de cada sala na cena, longe dos mapas e entre si
        static readonly Dictionary<string, Vector2> RoomPlaces = new()
        {
            ["estalagem"] = new Vector2(140f, 0f), ["biblioteca"] = new Vector2(180f, 0f),
        };

        static readonly Dictionary<string, (float opens, float closes)> OpeningHours = new()
        {
            ["estalagem"] = (7f, 22f), ["biblioteca"] = (9f, 17f),
        };

        static Room[] LoadRooms() => JsonUtility.FromJson<RoomList>(File.ReadAllText(RoomsLayoutPath)).rooms;

        static Vector3 PointIn(string room, float px, float pyFromTop, float wait = 0f)
        {
            var place = RoomPlaces[room];
            return new Vector3(place.x + px / Ppu, place.y + (LoadRooms().First(r => r.name == room).height - pyFromTop) / Ppu, wait);
        }

        static void BuildRooms(PlayerController hero, GameTime time, ScreenFader fader)
        {
            foreach (var room in LoadRooms())
            {
                var parent = new GameObject("Room " + room.name).transform;
                BuildRoomShell(parent, room);
                foreach (var piece in room.furniture) BuildPiece(parent, room.name, piece);
                BuildRoomDoors(parent, room, time, fader);
            }

            const string inn = "estalagem", library = "biblioteca";
            var innRoot = GameObject.Find("Room " + inn).transform;
            var libraryRoot = GameObject.Find("Room " + library).transform;
            Rug(innRoot, inn, 232f, 222f);
            Rug(libraryRoot, library, 352f, 228f);

            var warm = new Color(1f, 0.6f, 0.28f);
            Glow(innRoot, "Fire Light", PointIn(inn, 456, 92), warm, 0.95f, 10f).gameObject.AddComponent<FireFlicker>();
            foreach (var (x, y) in new[] { (120f, 180f), (232f, 204f), (368f, 190f), (308f, 100f) })
                NightLight(innRoot, PointIn(inn, x, y), warm, 0.6f, 5f);
            Glow(libraryRoot, "Desk Light", PointIn(library, 262, 130), warm, 0.45f, 6f).gameObject.AddComponent<FireFlicker>();

            Examine(innRoot, "livro_hospedes", PointIn(inn, 246, 140), 30f, 46f, "Ler");
            Examine(innRoot, "escada_quartos", PointIn(inn, 56, 124), 50f, 60f);
            Examine(innRoot, "chaves", PointIn(inn, 405, 92), 34f, 74f);
            Examine(libraryRoot, "mapa_vale", PointIn(library, 236, 92), 60f, 80f);
            Examine(libraryRoot, "estante_falha", PointIn(library, 356, 124), 44f, 76f);
            Examine(libraryRoot, "fichario", PointIn(library, 292, 124), 30f, 62f);
            Examine(libraryRoot, "livro_aberto", PointIn(library, 236, 176), 36f, 44f, "Ler");

            var jonas = BuildNpc("Jonas", Root + "/Art/Characters/Jonas", "jonas", 0.9f, 1.25f, 62f, TextFor("jonas"), hero,
                PointIn(inn, 330, 152), PointIn(inn, 330, 152, 12f), PointIn(inn, 392, 148, 5f), PointIn(inn, 330, 152, 6f), PointIn(inn, 330, 196), PointIn(inn, 300, 208, 4f), PointIn(inn, 330, 196));
            AddExpression(jonas, "Jonas", hero, time);
        }

        static void BuildRoomShell(Transform parent, Room room)
        {
            var back = NewSprite("Background", ArtImporter.ImportSingle($"{RoomArt}/{room.name}_fundo.png"), -100);
            back.transform.SetParent(parent, false);
            back.transform.position = PointIn(room.name, room.width / 2f, room.height / 2f);
            var walls = new GameObject("Walls").AddComponent<EdgeCollider2D>();
            walls.transform.SetParent(parent, false);
            Vector2 At(float x, float y) => PointIn(room.name, x, y);
            float right = room.width - 13f, bottom = room.height - 16f;
            walls.points = new[] { At(13, 95), At(right, 95), At(right, bottom), At(13, bottom), At(13, 95) };
        }

        static void BuildPiece(Transform parent, string room, Furnishing piece)
        {
            const float sortLine = 4f;
            var sprite = NewSprite(piece.name, ArtImporter.ImportSingle($"{RoomArt}/{piece.name}.png", 0.5f, sortLine), 0);
            sprite.transform.SetParent(parent, false);
            sprite.transform.position = PointIn(room, piece.x, piece.baseY - sortLine);
            AddBox(sprite.gameObject, new Rect(-piece.width / 2f, 0f, piece.width, piece.depth), sortLine);
            if (piece.name != "lareira") return;
            var fire = NewSprite("Fire", ArtImporter.ImportSingle(RoomArt + "/lareira_fogo.png", 0.5f, sortLine), 1);
            fire.sharedMaterial = unlit;
            fire.transform.SetParent(sprite.transform, false);
        }

        static void BuildRoomDoors(Transform parent, Room room, GameTime time, ScreenFader fader)
        {
            var place = layout.objects.First(o => o.name == room.name);
            float door = place.x + layout.buildings.First(b => b.name == room.name).door;
            var outside = Marker(room.name + " Outside", ToWorld(door, place.baseY + 14));
            var inside = Marker(room.name + " Inside", PointIn(room.name, room.width / 2f, room.height - 38f));

            var entrance = Spot(null, "Door " + room.name, ToWorld(door, place.baseY - 4), new Vector2(34f, 14f));
            Door(entrance, "Entrar", inside, Vector2.up, fader, 74f);
            var closed = new GameObject("porta_" + room.name);
            closed.transform.SetParent(entrance.transform, false);
            var text = AddDialogue(closed, 74f, "Bater");
            SetReferences(text, ("dialogue", TextFor("porta_" + room.name)));
            SetReferences(entrance.GetComponent<Doorway>(), ("time", time), ("closedText", text));
            var hours = new SerializedObject(entrance.GetComponent<Doorway>());
            hours.FindProperty("opensAt").floatValue = OpeningHours[room.name].opens;
            hours.FindProperty("closesAt").floatValue = OpeningHours[room.name].closes;
            hours.ApplyModifiedPropertiesWithoutUndo();

            var exit = Spot(parent, "Exit", PointIn(room.name, room.width / 2f, room.height - 20f), new Vector2(40f, 18f));
            Door(exit, "Sair", outside, Vector2.down, fader, 4f);
        }

        static void Rug(Transform parent, string room, float x, float centerY)
        {
            var rug = NewSprite("Rug", ArtImporter.ImportSingle(RoomArt + "/tapete.png"), -90);
            rug.transform.SetParent(parent, false);
            rug.transform.position = PointIn(room, x, centerY);
        }

        static UnityEngine.Rendering.Universal.Light2D Glow(Transform parent, string name, Vector3 position, Color color, float intensity, float radius)
        {
            var light = RoomLight(parent, name, 0f, 0f, color, intensity, radius);
            light.transform.position = position;
            return light;
        }

        static void NightLight(Transform parent, Vector3 position, Color color, float intensity, float radius)
        {
            var light = Glow(parent, "Candle", position, color, intensity, radius);
            SetReferences(light.gameObject.AddComponent<NightGlow>(), ("lamp", light));
        }
    }
}
