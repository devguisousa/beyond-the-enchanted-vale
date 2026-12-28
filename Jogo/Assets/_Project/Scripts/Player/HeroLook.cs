using System;

namespace EnchantedVale.Player
{
    /// <summary>As escolhas do jogador ao criar o protagonista. Cada uma é a posição na lista do guarda-roupa; zero é o original.</summary>
    [Serializable]
    public struct HeroLook
    {
        public int skin, hair, coat, scarf, trousers, hairstyle, accessory;

        public bool IsOriginal => (skin | hair | coat | scarf | trousers | hairstyle | accessory) == 0;
    }
}
