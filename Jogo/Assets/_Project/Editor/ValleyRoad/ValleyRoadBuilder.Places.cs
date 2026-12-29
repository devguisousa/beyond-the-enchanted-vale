using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Items;
using EnchantedVale.World;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>
    /// Lugares que se exploram por dentro, um por cena, carregados como as regiões. O desenho, as paredes e as posições vêm de
    /// Arte/pixellab (capela.py). Aqui ficam as peças que se mexem.
    /// </summary>
    public static partial class ValleyRoadBuilder
    {
        const string PlacesArt = Root + "/Art/Environments/Places", PlacesFolder = Root + "/Editor/ValleyRoad/Places";
        [Serializable] class PlaceLayout { public string name; public float width, height; public CaveBox[] solids; public CaveSpot[] objects, marks; }

        // longe dos mapas e das regiões. Lugar novo entra no fim: a posição vai para o jogo salvo
        static readonly string[] PlaceNames = { "capela" };
        const float PlacesX = 600f, PlacesY = 400f, PlaceStep = 120f;

        static PlaceLayout LoadPlace(string name) => JsonUtility.FromJson<PlaceLayout>(File.ReadAllText($"{PlacesFolder}/{name}.json"));
        static Vector2 PlaceCorner(string name) => new(PlacesX + PlaceStep * Array.IndexOf(PlaceNames, name), PlacesY);
        static (string id, Rect area)[] PlaceAreas() => PlaceNames.Select(n => { var p = LoadPlace(n); return (n, new Rect(PlaceCorner(n), new Vector2(p.width, p.height) / Ppu)); }).ToArray();

        static string[] BuildPlaces()
        {
            var paths = new List<string>();
            foreach (var (id, area) in PlaceAreas())
            {
                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                BuildChapel(LoadPlace(id), area, Effects());
                var path = $"{RegionScenes}/{RegionLoader.ScenePrefix}{id}.unity";
                EditorSceneManager.SaveScene(scene, path);
                paths.Add(path);
            }
            return paths.ToArray();
        }

        // ---------------------------------------------------------------- peças que servem a qualquer lugar
        static Vector3 InPlace(PlaceLayout place, float x, float y) => Snap(new Vector3(PlaceCorner(place.name).x + x / Ppu, PlaceCorner(place.name).y + (place.height - y) / Ppu));
        static Vector3 MarkIn(PlaceLayout place, string name) { var m = place.marks.First(k => k.name == name); return InPlace(place, m.x, m.baseY); }

        static Transform BuildPlaceShell(PlaceLayout place)
        {
            var root = new GameObject("Place " + place.name).transform;
            var back = NewSprite("Background", ArtImporter.ImportSingle($"{PlacesArt}/{place.name}/{place.name}_fundo.png"), -100);
            back.transform.SetParent(root, false);
            back.transform.position = InPlace(place, place.width / 2f, place.height / 2f);
            var walls = new GameObject("Walls");
            walls.transform.SetParent(root, false);
            foreach (var s in place.solids)
            {
                var box = walls.AddComponent<BoxCollider2D>();
                box.size = new Vector2(s.width, s.height) / Ppu;
                box.offset = InPlace(place, s.x + s.width / 2f, s.y + s.height / 2f);
            }
            return root;
        }

        static void PlaceGate(Transform root, string here, string to, string via, string hint, Vector3 place, Vector2 pixels, float promptHeight, Vector3 arrival, Vector2 look, string needs = "", string opens = "")
        {
            var spot = Spot(root, $"Door {here} {to} {via}", place, pixels);
            var mark = Marker($"Arrival {here} {to} {via}", arrival);
            mark.SetParent(root, true);
            var door = spot.AddComponent<PlaceDoor>();
            SetReferences(door, ("arrival", mark), ("prompt", AddPrompt(spot, promptHeight)));
            var data = new SerializedObject(door);
            data.FindProperty("here").stringValue = here;
            data.FindProperty("to").stringValue = to;
            data.FindProperty("via").stringValue = via;
            data.FindProperty("hint").stringValue = hint;
            data.FindProperty("look").vector2Value = look;
            data.FindProperty("needs").stringValue = needs;
            data.FindProperty("opens").stringValue = opens;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        static void PlaceStairs(Transform root, string name, string hint, Vector3 place, Vector3 arrival, Vector2 look, string needs = "")
        {
            var spot = Spot(root, name, place, new Vector2(46f, 30f));
            var mark = Marker(name + " Arrival", arrival);
            mark.SetParent(root, true);
            var stairs = spot.AddComponent<InnerStairs>();
            SetReferences(stairs, ("destination", mark), ("prompt", AddPrompt(spot, 40f)));
            var data = new SerializedObject(stairs);
            data.FindProperty("hint").stringValue = hint;
            data.FindProperty("look").vector2Value = look;
            data.FindProperty("needs").stringValue = needs;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        // ---------------------------------------------------------------- a Capela Afundada
        static void BuildChapel(PlaceLayout place, Rect area, EffectLibrary library)
        {
            const string Altar = "Capela:altar", LowWater = "Capela:agua_baixa", Sacristy = "Capela:sacristia", Shortcut = "Capela:atalho";
            var root = BuildPlaceShell(place);
            string art = $"{PlacesArt}/{place.name}/";
            Sprite Art(string name, float bottom = 4f) => ArtImporter.ImportSingle(art + name + ".png", 0.5f, bottom);
            Sprite[] Frames(string name, float bottom = 4f) => Enumerable.Range(0, 4).Select(i => Art($"{name}_{i}", bottom)).ToArray();
            Vector3 At(string mark) => MarkIn(place, mark);

            SpriteRenderer altar = null, wheel = null;
            foreach (var o in place.objects)
            {
                var position = InPlace(place, o.x, o.baseY);
                bool moves = o.name is "velas" or "braseiro", flat = o.name == "escada";
                var piece = NewSprite(o.name, Art(moves ? o.name + "_0" : o.name), flat ? -60 : 0);
                piece.transform.SetParent(root, false);
                piece.transform.position = position;
                if (flat) continue;
                if (moves)
                {
                    Animate(piece.gameObject, Frames(o.name), 7f, 0f);
                    bool big = o.name == "braseiro";
                    Glow(piece.transform, "Fire Light", position + Vector3.up * (big ? 1.1f : 0.5f), new Color(1f, 0.62f, 0.28f), big ? 1.25f : 1f, big ? 6.5f : 4.2f).gameObject.AddComponent<FireFlicker>();
                    if (!big) continue;
                }
                float half = piece.sprite.rect.width / 2f - 5f, depth = o.name switch { "altar" => 26f, "sino" => 22f, "banco1" or "banco2" or "banco3" => 16f, "nichos" => 8f, _ => 10f };
                AddBox(piece.gameObject, new Rect(-half, 0f, half * 2f, depth), 4f);
                if (o.name.StartsWith("coluna") || o.name.StartsWith("estatua")) AddCaster(piece);
                if (o.name == "altar") altar = piece;
                if (o.name == "roda") wheel = piece;
                if (o.name == "bau") BuildChest(root, piece, position, "Chest_capela_1", 120, IronBar(), 3);
                string text = o.name switch { "pia" => "capela_pia", "livro" => "capela_livro", "armario" => "capela_armario", "nichos" => "capela_nichos", "sino" => "capela_sino", _ => null };
                if (text != null) Examine(root, text, position + Vector3.down * (4f / Ppu), o.name == "nichos" ? 90f : 34f, 52f, o.name == "livro" ? "Ler" : "Olhar");
            }
            Examine(root, "capela_bancos", InPlace(place, 640f - 320f - 170f, 1170f - 420f + 6f), 60f, 40f, "Olhar");

            // a porta da frente e o buraco na torre
            PlaceGate(root, "capela", "mata", "frente", "Sair", At("entrada") + Vector3.down * (14f / Ppu), new Vector2(60f, 18f), 6f, At("entrada") + Vector3.up * 0.5f, Vector2.up);
            Glow(root, "Daylight", At("entrada"), new Color(0.62f, 0.78f, 0.74f), 0.9f, 5f);
            var gap = NewSprite("Gap", Art("fresta"), -40);
            gap.transform.SetParent(root, false);
            gap.transform.position = At("atalho") + Vector3.up * (4f / Ppu);
            PlaceGate(root, "capela", "mata", "torre", "Passar pelo buraco", At("atalho") + Vector3.down * (6f / Ppu), new Vector2(34f, 16f), 44f, At("atalho") + Vector3.down * 0.7f, Vector2.down, opens: Shortcut);

            // a chave está ao lado do sino que não é sino
            var shine = NewSprite("Key", Art("chao_chave"), 0);
            shine.transform.SetParent(root, false);
            shine.transform.position = At("chave");
            Glow(shine.transform, "Shine", At("chave") + Vector3.up * 0.2f, new Color(1f, 0.84f, 0.5f), 0.7f, 1.8f);
            BuildChest(root, shine, At("chave"), "Capela:chave", 0, ChapelKey(), 1);
            var pick = root.GetComponentsInChildren<TreasureChest>().Last();
            SetReferences(pick, ("opened", Art("vazio")));
            var words = new SerializedObject(pick);
            words.FindProperty("hint").stringValue = "Pegar";
            words.ApplyModifiedPropertiesWithoutUndo();

            // a sacristia trancada, e a torre sempre aberta
            var closed = NewSprite("Sacristy Door", Art("porta", 2f), 0);
            closed.transform.SetParent(root, false);
            closed.transform.position = At("porta_sacristia");
            var solid = new GameObject("Door Solid").AddComponent<BoxCollider2D>();
            solid.transform.SetParent(root, false);
            solid.transform.position = At("porta_sacristia");
            solid.size = new Vector2(1.6f, 0.4f);
            SpriteRenderer Leaf(string mark)
            {
                var leaf = NewSprite("Open Door", Art("porta_aberta", 2f), 0);
                leaf.transform.SetParent(root, false);
                leaf.transform.position = At(mark);
                return leaf;
            }
            var door = Spot(root, "Sacristy", At("porta_sacristia") + Vector3.down * (6f / Ppu), new Vector2(44f, 16f)).AddComponent<LockedDoor>();
            SetReferences(door, ("key", ChapelKey()), ("solid", solid), ("closed", closed), ("opened", Leaf("porta_sacristia")), ("prompt", AddPrompt(door.gameObject, 60f)));
            var lockData = new SerializedObject(door);
            lockData.FindProperty("mark").stringValue = Sacristy;
            lockData.FindProperty("lockedText").stringValue = "Trancada.\nA fechadura é nova.";
            lockData.ApplyModifiedPropertiesWithoutUndo();
            Leaf("porta_torre");

            // vitrais: trigo, água e fogo
            var puzzle = new GameObject("Glass Puzzle").AddComponent<GlassPuzzle>();
            puzzle.transform.SetParent(root, false);
            puzzle.transform.position = InPlace(place, 320f, 400f);
            var panes = new[] { ("trigo", new Color(1f, 0.82f, 0.42f)), ("agua", new Color(0.42f, 0.74f, 1f)), ("fogo", new Color(1f, 0.42f, 0.34f)) }.Select(c =>
            {
                var here = At("vitral_" + c.Item1);
                var image = NewSprite("Pane", Art("vitral_" + c.Item1, 0f), -30);
                image.transform.SetParent(root, false);
                image.transform.position = here + Vector3.up * (2f / Ppu);
                var stain = NewSprite("Stain", ArtImporter.ImportSingle($"{art}mancha_{c.Item1}.png"), -85);
                stain.sharedMaterial = unlit;
                stain.transform.SetParent(root, false);
                stain.transform.position = Snap(here + new Vector3(-0.2f, -2.4f));
                var glow = Glow(root, "Glass Light", here + Vector3.down * 1.6f, c.Item2, 1.15f, 5f);
                var pane = Spot(root, "Pane " + c.Item1, here + Vector3.down * (22f / Ppu), new Vector2(36f, 16f)).AddComponent<StainedGlass>();
                SetReferences(pane, ("image", image), ("stain", stain), ("closed", Art("vitral_" + c.Item1, 0f)), ("open", Art($"vitral_{c.Item1}_aceso", 0f)), ("glow", glow), ("prompt", AddPrompt(pane.gameObject, 34f)));
                return pane;
            }).ToArray();
            SetReferences(puzzle, ("altar", altar.transform));
            SetList(puzzle, "panes", panes);
            var order = new SerializedObject(puzzle);
            order.FindProperty("mark").stringValue = Altar;
            order.FindProperty("slide").vector2Value = new Vector2(3.1f, 0f);
            order.ApplyModifiedPropertiesWithoutUndo();
            PlaceStairs(root, "Crypt Stairs", "Descer", At("descida"), At("chegada"), Vector2.up, Altar);
            PlaceStairs(root, "Nave Stairs", "Subir", At("chegada") + Vector3.down * (22f / Ppu), At("descida") + Vector3.down * 0.8f, Vector2.down);

            // a água da cripta
            SpriteRenderer Water(string name, Vector3 here)
            {
                var water = NewSprite(name, ArtImporter.ImportSingle($"{art}{name}_0.png"), -80);
                water.transform.SetParent(root, false);
                water.transform.position = here;
                Animate(water.gameObject, Enumerable.Range(0, 4).Select(i => ArtImporter.ImportSingle($"{art}{name}_{i}.png")).ToArray(), 3.4f, 0f);
                return water;
            }
            BoxCollider2D Barrier(string mark, Vector2 size)
            {
                var barrier = new GameObject("Water " + mark).AddComponent<BoxCollider2D>();
                barrier.transform.SetParent(root, false);
                barrier.transform.position = At(mark);
                barrier.size = size / Ppu;
                return barrier;
            }
            var pool = At("fosso");
            var level = Spot(root, "Water Wheel", wheel.transform.position + Vector3.down * (6f / Ppu), new Vector2(34f, 16f)).AddComponent<WaterLevel>();
            SetReferences(level, ("wheel", wheel), ("wheelHigh", Art("roda")), ("wheelLow", Art("roda_girada")), ("prompt", AddPrompt(level.gameObject, 56f)));
            SetList(level, "high", new[] { Water("agua_alta", pool), Water("agua_corredor", At("corredor")) });
            SetList(level, "low", new[] { Water("agua_baixa", pool) });
            SetList(level, "barriers", new Collider2D[] { Barrier("fosso", new Vector2(436f, 270f)), Barrier("corredor", new Vector2(84f, 50f)) });
            var water = new SerializedObject(level);
            water.FindProperty("mark").stringValue = LowWater;
            water.FindProperty("pool").rectValue = new Rect((Vector2)pool - new Vector2(430f, 266f) / Ppu / 2f, new Vector2(430f, 266f) / Ppu);
            water.ApplyModifiedPropertiesWithoutUndo();
            Glow(root, "Pool Light", pool, new Color(0.3f, 0.62f, 0.6f), 0.55f, 9f);

            int index = 0;
            foreach (var m in place.marks.Where(k => k.name is "afogado" or "sineiro")) BuildMonster(root, m.name, InPlace(place, m.x, m.baseY), area, null, null, library, index++);
        }

        /// <summary>Do lado de fora, na Mata: a porta entreaberta e o buraco da torre, que só serve depois de aberto por dentro.</summary>
        static void LinkChapel(Transform root, RegionLayout region)
        {
            var chapel = region.objects.First(o => o.name == "capela");
            PlaceGate(root, "mata", "capela", "frente", "Entrar", ToWorld(chapel.x - 16f, chapel.baseY + 6f), new Vector2(40f, 16f), 58f, ToWorld(chapel.x - 16f, chapel.baseY + 26f), Vector2.down);
            var gap = LifeSprite(root, "Gap", ArtImporter.ImportSingle($"{PlacesArt}/capela/fresta.png", 0.5f, 4f), 1, ToWorld(chapel.x + 78f, chapel.baseY - 2f));
            During(gap.gameObject, "Capela:atalho", "");
            PlaceGate(root, "mata", "capela", "torre", "Passar pelo buraco", ToWorld(chapel.x + 78f, chapel.baseY + 6f), new Vector2(34f, 16f), 46f, ToWorld(chapel.x + 78f, chapel.baseY + 26f), Vector2.down, needs: "Capela:atalho");
        }
    }
}
