namespace EnchantedVale.Dialogue
{
    /// <summary>Quando a voz soa em uma fala, e em que tom: uma nota por sílaba, subindo nas perguntas e descendo nos pontos.</summary>
    public static class Speech
    {
        const string Vowels = "aeiouáàâãéêíóôõúü";
        // quantas letras antes do fim da frase o tom começa a virar
        const int Turn = 14;
        const float Rise = 0.14f, Fall = 0.07f, Excite = 0.05f;

        static bool IsVowel(char c) => Vowels.IndexOf(char.ToLowerInvariant(c)) >= 0;

        /// <summary>A primeira vogal de cada grupo: em "loja", são duas; em "meu", uma.</summary>
        public static bool StartsSyllable(string line, int index) => index >= 0 && index < line.Length && IsVowel(line[index]) && (index == 0 || !IsVowel(line[index - 1]));

        /// <summary>Quanto multiplicar o tom de quem fala, neste ponto da frase.</summary>
        public static float ToneAt(string line, int index)
        {
            int end = index;
            while (end < line.Length && line[end] is not ('.' or '!' or '?' or '…')) end++;
            float near = 1f - System.Math.Min(1f, (end - index) / (float)Turn);
            return end >= line.Length ? 1f : line[end] switch { '?' => 1f + Rise * near, '!' => 1f + Excite, _ => 1f - Fall * near };
        }
    }
}
