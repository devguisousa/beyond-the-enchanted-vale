using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.U2D.Sprites;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>Configuração única de importação para toda a pixel art (PPU 32, sem filtro nem compressão).</summary>
    public static class ArtImporter
    {
        public const int PixelsPerUnit = 32;

        /// <summary>Uma imagem que o jogo lê pixel a pixel: carimbos de penteado e acessório.</summary>
        public static Texture2D ImportReadable(string path)
        {
            var importer = (TextureImporter)AssetImporter.GetAtPath(path);
            string before = EditorJsonUtility.ToJson(importer);
            ApplyPixelArt(importer, SpriteImportMode.Single);
            importer.isReadable = true;
            if (EditorJsonUtility.ToJson(importer) != before) importer.SaveAndReimport();
            return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        }

        /// <summary>Importa uma imagem inteira como um sprite. Pivô em pixels a partir da base.</summary>
        public static Sprite ImportSingle(string path, float pivotX = 0.5f, float? pivotPixelsFromBottom = null)
        {
            var importer = (TextureImporter)AssetImporter.GetAtPath(path);
            importer.GetSourceTextureWidthAndHeight(out int width, out int height);
            string before = EditorJsonUtility.ToJson(importer);
            ApplyPixelArt(importer, SpriteImportMode.Single);

            var settings = new TextureImporterSettings();
            importer.ReadTextureSettings(settings);
            settings.spriteAlignment = (int)SpriteAlignment.Custom;
            // o pivô cai sempre em um pixel inteiro: em meio pixel, a placa de vídeo troca de coluna
            // conforme a câmera anda, e aparecem tracinhos correndo pelo desenho
            settings.spritePivot = new Vector2(Mathf.Floor(width * pivotX) / width, (pivotPixelsFromBottom ?? Mathf.Floor(height / 2f)) / height);
            settings.spriteMeshType = SpriteMeshType.FullRect;
            importer.SetTextureSettings(settings);
            // reimportar é lento, e a montagem da cena passa por todas as imagens: só vale quando algo mudou
            if (EditorJsonUtility.ToJson(importer) != before) importer.SaveAndReimport();
            return AssetDatabase.LoadAssetAtPath<Sprite>(path);
        }

        /// <summary>Corta uma folha em grade, da esquerda para a direita e de cima para baixo.</summary>
        public static Sprite[] ImportSheet(string path, int cell, Vector2 pivot, int? cellHeight = null)
        {
            int tall = cellHeight ?? cell;
            var importer = (TextureImporter)AssetImporter.GetAtPath(path);
            importer.GetSourceTextureWidthAndHeight(out int width, out int height);
            int columns = width / cell, rows = height / tall;
            string before = EditorJsonUtility.ToJson(importer);
            ApplyPixelArt(importer, SpriteImportMode.Multiple);
            if (EditorJsonUtility.ToJson(importer) == before && IsCut(path, columns * rows, cell, tall, pivot, out var ready)) return ready;
            importer.SaveAndReimport();

            var factory = new SpriteDataProviderFactories();
            factory.Init();
            var provider = factory.GetSpriteEditorDataProviderFromObject(importer);
            provider.InitSpriteEditorDataProvider();

            // reaproveita os cortes existentes para não quebrar referências em cenas e prefabs
            var known = provider.GetSpriteRects().ToDictionary(r => r.name, r => r.spriteID);
            var prefix = System.IO.Path.GetFileNameWithoutExtension(path);
            var rects = new List<SpriteRect>();
            for (int i = 0; i < columns * rows; i++)
            {
                var name = $"{prefix}_{i:000}";
                rects.Add(new SpriteRect
                {
                    name = name,
                    spriteID = known.TryGetValue(name, out var id) ? id : GUID.Generate(),
                    rect = new Rect(i % columns * cell, height - (i / columns + 1) * tall, cell, tall),
                    alignment = SpriteAlignment.Custom,
                    pivot = pivot
                });
            }
            provider.SetSpriteRects(rects.ToArray());
            provider.GetDataProvider<ISpriteNameFileIdDataProvider>()
                .SetNameFileIdPairs(rects.Select(r => new SpriteNameFileIdPair(r.name, r.spriteID)));
            provider.Apply();
            importer.SaveAndReimport();

            var sprites = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Sprite>().OrderBy(s => s.name, StringComparer.Ordinal).ToArray();
            if (sprites.Length != columns * rows)
                throw new InvalidOperationException($"{path}: esperava {columns * rows} sprites, vieram {sprites.Length}.");
            return sprites;
        }

        /// <summary>A folha já está cortada como se pede: nada a refazer.</summary>
        static bool IsCut(string path, int count, int cell, int tall, Vector2 pivot, out Sprite[] sprites)
        {
            sprites = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Sprite>().OrderBy(s => s.name, StringComparer.Ordinal).ToArray();
            var wanted = new Vector2(pivot.x * cell, pivot.y * tall);
            return sprites.Length == count && sprites.All(s => s.rect.width == cell && s.rect.height == tall && Vector2.Distance(s.pivot, wanted) < 0.01f);
        }

        static void ApplyPixelArt(TextureImporter importer, SpriteImportMode mode)
        {
            importer.textureType = TextureImporterType.Sprite;
            importer.spriteImportMode = mode;
            importer.spritePixelsPerUnit = PixelsPerUnit;
            importer.filterMode = FilterMode.Point;
            importer.wrapMode = TextureWrapMode.Clamp;
            importer.mipmapEnabled = false;
            importer.alphaIsTransparency = true;
            importer.npotScale = TextureImporterNPOTScale.None;
            importer.textureCompression = TextureImporterCompression.Uncompressed;
            importer.maxTextureSize = 4096;
        }
    }
}
