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
            "riacho" => "Beira do riacho",
            "gruta" => "Gruta",
            "ruina" => "Ruína",
            "estalagem" => "Estalagem",
            "biblioteca" => "Biblioteca",
            "bosque" => "Bosque Dourado",
            "colinas" => "Colinas do Vento",
            "mata" => "Mata Calada",
            "capela" => "Capela Afundada",
            "serraria" => "Serraria",
            "casas" => "Casas de Cura",
            "carvoaria" => "Carvoaria",
            "jardins" => "Jardins de Pedra",
            "arquivo" => "Arquivo dos Elfos",
            "clinica" => "Clínica",
            "lagocasas" => "Casa vazia",
            "porto" => "Porto afundado",
            "espelhos" => "Do outro lado",
            "oficinas" => "Oficinas da Serra",
            "quartel" => "Quartel do Campo Raso",
            "mercado" => "Mercado dos Lampiões",
            "coracao" => "O Coração",
            "campo" => "Campo Raso",
            "serra" => "Serra Alta",
            "lago" => "Lago Fundo",
            "charco" => "Charco dos Lampiões",
            "costa" => "Costa Partida",
            "mosteiro" => "Mosteiro do Sino",
            _ => string.Empty
        };

        /// <summary>A região a que o lugar pertence. Nulo dentro das casas: entrar em uma porta não é viajar.</summary>
        public static string RegionOf(string id) => id switch
        {
            "rio" => "vila",
            "riacho" => "bosque",
            "vale" or "vila" or "gruta" or "ruina" or "bosque" or "colinas" or "mata" or "campo" or "serra" or "lago" => id,
            _ => null
        };
    }
}
