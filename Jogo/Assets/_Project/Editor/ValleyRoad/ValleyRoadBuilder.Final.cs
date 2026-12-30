using System;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>
    /// Os lugares dos capítulos 8 a 10 e os chefes de cada um. Planta, peças e posições vêm de Arte/pixellab/lugares_finais.py: nas
    /// marcas, "examina_" é um texto de Falas.txt, "monstro_" uma criatura, "luz_" uma luz e "peca" uma pedra ou lanterna da luta.
    /// </summary>
    public static partial class ValleyRoadBuilder
    {
        // região de onde se entra, o ponto em pixels, o nome da porta e a marca que a abre
        static readonly (string place, string region, float x, float y, string via, string needs)[] FinalDoors =
        {
            ("oficinas", "serra", 896f, 1846f, "mina", "Cena:fic_eleanor"), ("quartel", "campo", 2496f, 906f, "portao", "Cena:ser_fim"),
            ("mercado", "mata", 3392f, 2538f, "gruta", "Cena:ver_balanco"), ("mosteiro", "serra", 2016f, 413f, "pico", "Capitulo:10"),
        };
        // chefe, regra, a cena que o traz, a que o leva embora e a marca do fim da luta
        static readonly (string place, string boss, Warlord.Rule rule, string from, string until, string beaten)[] FinalBosses =
        {
            ("oficinas", "dhormyn", Warlord.Rule.Terrain, "Cena:ser_frente", "Cena:ser_fim", "Dhormyn:vencido"), ("quartel", "fyxes", Warlord.Rule.Duel, "Cena:for_frente", "Cena:for_fim", "Fyxes:vencida"),
            ("mercado", "aluzius", Warlord.Rule.Lantern, "Cena:alu_frente", "Cena:alu_fim", "Aluzius:vencido"), ("coracao", "borius", Warlord.Rule.All, "Cena:tra_fundo", "Cena:cor_escolha", "Borius:vencido"),
        };

        static void LinkFinalPlaces(Transform root, RegionLayout region)
        {
            foreach (var door in FinalDoors.Where(d => d.region == region.id))
            {
                Vector3 At(float y) => Snap(CornerOf(Array.IndexOf(Regions, region)) + new Vector2(door.x, region.height - y) / Ppu);
                PlaceGate(root, region.id, door.place, door.via, "Entrar", At(door.y), new Vector2(50f, 22f), 56f, At(door.y + 40f), Vector2.down, needs: door.needs);
            }
        }

        static void BuildFinalPlace(PlaceLayout place, Rect area, EffectLibrary library)
        {
            var root = BuildPlaceShell(place);
            Sprite Art(string name, float bottom = 4f) => ArtImporter.ImportSingle($"{PlacesArt}/{place.name}/{name}.png", 0.5f, bottom);
            SpriteRenderer Piece(string name, Vector3 position)
            {
                var piece = NewSprite(name, Art(name), 0);
                piece.transform.SetParent(root, false);
                piece.transform.position = position;
                return piece;
            }
            Color Shade(string kind) => kind switch { "brasa" => new Color(1f, 0.58f, 0.30f), "verde" => new Color(0.42f, 1f, 0.66f), _ => new Color(0.70f, 0.72f, 1f) };

            foreach (var o in place.objects)
            {
                var position = InPlace(place, o.x, o.baseY);
                var piece = Piece(o.name, position);
                float half = piece.sprite.rect.width / 2f - 4f;
                AddBox(piece.gameObject, new Rect(-half, 0f, half * 2f, 12f), 4f);
                if (o.name.StartsWith("coluna") || o.name.StartsWith("estatua")) AddCaster(piece);
                if (o.name == "lampada") Glow(piece.transform, "Lamp Light", position + Vector3.up * 1.2f, new Color(0.6f, 0.86f, 1f), 1.1f, 5f);
                if (o.name == "bau") BuildChest(root, piece, position, "Chest_" + place.name, 180, IronBar(), 4);
            }
            foreach (var mark in place.marks)
            {
                var position = InPlace(place, mark.x, mark.baseY);
                if (mark.name.StartsWith("examina_")) Examine(root, mark.name[8..], position, 44f, 56f, "Olhar");
                else if (mark.name.StartsWith("luz_")) Glow(root, "Place Light", position, Shade(mark.name[4..]), 0.95f, 8.5f).gameObject.AddComponent<FireFlicker>();
                else if (mark.name.StartsWith("monstro_")) BuildMonster(root, mark.name[8..], position, area, null, null, library, 0);
            }

            // o que cada chefe deixou na descida, conforme o que ouviu do protagonista. Os desenhos vêm de despedidas.py
            foreach (var (name, answer, x, y) in new[] { ("lampiao", "aluzius=deixar", 672f, 1478f), ("gancho", "aluzius=levar", 662f, 1478f), ("martelo", "dhormyn=parar", 740f, 1412f), ("corrente", "dhormyn=soltar", 734f, 1408f), ("luva", "fyxes=mao", 674f, 1344f), ("espada", "fyxes=respeito", 674f, 1344f) })
            {
                if (place.name != "coracao") break;
                var left = Piece("resta_" + name, InPlace(place, x, y));
                if (name == "lampiao") Glow(left.transform, "Lamp Light", left.transform.position + Vector3.up * 0.4f, new Color(1f, 0.72f, 0.38f), 1.2f, 4.2f).gameObject.AddComponent<FireFlicker>();
                During(left.gameObject, "Escolha:" + answer, "");
            }

            var entry = MarkIn(place, "entrada");
            var (region, via, needs) = place.name == "coracao" ? ("vila", "degrau", "") : FinalDoors.Where(d => d.place == place.name).Select(d => (d.region, d.via, "")).First();
            PlaceGate(root, place.name, region, via, "Sair", entry + Vector3.down * (12f / Ppu), new Vector2(60f, 18f), 6f, entry + Vector3.up * 0.7f, Vector2.up, needs: needs);
            Glow(root, "Entry Light", entry, new Color(0.72f, 0.80f, 0.92f), 0.9f, 6f);

            foreach (var fight in FinalBosses.Where(f => f.place == place.name))
            {
                var boss = (Warlord)BuildMonster(root, fight.boss, MarkIn(place, "chefe"), area, null, null, library, 0);
                bool stones = fight.rule == Warlord.Rule.Terrain;
                var glow = fight.rule == Warlord.Rule.Lantern ? Shade("verde") : new Color(1f, 0.90f, 0.66f);
                var pieces = place.marks.Where(m => m.name == "peca").Select(m =>
                {
                    var piece = Piece(stones ? "coluna_b" : "apagada", InPlace(place, m.x, m.baseY));
                    if (!stones) Glow(piece.transform, "Fight Light", piece.transform.position + Vector3.up * 0.8f, glow, 2.1f, 5.4f);
                    During(piece.gameObject, fight.from, "");
                    return piece;
                }).ToArray();
                SetList(boss, "pieces", pieces);
                var data = new SerializedObject(boss);
                data.FindProperty("rule").enumValueIndex = (int)fight.rule;
                data.FindProperty("beaten").stringValue = fight.beaten;
                data.ApplyModifiedPropertiesWithoutUndo();
                During(boss.gameObject, fight.from, fight.until);
            }
        }
    }
}
