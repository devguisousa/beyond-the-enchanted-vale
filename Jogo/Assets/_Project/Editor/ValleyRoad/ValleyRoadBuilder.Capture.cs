using UnityEngine;
using EnchantedVale.World;

namespace EnchantedVale.EditorTools
{
    /// <summary>Capítulo 7: o degrau da casa que some, o coreto de volta, as lanternas da festa e a Lina fora do vilarejo depois dela.</summary>
    public static partial class ValleyRoadBuilder
    {
        static void BuildCaptureNight()
        {
            float height = LoadLayout(VillageLayoutPath).height / Ppu;
            Vector3 In(float x, float y) => Snap(new Vector3(VillageOrigin.x + x, VillageOrigin.y + height - y));

            // só o degrau ficou. Na noite da captura, há uma luz de janela onde não tem casa
            var step = NewSprite("Yellow Step", ArtImporter.ImportSingle(PlacesArt + "/espelhos/degrau.png", 0.5f, 4f), -60);
            step.transform.position = In(47.6f, 47.3f);
            SetReferences(AddDialogue(Spot(step.transform, "degrau_casa", In(47.6f, 47.3f), new Vector2(44f, 20f)), 26f, "Olhar"), ("dialogue", TextFor("degrau_casa")), ("box", Object.FindFirstObjectByType<EnchantedVale.Dialogue.DialogueBox>()));
            step.transform.GetChild(0).position = In(47.6f, 47.3f);
            During(step.gameObject, "Cena:mes_dezesseis", "");
            var window = new GameObject("Missing Window").transform;
            window.position = In(47.6f, 46.4f);
            Glow(window, "Window Light", window.position, new Color(1f, 0.82f, 0.46f), 1.7f, 4.6f);
            During(window.gameObject, "Cena:tri_balanco", "Cena:cap_borius");

            var stand = NewSprite("Bandstand", ArtImporter.ImportSingle(VillageArt + "/coreto.png", 0.5f, 6f), 0);
            stand.transform.position = In(37.8f, 46.1f);
            AddBox(stand.gameObject, new Rect(-46f, 0f, 92f, 20f), 8f);
            During(stand.gameObject, "CoretoNovo", "");

            var lanterns = new GameObject("Festival Lanterns").transform;
            foreach (var (x, y) in new[] { (36.4f, 44.6f), (39.4f, 44.2f), (38.8f, 38.4f), (45.2f, 38.4f), (42f, 45f), (46f, 43.6f), (42f, 40.4f) })
                Glow(lanterns, "Festival Lantern", In(x, y) + Vector3.up * 1.4f, new Color(1f, 0.72f, 0.38f), 1.25f, 6f).gameObject.AddComponent<FireFlicker>();
            During(lanterns.gameObject, "FestaGrande", "LinaLevada");

            // capítulo 10: a porta amarela, que só abre com os nomes
            var door = In(47.6f, 47.1f);
            PlaceGate(new GameObject("Yellow Door").transform, "vila", "coracao", "degrau", "Descer", door, new Vector2(44f, 20f), 40f, door + Vector3.down * 1f, Vector2.down, needs: "DegrauAberto");

            During(GameObject.Find("Lina"), "LinaSumiu", "LinaVolta", hides: true);
        }
    }
}
