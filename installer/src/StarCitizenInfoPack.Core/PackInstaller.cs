using System.IO.Compression;
using System.Text.Json;

namespace StarCitizenInfoPack.Core;

public sealed class PackInstaller
{
    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        WriteIndented = true,
        PropertyNameCaseInsensitive = true,
    };

    public InstallMarker? ReadMarker(string channelPath)
    {
        var path = MarkerPath(channelPath);
        if (!File.Exists(path))
        {
            return null;
        }

        try
        {
            return JsonSerializer.Deserialize<InstallMarker>(File.ReadAllText(path), JsonOptions);
        }
        catch
        {
            return null;
        }
    }

    public string? InstalledVersion(string channelPath) => ReadMarker(channelPath)?.Version;

    public async Task<InstallResult> InstallFromZipAsync(
        string channelPath,
        string zipPath,
        string version,
        PackManifest? manifest = null,
        CancellationToken cancellationToken = default)
    {
        if (!Directory.Exists(channelPath))
        {
            return Fail("That Star Citizen folder could not be found.");
        }

        if (manifest != null)
        {
            var zipName = Path.GetFileName(zipPath);
            if (manifest.Sha256.ContainsKey(zipName))
            {
                ManifestVerifier.VerifyFile(zipPath, manifest, zipName);
            }
            else
            {
                var zipKey = manifest.Sha256.Keys.FirstOrDefault(k => k.EndsWith(".zip", StringComparison.OrdinalIgnoreCase));
                if (zipKey != null)
                {
                    ManifestVerifier.VerifyFile(zipPath, manifest, zipKey);
                }
            }
        }

        var localizationDir = Path.Combine(channelPath, "data", "Localization", "english");
        Directory.CreateDirectory(localizationDir);
        var destination = Path.Combine(localizationDir, "global.ini");
        var backup = Path.Combine(localizationDir, "global.ini.sc-info-pack-backup");

        var existingMarker = ReadMarker(channelPath);
        string? previousBackup = existingMarker?.PreviousGlobalIniBackup;
        if (File.Exists(destination) && existingMarker == null && !File.Exists(backup))
        {
            File.Copy(destination, backup, overwrite: false);
            previousBackup = backup;
        }

        ExtractGlobalIni(zipPath, destination);

        if (manifest != null)
        {
            ManifestVerifier.VerifyFile(destination, manifest, "global.ini");
        }

        var cfg = UserCfg.EnsureEnglish(channelPath);
        var marker = new InstallMarker
        {
            Pack = AppConfig.ProductName,
            Version = version,
            Channel = Path.GetFileName(channelPath.TrimEnd(Path.DirectorySeparatorChar, Path.AltDirectorySeparatorChar)),
            InstalledAt = DateTime.UtcNow.ToString("o"),
            UserCfgCreated = existingMarker?.UserCfgCreated == true || cfg.CreatedFile,
            UserCfgAppendedLanguage = existingMarker?.UserCfgAppendedLanguage == true || cfg.AppendedLanguage,
            PreviousGlobalIniBackup = previousBackup,
        };
        await File.WriteAllTextAsync(
            MarkerPath(channelPath),
            JsonSerializer.Serialize(marker, JsonOptions),
            cancellationToken).ConfigureAwait(false);

        return new InstallResult
        {
            Success = true,
            Message = "Star Citizen Info Pack is ready. Launch the game to see the extra in-game details.",
        };
    }

    public InstallResult Uninstall(string channelPath)
    {
        if (!Directory.Exists(channelPath))
        {
            return Fail("That Star Citizen folder could not be found.");
        }

        var marker = ReadMarker(channelPath) ?? new InstallMarker();
        var destination = Path.Combine(channelPath, "data", "Localization", "english", "global.ini");
        var backup = marker.PreviousGlobalIniBackup
            ?? Path.Combine(channelPath, "data", "Localization", "english", "global.ini.sc-info-pack-backup");

        if (File.Exists(backup))
        {
            File.Copy(backup, destination, overwrite: true);
            File.Delete(backup);
        }
        else if (File.Exists(destination))
        {
            File.Delete(destination);
        }

        UserCfg.Revert(channelPath, marker);

        var markerPath = MarkerPath(channelPath);
        if (File.Exists(markerPath))
        {
            File.Delete(markerPath);
        }

        return new InstallResult
        {
            Success = true,
            Message = "The extra in-game info was removed. Star Citizen is back to its normal text.",
        };
    }

    public static void ExtractGlobalIni(string zipPath, string destination)
    {
        using var archive = ZipFile.OpenRead(zipPath);
        var entry = archive.Entries.FirstOrDefault(e =>
            e.FullName.Replace('\\', '/').Equals(AppConfig.LocalizationRelativePath, StringComparison.OrdinalIgnoreCase));
        if (entry == null)
        {
            throw new InvalidOperationException("The downloaded pack is missing the in-game text file.");
        }

        var normalized = entry.FullName.Replace('\\', '/');
        if (normalized.Contains("..", StringComparison.Ordinal) || Path.IsPathRooted(normalized))
        {
            throw new InvalidOperationException("The downloaded pack looks unsafe and was not installed.");
        }

        Directory.CreateDirectory(Path.GetDirectoryName(destination)!);
        entry.ExtractToFile(destination, overwrite: true);
    }

    private static string MarkerPath(string channelPath) =>
        Path.Combine(channelPath, AppConfig.MarkerFileName);

    private static InstallResult Fail(string message) =>
        new() { Success = false, Message = message };
}
