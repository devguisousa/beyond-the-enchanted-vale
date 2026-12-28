namespace EnchantedVale.World
{
    /// <summary>Os lugares do jogo, pelo id que a cena usa.</summary>
    public static class Places
    {
        /// <summary>Como o lugar aparece escrito. Vazio se o id não é conhecido.</summary>
        public static string NameOf(string id) => id switch
        {
            "casa" => "Em casa",
            "vale" => "Caminho do vale",
            "vila" => "Vilarejo",
            "rio" => "Beira do rio",
            "gruta" => "Gruta",
            "ruina" => "Ruína",
            "estalagem" => "Estalagem",
            "biblioteca" => "Biblioteca",
            _ => string.Empty
        };

        /// <summary>A região a que o lugar pertence. Nulo dentro das casas: entrar em uma porta não é viajar.</summary>
        public static string RegionOf(string id) => id switch
        {
            "rio" => "vila",
            "vale" or "vila" or "gruta" or "ruina" => id,
            _ => null
        };
    }
}
