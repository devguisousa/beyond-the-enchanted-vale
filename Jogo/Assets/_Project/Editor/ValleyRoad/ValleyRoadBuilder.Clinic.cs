using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>A clínica da Marina por dentro (capítulo 6). O que há nela vem de Arte/pixellab/clinica.py.</summary>
    public static partial class ValleyRoadBuilder
    {
        static void BuildClinic(PlaceLayout place)
        {
            var root = BuildPlaceShell(place);
            foreach (var o in place.objects)
            {
                bool onWall = o.name == "desenhos", flat = o.name == "tapete";
                var piece = NewSprite(o.name, ArtImporter.ImportSingle($"{PlacesArt}/{place.name}/{o.name}.png", 0.5f, onWall ? 0f : 4f), flat ? -60 : onWall ? -20 : 0);
                piece.transform.SetParent(root, false);
                piece.transform.position = InPlace(place, o.x, o.baseY);
                if (onWall || flat) continue;
                float half = piece.sprite.rect.width / 2f - 4f, depth = o.name switch { "maca" or "maca2" => 78f, "fogao" or "bancada" => 32f, "armario" => 16f, _ => 10f };
                AddBox(piece.gameObject, new Rect(-half, 0f, half * 2f, depth), 4f);
            }
            Examine(root, "clinica_estante", InPlace(place, 62f, 134f), 70f, 60f, "Olhar");
            Examine(root, "clinica_cama", InPlace(place, 92f, 276f), 90f, 60f, "Olhar");
            Examine(root, "clinica_desenhos", InPlace(place, 284f, 98f), 80f, 60f, "Olhar");
            var fire = new Color(1f, 0.62f, 0.3f);
            Glow(root, "Hearth", MarkIn(place, "fogo"), fire, 1.2f, 8f).gameObject.AddComponent<FireFlicker>();
            Glow(root, "Lamp", MarkIn(place, "marina") + Vector3.up * 0.6f, new Color(1f, 0.86f, 0.62f), 1f, 8f);
            Glow(root, "Window Light", MarkIn(place, "janela") + Vector3.down * 1.5f, new Color(0.8f, 0.88f, 1f), 0.6f, 7f);
            Glow(root, "Bed Light", InPlace(place, 92f, 220f), new Color(1f, 0.86f, 0.62f), 0.7f, 6f);
            var entry = MarkIn(place, "entrada");
            PlaceGate(root, "clinica", "vila", "frente", "Sair", entry + Vector3.down * (6f / Ppu), new Vector2(50f, 16f), 8f, entry + Vector3.up * 0.7f, Vector2.up);
        }
    }
}
