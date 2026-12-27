using System.Text.RegularExpressions;

namespace EnchantedVale.Dialogue
{
    /// <summary>
    /// Adapta os textos ao protagonista: {nome} vira o nome escolhido, e {o|a} fica com a
    /// primeira ou a segunda forma. Exemplo: "Você está parad{o|a}, {nome}."
    /// </summary>
    public static class TextTokens
    {
        static readonly Regex Gendered = new(@"\{([^{}|]*)\|([^{}|]*)\}");

        public static string Fill(string text, string heroName, bool feminine) =>
            Gendered.Replace(text, feminine ? "$2" : "$1").Replace("{nome}", heroName);
    }
}
