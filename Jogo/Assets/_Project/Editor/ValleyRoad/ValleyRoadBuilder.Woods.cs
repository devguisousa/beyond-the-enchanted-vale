using System;
using System.Linq;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>O que o Bosque Dourado tem de próprio: a árvore que vira ponte, a carvoaria, o posto de caça e o pomar.</summary>
    public static partial class ValleyRoadBuilder
    {
        static void LinkWoods(Transform root, RegionLayout region, string art)
        {
            const string Fallen = "Bosque:tronco";
            Placement Thing(string name) => region.objects.First(o => o.name == name);
            var none = Array.Empty<SpriteRenderer>();

            // a árvore inclinada só se empurra pelo lado da Mata. Deitada, liga as duas margens onde a ponte caiu
            Sprite leaning = RuinSprite(art, "arvore_inclinada", 8f);
            var tree = LifeSprite(root, "Leaning Tree", leaning, 0, ToWorld(region.logX - 88f, region.logY + 8f));
            var trunk = AddBox(tree.gameObject, new Rect(-46f, 0f, 34f, 12f), 0f);
            var log = LifeSprite(root, "Fallen Log", RuinSprite(art, "tronco_ponte", 26f), -44, ToWorld(region.logX, region.logY));
            var gap = new GameObject("Log Gap").AddComponent<BoxCollider2D>();
            gap.transform.SetParent(root, false);
            gap.transform.position = ToWorld(region.logX, region.logY);
            gap.size = new Vector2(76f, 40f) / Ppu;
            var push = Spot(root, "Leaning Tree Push", ToWorld(region.logX - 118f, region.logY + 16f), new Vector2(44f, 20f)).AddComponent<MachineLever>();
            SetReferences(push, ("image", tree), ("off", leaning), ("on", leaning), ("prompt", AddPrompt(push.gameObject, 62f)));
            var words = new SerializedObject(push);
            words.FindProperty("mark").stringValue = Fallen;
            words.FindProperty("hint").stringValue = "Empurrar a árvore";
            words.ApplyModifiedPropertiesWithoutUndo();
            Follow("Log Bridge", Fallen, Array.Empty<SpriteLoop>(), new[] { log }, new[] { tree }, new Collider2D[] { gap, trunk });

            // a roda de fora obedece à comporta de dentro da serraria
            var wheel = root.GetComponentsInChildren<SpriteLoop>().First(l => l.name == "roda_agua");
            Follow("Mill Wheel", "Serraria:agua", new[] { wheel }, none, none, Array.Empty<Collider2D>());

            var hut = Thing("cabana_carvao");
            PlaceGate(root, "bosque", "carvoaria", "frente", "Entrar", ToWorld(hut.x + 3f, hut.baseY + 6f), new Vector2(40f, 16f), 62f, ToWorld(hut.x + 3f, hut.baseY + 28f), Vector2.down);
            float sort = ruins["cabana_carvao"].sort;
            var pane = LifeSprite(root, "Window Glow", RuinSprite(art, "cabana_noite", sort), 1, ToWorld(hut.x, hut.baseY), shines: true);
            SetReferences(pane.gameObject.AddComponent<NightGlow>(), ("sprite", pane));

            // do alto, o olhar passa pela nascente, pelo pomar, pelo vau e pela fumaça da carvoaria: tudo o que ainda dá para visitar
            var post = Thing("posto_caca");
            var lookout = Spot(root, "Hunting Post", ToWorld(post.x, post.baseY + 8f), new Vector2(40f, 18f)).AddComponent<Lookout>();
            SetReferences(lookout, ("prompt", AddPrompt(lookout.gameObject, 96f)));
            var view = new SerializedObject(lookout);
            var sights = view.FindProperty("sights");
            var seen = new[] { (43f, 17f), (60f, 21f), (60f, 34f), (45f, 51f) };
            sights.arraySize = seen.Length;
            for (int i = 0; i < seen.Length; i++) sights.GetArrayElementAtIndex(i).vector2Value = ToWorld(seen[i].Item1 * region.tile, seen[i].Item2 * region.tile);
            view.ApplyModifiedPropertiesWithoutUndo();

            // maçã embaixo das macieiras do pomar, e galho onde se corta lenha
            Vector3 At(float x, float y) => ToWorld(x * region.tile, y * region.tile);
            Gather(root, null, null, null, "maca", AppleItem(), At(53.8f, 20.9f), At(57.6f, 19.2f), At(55.9f, 25.1f), At(68.9f, 24.5f), At(51.9f, 21.2f));
            Gather(root, null, null, null, "galho", WoodItem(), At(48.6f, 55.2f), At(37.6f, 55f), At(26.2f, 43.4f), At(108.4f, 50.4f), At(107.6f, 76f));

            void Follow(string name, string mark, SpriteLoop[] loops, SpriteRenderer[] shows, SpriteRenderer[] hides, Collider2D[] barriers) => FollowMark(root, name, mark, loops, shows, hides, barriers);
        }

        /// <summary>O que gira, aparece, some ou deixa passar quando a história ganha uma marca.</summary>
        static void FollowMark(Transform root, string name, string mark, SpriteLoop[] loops, SpriteRenderer[] shows, SpriteRenderer[] hides, Collider2D[] barriers)
        {
            var part = new GameObject(name).AddComponent<MovesWithStory>();
            part.transform.SetParent(root, false);
            SetList(part, "loops", loops);
            SetList(part, "shows", shows);
            SetList(part, "hides", hides);
            SetList(part, "barriers", barriers);
            var data = new SerializedObject(part);
            data.FindProperty("mark").stringValue = mark;
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>A cabana de quem vigia o carvão: um cômodo, com tudo em dobro.</summary>
        static void BuildCharcoalHut(PlaceLayout place)
        {
            var root = BuildPlaceShell(place);
            foreach (var o in place.objects)
            {
                bool onWall = o.name is "martelos" or "placar", flat = o.name == "tapete";
                var piece = NewSprite(o.name, ArtImporter.ImportSingle($"{PlacesArt}/{place.name}/{o.name}.png", 0.5f, onWall ? 0f : 4f), flat ? -60 : onWall ? -20 : 0);
                piece.transform.SetParent(root, false);
                piece.transform.position = InPlace(place, o.x, o.baseY);
                if (onWall || flat) continue;
                float half = piece.sprite.rect.width / 2f - 4f, depth = o.name switch { "catre_grande" or "catre_pequeno" => 78f, "fogao" => 34f, "mesa_damas" => 32f, "toras" => 20f, _ => 10f };
                AddBox(piece.gameObject, new Rect(-half, 0f, half * 2f, depth), 4f);
            }
            Examine(root, "carvoaria_martelos", InPlace(place, 146f, 96f), 44f, 60f, "Olhar");
            Examine(root, "carvoaria_placar", InPlace(place, 214f, 96f), 56f, 60f, "Olhar");
            Examine(root, "carvoaria_mesa", InPlace(place, 206f, 184f), 60f, 58f, "Olhar");
            Examine(root, "carvoaria_camas", InPlace(place, 368f, 200f), 90f, 60f, "Olhar");
            var fire = new Color(1f, 0.62f, 0.3f);
            Glow(root, "Hearth", MarkIn(place, "fogo"), fire, 1.2f, 8f).gameObject.AddComponent<FireFlicker>();
            Glow(root, "Window Light", MarkIn(place, "janela") + Vector3.down, new Color(1f, 0.86f, 0.62f), 0.9f, 8f);
            Glow(root, "Door Light", MarkIn(place, "entrada") + Vector3.up * 0.8f, new Color(1f, 0.84f, 0.58f), 0.8f, 7f);
            var entry = MarkIn(place, "entrada");
            PlaceGate(root, "carvoaria", "bosque", "frente", "Sair", entry + Vector3.down * (6f / Ppu), new Vector2(50f, 16f), 8f, entry + Vector3.up * 0.7f, Vector2.up);
        }
    }
}
