using System;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;

namespace EnchantedVale.EditorTools
{
    /// <summary>Gera o jogo para Linux em Jogo/Builds (pasta fora do Git). VALE_SAIDA muda a pasta, para não mexer em um jogo aberto.</summary>
    public static class PlayerBuilder
    {
        [MenuItem("Enchanted Vale/Gerar jogo para Linux")]
        public static void BuildLinux()
        {
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
                locationPathName = (Environment.GetEnvironmentVariable("VALE_SAIDA") ?? "Builds/Linux") + "/EnchantedVale.x86_64",
                target = BuildTarget.StandaloneLinux64
            });
            if (report.summary.result != BuildResult.Succeeded)
                throw new InvalidOperationException("Falha ao gerar o jogo: " + report.summary.result);
        }
    }
}
