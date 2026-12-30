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
        [Serializable] class PlaceLayout { public string name; public float width, height; public CaveBox[] solids, mid, floor, raft1, raft2; public CaveSpot[] objects, marks; }

        // longe dos mapas e das regiões. Lugar novo entra no fim: a posição vai para o jogo salvo
        static readonly string[] PlaceNames = { "capela", "serraria", "casas", "carvoaria", "jardins", "arquivo", "clinica", "lagocasas", "porto", "espelhos", "oficinas", "quartel", "mercado", "mosteiro", "coracao" };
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
                if (id == "capela") BuildChapel(LoadPlace(id), area, Effects());
                else if (id == "serraria") BuildSawmill(LoadPlace(id), area, Effects());
                else if (id == "clinica") BuildClinic(LoadPlace(id));
                else if (id is "oficinas" or "quartel" or "mercado" or "mosteiro" or "coracao") BuildFinalPlace(LoadPlace(id), area, Effects());
                else if (id == "espelhos") BuildMirrors(LoadPlace(id), area, Effects());
                else if (id == "porto") BuildPort(LoadPlace(id), area, Effects());
                else if (id == "lagocasas") BuildLakeHouses(LoadPlace(id));
                else if (id == "arquivo") BuildArchive(LoadPlace(id), area, Effects());
                else if (id == "jardins") BuildGardens(LoadPlace(id), area, Effects());
                else if (id == "carvoaria") BuildCharcoalHut(LoadPlace(id));
                else BuildCureHouses(LoadPlace(id), area, Effects());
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

        // ---------------------------------------------------------------- as casas de cura da Mata Calada
        static void BuildCureHouses(PlaceLayout place, Rect area, EffectLibrary library)
        {
            const string Roots = "Casas:raizes", Near = "Casas:irma_perto", Gone = "Casas:irma_foi";
            var root = BuildPlaceShell(place);
            string art = $"{PlacesArt}/{place.name}/";
            Sprite Art(string name, float bottom = 4f) => ArtImporter.ImportSingle(art + name + ".png", 0.5f, bottom);
            Vector3 At(string mark) => MarkIn(place, mark);
            SpriteRenderer Piece(string name, Vector3 position, int order = 0, float bottom = 4f)
            {
                var piece = NewSprite(name, Art(name, bottom), order);
                piece.transform.SetParent(root, false);
                piece.transform.position = position;
                return piece;
            }
            var crystal = new Color(0.62f, 0.9f, 1f);

            int lamps = 0;
            foreach (var o in place.objects)
            {
                var position = InPlace(place, o.x, o.baseY);
                bool onWall = o.name is "prateleira" or "prateleira_vazia" or "parede_clara";
                var piece = Piece(o.name == "banheira" ? "banheira_0" : o.name, position, onWall ? -20 : 0);
                piece.name = o.name;
                if (o.name == "banheira") Animate(piece.gameObject, Enumerable.Range(0, 4).Select(i => Art("banheira_" + i)).ToArray(), 3f, 0f);
                if (o.name == "lampada")
                {
                    var lamp = piece.gameObject.AddComponent<CrystalLamp>();
                    SetReferences(lamp, ("image", piece), ("lit", Art("lampada_acesa")), ("glow", Glow(piece.transform, "Crystal Light", position + Vector3.up * 1.5f, crystal, 0f, 4.5f)));
                    var data = new SerializedObject(lamp);
                    data.FindProperty("mark").stringValue = "Casas:lampada" + ++lamps;
                    data.ApplyModifiedPropertiesWithoutUndo();
                }
                if (o.name == "bau") BuildChest(root, piece, position, "Chest_casas_1", 90, IronBar(), 2);
                if (o.name == "parede_clara") Examine(root, "casas_parede", position + Vector3.down * (10f / Ppu), 90f, 60f, "Olhar");
                if (onWall) continue;
                float half = piece.sprite.rect.width / 2f - 4f;
                AddBox(piece.gameObject, new Rect(-half, 0f, half * 2f, o.name switch { "cama" or "cama_desfeita" => 62f, "caminha" => 46f, "banheira" => 72f, "canteiro1" or "canteiro2" or "canteiro3" => 16f, _ => 10f }), 4f);
            }
            // o quarto que anda: a cada volta, mais uma cama foi usada
            var empty = place.objects.Where(o => o.name == "cama" && o.x > 3000f).ToArray();
            for (int i = 0; i < 2; i++)
            {
                var used = Piece("cama_desfeita", InPlace(place, empty[i * 2].x, empty[i * 2].baseY), 1);
                During(used.gameObject, CureRooms.MarkPrefix + (i + 2), "");
            }

            // luz de fora só no átrio e no jardim. O resto é a luz do herói
            Glow(root, "Daylight", At("entrada") + Vector3.up * 1.5f, new Color(0.86f, 0.96f, 0.84f), 1.05f, 9f);
            Glow(root, "Garden Light", At("irma") + Vector3.down * 3f, new Color(0.6f, 0.82f, 0.9f), 0.7f, 11f);
            foreach (var (x, y) in new[] { (560f, 540f), (960f, 540f), (1320f, 540f), (232f, 1230f), (1232f, 1220f), (2240f, 540f), (2224f, 1220f), (3224f, 540f) }) Glow(root, "Dim Light", InPlace(place, x, y), new Color(0.56f, 0.74f, 0.74f), 0.34f, 9f);

            PlaceGate(root, "casas", "mata", "frente", "Sair", At("entrada") + Vector3.down * (4f / Ppu), new Vector2(56f, 16f), 8f, At("entrada") + Vector3.up * 0.8f, Vector2.up);

            // as cinco portas e as seis saídas
            var rooms = new GameObject("Cure Rooms").AddComponent<CureRooms>();
            rooms.transform.SetParent(root, false);
            CureDoor Door(Vector3 where, int door, string room, float promptHeight)
            {
                var spot = Spot(root, door < 0 ? "Exit " + room : "Cure Door " + (door + 1), where, new Vector2(40f, 18f));
                var part = spot.AddComponent<CureDoor>();
                SetReferences(part, ("owner", rooms), ("prompt", AddPrompt(spot, promptHeight)));
                var data = new SerializedObject(part);
                data.FindProperty("door").intValue = door;
                data.FindProperty("room").stringValue = room;
                data.ApplyModifiedPropertiesWithoutUndo();
                return part;
            }
            Transform Spotted(string name, Vector3 where)
            {
                var mark = Marker(name, where);
                mark.SetParent(root, true);
                return mark;
            }
            var fronts = new List<Transform>();
            for (int i = 0; i < 5; i++)
            {
                var where = At("porta" + (i + 1));
                Piece("porta", where, -19).name = "Door Art " + (i + 1);
                Door(where + Vector3.down * (8f / Ppu), i, "", 66f);
                fronts.Add(Spotted("Front " + (i + 1), where + Vector3.down * 0.9f));
            }
            var leaf = Piece("marca_folha", At("porta3"), 12, 14f);
            leaf.sharedMaterial = unlit;
            SetReferences(leaf.gameObject.AddComponent<Revealed>(), ("image", leaf));
            var wards = new[] { "enfermaria", "botica", "banho", "criancas", CureRooms.Moving, CureRooms.Garden };
            SetReferences(rooms, ("leaf", leaf.transform));
            SetList(rooms, "fronts", fronts.ToArray());
            var roomData = new SerializedObject(rooms);
            roomData.FindProperty("leafHeight").floatValue = 3.95f;
            var list = roomData.FindProperty("rooms");
            list.arraySize = wards.Length;
            for (int i = 0; i < wards.Length; i++)
            {
                var exit = At("saida_" + wards[i]);
                list.GetArrayElementAtIndex(i).FindPropertyRelative("name").stringValue = wards[i];
                list.GetArrayElementAtIndex(i).FindPropertyRelative("arrival").objectReferenceValue = Spotted("Arrival " + wards[i], exit + Vector3.up * 0.9f);
                if (wards[i] != CureRooms.Garden) Door(exit, -1, wards[i], 8f);
            }
            roomData.ApplyModifiedPropertiesWithoutUndo();

            // o que só a luz mostra
            foreach (var (name, mark, x, y) in new[] { ("marca_mao", "", 2210f, 1120f), ("marca_mao", "", 2300f, 1104f), ("recado", "Casas:recado", 330f, 1118f), ("marca_mao", "", 3224f, 416f), ("marca_pegada", "", 420f, 584f), ("marca_pegada", "", 610f, 560f), ("marca_pegada", "", 800f, 590f) })
            {
                var hidden = Piece(name, InPlace(place, x, y), name == "marca_pegada" ? -70 : -18);
                hidden.sharedMaterial = unlit;
                var shown = hidden.gameObject.AddComponent<Revealed>();
                SetReferences(shown, ("image", hidden));
                var data = new SerializedObject(shown);
                data.FindProperty("mark").stringValue = mark;
                data.ApplyModifiedPropertiesWithoutUndo();
            }
            Examine(root, "casas_enfermaria", InPlace(place, 324f, 1226f), 40f, 50f, "Olhar");
            Examine(root, "casas_botica", InPlace(place, 1150f, 1156f), 80f, 60f, "Olhar");
            Examine(root, "casas_banho", InPlace(place, 2240f, 556f), 90f, 50f, "Olhar");
            Examine(root, "casas_criancas", InPlace(place, 2250f, 1226f), 40f, 50f, "Olhar");
            Examine(root, "casas_vazias", InPlace(place, 3224f, 522f), 40f, 50f, "Olhar");
            var jar = Piece("frasco", InPlace(place, 1252f, 1190f), 2);
            During(jar.gameObject, "", "Cena:cap4_frasco");
            Examine(root, "casas_frasco", InPlace(place, 1246f, 1226f), 40f, 44f, "Ouvir");
            During(root.Find("casas_frasco").gameObject, "", "Cena:cap4_frasco");

            // a irmã, do outro lado da pedra
            var wall = Piece("parede_clara_acesa", At("irma") + Vector3.down * (0f / Ppu), -19);
            During(wall.gameObject, Near, Gone);
            var sister = Piece("irma_0", At("irma") + Vector3.up * (2f / Ppu), -18);
            sister.name = "Sister";
            sister.sharedMaterial = unlit;
            Animate(sister.gameObject, Enumerable.Range(0, 4).Select(i => Art("irma_" + i)).ToArray(), 4f, 0f);
            During(sister.gameObject, Near, Gone);

            // a saída do jardim, e as raízes que a fecham
            PlaceStairs(root, "Garden Exit", "Sair", At("raizes") + Vector3.up * (4f / Ppu), At("entrada") + Vector3.up * 1.6f, Vector2.up, needs: Roots);
            var roots = Piece("raizes", At("raizes"), 1);
            var barrier = AddBox(roots.gameObject, new Rect(-48f, 0f, 96f, 26f), 4f);
            var burning = roots.gameObject.AddComponent<Burnable>();
            SetReferences(burning, ("image", roots), ("burned", Art("raizes_queimadas")), ("effects", library));
            SetList(burning, "barriers", new Collider2D[] { barrier });
            var burnData = new SerializedObject(burning);
            burnData.FindProperty("mark").stringValue = Roots;
            burnData.ApplyModifiedPropertiesWithoutUndo();
            During(roots.gameObject, Gone, "");

            var bed = Spotted("Tuck Bed", At("leito"));
            int index = 0;
            foreach (var m in place.marks.Where(k => k.name is "zeladora" or "fungo" or "fantasma"))
            {
                var enemy = BuildMonster(root, m.name, InPlace(place, m.x, m.baseY), area, null, null, library, index++);
                if (enemy is Caretaker) SetReferences(enemy, ("bed", bed));
            }
        }

        /// <summary>Do lado de fora, na Mata: a gruta tapada do canto sudoeste tem uma porta, e só a luz mostra.</summary>
        static void LinkCureHouses(Transform root, RegionLayout region)
        {
            var cave = region.objects.First(o => o.name == "gruta" && o.x < 1000f);
            string art = $"{PlacesArt}/casas/";
            void Hidden(string name, float x, float y, string mark, int order, float bottom = 4f, bool shines = true)
            {
                var hidden = LifeSprite(root, name, ArtImporter.ImportSingle(art + name + ".png", 0.5f, bottom), order, ToWorld(x, y), shines);
                var shown = hidden.gameObject.AddComponent<Revealed>();
                SetReferences(shown, ("image", hidden));
                var data = new SerializedObject(shown);
                data.FindProperty("mark").stringValue = mark;
                data.ApplyModifiedPropertiesWithoutUndo();
            }
            // o desenho tem o tamanho da gruta e a mesma base: a porta cai no fundo da boca, com a luz do lugar e atrás das pedras da frente
            // Um pixel abaixo dela, para ser desenhada depois; e na mesma camada do herói, que passa na frente
            float line = Specs["gruta"].SortLine - 1f;
            Hidden("porta_na_gruta", cave.x, cave.baseY - line, "Casas:porta", 0, line, shines: false);
            Hidden("recado", cave.x, cave.baseY - 96f, "", 3);
            foreach (var (x, y) in new[] { (1690f, 930f), (1640f, 980f), (1596f, 1040f), (cave.x + 40f, cave.baseY + 60f), (cave.x + 14f, cave.baseY + 34f) }) Hidden("marca_pegada", x, y, "", -20);
            PlaceGate(root, "mata", "casas", "frente", "Entrar", ToWorld(cave.x, cave.baseY + 6f), new Vector2(40f, 16f), 62f, ToWorld(cave.x, cave.baseY + 30f), Vector2.down, needs: "Casas:porta");
        }

        // ---------------------------------------------------------------- a serraria do Bosque Dourado
        static void BuildSawmill(PlaceLayout place, Rect area, EffectLibrary library)
        {
            const string Water = "Serraria:agua", Cart = "Serraria:carrinho", Rope = "Serraria:corda";
            var root = BuildPlaceShell(place);
            string art = $"{PlacesArt}/{place.name}/";
            Sprite Art(string name, float bottom = 4f) => ArtImporter.ImportSingle(art + name + ".png", 0.5f, bottom);
            Sprite[] Frames(string name, int count, float bottom = 4f) => Enumerable.Range(0, count).Select(i => Art($"{name}_{i}", bottom)).ToArray();
            Vector3 At(string mark) => MarkIn(place, mark);
            SpriteRenderer Piece(string name, Vector3 position, int order = 0, float bottom = 4f)
            {
                var piece = NewSprite(name, Art(name, bottom), order);
                piece.transform.SetParent(root, false);
                piece.transform.position = position;
                return piece;
            }

            SpriteLoop saw = null, wheel = null;
            SpriteRenderer gate = null;
            foreach (var o in place.objects)
            {
                var position = InPlace(place, o.x, o.baseY);
                bool onWall = o.name is "casaco" or "mapa_na_parede" or "escada_de_mao", flat = o.name == "alcapao";
                int frames = o.name switch { "serra" => 4, "roda_dagua" => 8, _ => 0 };
                var piece = Piece(frames > 0 ? o.name + "_0" : o.name, position, flat ? -60 : onWall ? -20 : 0);
                piece.name = o.name;
                if (frames > 0)
                {
                    Animate(piece.gameObject, Frames(o.name, frames), o.name == "serra" ? 18f : 7f, 0f);
                    if (o.name == "serra") saw = piece.GetComponent<SpriteLoop>();
                    else wheel = piece.GetComponent<SpriteLoop>();
                    continue; // as duas ficam sobre um vão que já não deixa passar
                }
                if (o.name == "comporta") gate = piece;
                if (onWall || flat) continue;
                float half = piece.sprite.rect.width / 2f - 5f;
                AddBox(piece.gameObject, new Rect(-half, 0f, half * 2f, o.name switch { "tabuas" => 18f, "toras" => 20f, "saco_de_dormir" => 12f, _ => 14f }), 4f);
            }
            Examine(root, "serraria_casaco", InPlace(place, 566f, 96f), 34f, 60f, "Olhar");
            Examine(root, "serraria_bancada", InPlace(place, 232f, 128f), 60f, 50f, "Olhar");
            Examine(root, "serraria_mapa", InPlace(place, 2750f + 268f, 100f), 30f, 50f, "Olhar");
            Examine(root, "serraria_mesa", InPlace(place, 2750f + 204f, 142f), 44f, 48f, "Ler");
            Examine(root, "serraria_saco", InPlace(place, 2750f + 92f, 172f), 60f, 40f, "Olhar");

            // luz: a frente é aberta, e o resto é candeia e fresta
            Glow(root, "Daylight", At("entrada") + Vector3.up * 1.2f, new Color(1f, 0.82f, 0.52f), 1.15f, 9f);
            foreach (var (x, y, strength, radius) in new[] { (110f, 150f, 0.95f, 8f), (640f, 150f, 1f, 9f), (436f, 260f, 0.55f, 9f), (690f, 330f, 0.6f, 8f) }) Glow(root, "Crack Light", InPlace(place, x, y), new Color(1f, 0.8f, 0.5f), strength, radius);
            Glow(root, "Wheel Light", InPlace(place, 1500f + 300f, 180f), new Color(0.6f, 0.76f, 0.78f), 0.85f, 10f);
            Glow(root, "Loft Light", InPlace(place, 2750f + 380f, 130f), new Color(1f, 0.82f, 0.56f), 1.1f, 12f);
            Glow(root, "Candle Light", InPlace(place, 2750f + 190f, 120f), new Color(1f, 0.62f, 0.3f), 0.55f, 4f).gameObject.AddComponent<FireFlicker>();

            PlaceGate(root, "serraria", "bosque", "frente", "Sair", At("entrada") + Vector3.down * (6f / Ppu), new Vector2(50f, 16f), 8f, At("entrada") + Vector3.up * 0.7f, Vector2.up);
            PlaceStairs(root, "Wheel Hatch", "Descer", At("alcapao_salao"), At("alcapao_roda") + Vector3.down * 1.1f, Vector2.down);
            PlaceStairs(root, "Hall Hatch", "Subir", At("alcapao_roda"), At("alcapao_salao") + Vector3.up * 0.9f, Vector2.up);
            PlaceStairs(root, "Loft Ladder", "Subir", At("escada_salao"), At("alcapao_sotao") + Vector3.left * 1.4f, Vector2.left);
            PlaceStairs(root, "Loft Hatch", "Descer", At("alcapao_sotao"), At("escada_salao") + Vector3.down * 0.7f, Vector2.down);
            // a corda da janela do sótão: atalho para fora, e depois para dentro
            var rope = Piece("corda_na_janela", At("janela") + Vector3.up * (4f / Ppu), -15);
            During(rope.gameObject, Rope, "");
            PlaceGate(root, "serraria", "bosque", "janela", "Descer pela janela", At("janela") + Vector3.down * (6f / Ppu), new Vector2(40f, 16f), 48f, At("janela") + Vector3.down * 0.8f, Vector2.down, opens: Rope);

            // a peça que falta na comporta
            var crank = Piece("chao_manivela", At("manivela"));
            Glow(crank.transform, "Shine", At("manivela") + Vector3.up * 0.2f, new Color(1f, 0.84f, 0.5f), 0.6f, 1.6f);
            BuildChest(root, crank, At("manivela"), "Serraria:manivela", 0, Crank(), 1);
            var pick = root.GetComponentsInChildren<TreasureChest>().Last();
            SetReferences(pick, ("opened", Art("vazio")));
            var words = new SerializedObject(pick);
            words.FindProperty("hint").stringValue = "Pegar";
            words.ApplyModifiedPropertiesWithoutUndo();

            MachineLever Lever(string name, Vector3 where, float promptHeight, SpriteRenderer image, string off, string on, string mark, string hint, string needs, string idle, ItemData part, string missing)
            {
                var lever = Spot(root, name, where, new Vector2(40f, 16f)).AddComponent<MachineLever>();
                SetReferences(lever, ("image", image), ("off", Art(off)), ("on", Art(on)), ("prompt", AddPrompt(lever.gameObject, promptHeight)));
                if (part != null) SetReferences(lever, ("part", part));
                var data = new SerializedObject(lever);
                data.FindProperty("mark").stringValue = mark;
                data.FindProperty("hint").stringValue = hint;
                data.FindProperty("needs").stringValue = needs;
                data.FindProperty("idleText").stringValue = idle;
                data.FindProperty("missingText").stringValue = missing;
                data.ApplyModifiedPropertiesWithoutUndo();
                return lever;
            }
            Lever("Sluice", InPlace(place, 1500f + 150f, 224f), 60f, gate, "comporta", "comporta_aberta", Water, "Abrir a comporta", "", "", Crank(), "Falta a manivela.\nSem ela, o eixo não gira.");
            var handle = Piece("alavanca", At("alavanca"));
            AddBox(handle.gameObject, new Rect(-10f, 0f, 20f, 8f), 4f);
            Lever("Saw Lever", At("alavanca") + Vector3.down * (6f / Ppu), 54f, handle, "alavanca", "alavanca_baixa", Cart, "Puxar a alavanca", Water, "A alavanca desce solta.\nNão tem força nenhuma embaixo.", null, "");

            void Moves(GameObject what, string mark, Vector2 slide, SpriteLoop[] loops, SpriteRenderer[] shows, SpriteRenderer[] hides, Collider2D[] barriers)
            {
                var part = what.AddComponent<MovesWithStory>();
                SetList(part, "loops", loops);
                SetList(part, "shows", shows);
                SetList(part, "hides", hides);
                SetList(part, "barriers", barriers);
                var data = new SerializedObject(part);
                data.FindProperty("mark").stringValue = mark;
                data.FindProperty("slide").vector2Value = slide;
                data.ApplyModifiedPropertiesWithoutUndo();
            }
            var none = Array.Empty<SpriteRenderer>();
            var full = NewSprite("Flume", ArtImporter.ImportSingle(art + "calha_cheia_0.png"), -80);
            full.transform.SetParent(root, false);
            full.transform.position = At("calha");
            Animate(full.gameObject, Enumerable.Range(0, 4).Select(i => ArtImporter.ImportSingle($"{art}calha_cheia_{i}.png")).ToArray(), 8f, 0f);
            var dry = NewSprite("Dry Flume", ArtImporter.ImportSingle(art + "calha_seca.png"), -81);
            dry.transform.SetParent(root, false);
            dry.transform.position = At("calha");
            Moves(new GameObject("Mill Race"), Water, Vector2.zero, new[] { wheel }, new[] { full }, new[] { dry }, Array.Empty<Collider2D>());

            // o vão da serra: a tora no carrinho vira ponte. Acima e abaixo dela, continua fechado
            BoxCollider2D Gap(string name, float y0, float y1)
            {
                var gap = new GameObject(name).AddComponent<BoxCollider2D>();
                gap.transform.SetParent(root, false);
                gap.transform.position = InPlace(place, 436f, (y0 + y1) / 2f);
                gap.size = new Vector2(80f, y1 - y0) / Ppu;
                return gap;
            }
            Gap("Gap North", 88f, 272f);
            Gap("Gap South", 304f, 438f);
            var bridge = Gap("Gap Bridge", 272f, 304f);
            var cart = Piece("carrinho", At("carrinho"), -30);
            var cartSolid = AddBox(cart.gameObject, new Rect(-72f, 0f, 144f, 34f), 4f);
            Moves(cart.gameObject, Cart, (Vector2)(At("carrinho_fim") - At("carrinho")), new[] { saw }, none, none, new Collider2D[] { bridge, cartSolid });

            int index = 0;
            foreach (var m in place.marks.Where(k => k.name == "fera")) BuildMonster(root, "galhos", InPlace(place, m.x, m.baseY), area, null, null, library, index++);
        }

        /// <summary>Do lado de fora, no Bosque: a porta da serraria e a corda que desce do sótão.</summary>
        static void LinkSawmill(Transform root, RegionLayout region)
        {
            var mill = region.objects.First(o => o.name == "serraria");
            PlaceGate(root, "bosque", "serraria", "frente", "Entrar", ToWorld(mill.x + 97f, mill.baseY + 6f), new Vector2(40f, 16f), 62f, ToWorld(mill.x + 97f, mill.baseY + 28f), Vector2.down);
            var rope = LifeSprite(root, "Rope", ArtImporter.ImportSingle($"{PlacesArt}/serraria/corda_na_janela.png", 0.5f, 4f), 1, ToWorld(mill.x - 118f, mill.baseY - 2f));
            During(rope.gameObject, "Serraria:corda", "");
            PlaceGate(root, "bosque", "serraria", "janela", "Subir pela corda", ToWorld(mill.x - 118f, mill.baseY + 6f), new Vector2(34f, 16f), 46f, ToWorld(mill.x - 118f, mill.baseY + 28f), Vector2.down, needs: "Serraria:corda");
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
