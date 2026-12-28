using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.Settings;
using EnchantedVale.Story;
using EnchantedVale.World;
using NUnit.Framework;
using Unity.Profiling;
using UnityEngine;
using UnityEngine.Profiling;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

namespace EnchantedVale.Tests
{
    /// <summary>
    /// Mede o custo de um quadro em situações do jogo. Só roda quando pedido: ./testar.sh PerformanceProbe
    /// O resultado vai para Logs/testes/desempenho.csv. Roda dentro do editor, que é mais lento que o jogo pronto.
    /// </summary>
    [Explicit]
    public sealed class PerformanceProbe
    {
        const int Frames = 240;

        readonly List<string> rows = new() { "situacao;media_ms;p99_ms;pior_ms;fps_medio;logica_ms;desenho_ms;lixo_kb_por_quadro;memoria_mb" };
        PlayerController player;
        RenderTexture screen;
        Texture2D pixel;

        [UnityTest, Timeout(900000)]
        public IEnumerator Medir()
        {
            // nada de tocar no jogo salvo nem nas preferências de quem está medindo
            SaveFile.FolderOverride = Path.Combine(Path.GetTempPath(), "vale-desempenho");
            GameSettings.Detach(true);
            GameSettings.Scenes = false;
            Application.targetFrameRate = -1;
            QualitySettings.vSyncCount = 0;
            screen = new RenderTexture(1280, 720, 24);
            pixel = new Texture2D(1, 1, TextureFormat.RGB24, false);
            var clock = Stopwatch.StartNew();
            GameSession.StartNew("Teste", story: false);
            yield return SceneManager.LoadSceneAsync("ValleyRoad");
            yield return null;
            rows.Add($"carregar o jogo;{clock.ElapsedMilliseconds};;;;;;;");
            player = UnityEngine.Object.FindFirstObjectByType<PlayerController>();
            player.GetComponent<HeroCombat>().Shelter(99999f);
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();

            time.Clock.SetHour(10f);
            yield return Measure("vale, de dia");
            var people = UnityEngine.Object.FindObjectsByType<NPCs.NpcController>(FindObjectsSortMode.None);
            // o ponto do vilarejo com mais gente em volta
            time.Clock.SetHour(10f);
            yield return new WaitForSeconds(1f);
            var busy = people.OrderByDescending(p => people.Count(q => Vector2.Distance(p.transform.position, q.transform.position) < 9f)).First();
            player.Teleport((Vector2)busy.transform.position + Vector2.down);
            yield return Measure($"vilarejo, {people.Count(q => Vector2.Distance(busy.transform.position, q.transform.position) < 9f)} moradores por perto");
            time.Clock.SetHour(22f);
            yield return Measure("vilarejo, à noite");
            time.Clock.SetHour(10f);

            string here = "vale";
            foreach (var to in new[] { "bosque", "mata", "vila", "colinas", "campo", "colinas", "vila", "serra" })
            {
                clock.Restart();
                yield return Cross(here, to);
                rows.Add($"passagem {here} para {to};{clock.ElapsedMilliseconds};;;;;;;");
                here = to;
                if (to == "vila" || rows.Any(r => r.StartsWith("região " + to))) continue;
                yield return Measure("região " + to);
                var foes = Enemy.Alive.Where(e => e.transform.position.x > 500f).ToArray();
                var center = foes.OrderByDescending(e => foes.Count(f => Vector2.Distance(e.transform.position, f.transform.position) < 9f)).First();
                var back = player.transform.position;
                player.Teleport((Vector2)center.transform.position + Vector2.down * 2f);
                yield return Measure($"luta em {to}, {foes.Count(f => Vector2.Distance(center.transform.position, f.transform.position) < 9f)} criaturas");
                player.Teleport(back);
                yield return null;
            }

            GameSettings.Scenes = true;
            GameSession.StartNew("Teste", story: true);
            GameSession.IsBrandNew = true;
            yield return SceneManager.LoadSceneAsync("ValleyRoad");
            yield return new WaitForSeconds(1f);
            Assert.IsTrue(UnityEngine.Object.FindFirstObjectByType<SceneDirector>().IsPlaying);
            yield return Measure("cena da chegada");

            Directory.CreateDirectory("Logs/testes");
            File.WriteAllLines("Logs/testes/desempenho.csv", rows);
        }

        [TearDown]
        public void Restore()
        {
            SaveFile.FolderOverride = null;
            GameSettings.Detach(false);
        }

        IEnumerator Cross(string here, string to)
        {
            Vector2 edge = RegionGate.Between(here, to).transform.position;
            player.Teleport(edge);
            for (float limit = Time.time + 20f; Time.time < limit;)
            {
                yield return null;
                if (player.CanAct && Vector2.Distance(player.transform.position, edge) > 3f) break;
            }
        }

        IEnumerator Measure(string name)
        {
            yield return new WaitForSeconds(0.8f);
            var camera = Camera.main;
            var total = new List<double>();
            double draw = 0;
            var garbage = ProfilerRecorder.StartNew(ProfilerCategory.Memory, "GC Allocated In Frame", Frames);
            var frame = Stopwatch.StartNew();
            var painting = new Stopwatch();
            for (int i = 0; i < Frames; i++)
            {
                yield return null;
                painting.Restart();
                camera.targetTexture = screen;
                camera.Render();
                RenderTexture.active = screen;
                pixel.ReadPixels(new Rect(0, 0, 1, 1), 0, 0); // espera a placa de vídeo terminar
                RenderTexture.active = null;
                camera.targetTexture = null;
                draw += painting.Elapsed.TotalMilliseconds;
                total.Add(frame.Elapsed.TotalMilliseconds);
                frame.Restart();
            }
            double bytes = 0;
            for (int i = 0; i < garbage.Count; i++) bytes += garbage.GetSample(i).Value;
            bytes /= Math.Max(1, garbage.Count);
            garbage.Dispose();
            var sorted = total.OrderBy(t => t).ToArray();
            double mean = total.Average();
            draw /= Frames;
            rows.Add(FormattableString.Invariant($"{name};{mean:0.0};{sorted[(int)(Frames * 0.99)]:0.0};{sorted[^1]:0.0};{1000 / mean:0};{mean - draw:0.0};{draw:0.0};{bytes / 1024:0.0};{Profiler.GetTotalAllocatedMemoryLong() / 1048576}"));
        }
    }
}
