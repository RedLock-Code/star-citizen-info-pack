using Xunit;
using System.IO.Compression;
using StarCitizenInfoPack.Core;

namespace StarCitizenInfoPack.Core.Tests;

public class PackInstallerTests
{
    [Fact]
    public async Task InstallWritesGlobalIniMarkerAndSafeUserCfg()
    {
        using var tmp = new TempDir();
        var channel = Path.Combine(tmp.Path, "LIVE");
        Directory.CreateDirectory(Path.Combine(channel, "Bin64"));
        File.WriteAllText(Path.Combine(channel, "user.cfg"), "r_MotionBlur = 0\n");

        var zip = Path.Combine(tmp.Path, "StarCitizenInfoPack-0.1.0.zip");
        WritePackZip(zip, "item_Name=Test");
        var manifest = new PackManifest
        {
            Version = "0.1.0",
            Sha256 = new Dictionary<string, string>
            {
                ["StarCitizenInfoPack-0.1.0.zip"] = ManifestVerifier.Sha256File(zip),
            },
        };

        var installer = new PackInstaller();
        var result = await installer.InstallFromZipAsync(channel, zip, "0.1.0", manifest);
        Assert.True(result.Success);
        Assert.True(File.Exists(Path.Combine(channel, "data", "Localization", "english", "global.ini")));
        Assert.True(File.Exists(Path.Combine(channel, ".sc-info-pack-version.json")));
        Assert.Equal("0.1.0", installer.InstalledVersion(channel));
        var cfg = File.ReadAllText(Path.Combine(channel, "user.cfg"));
        Assert.Contains("r_MotionBlur = 0", cfg);
        Assert.Contains("g_language = english", cfg);
    }

    [Fact]
    public async Task UninstallRestoresVanillaAndRevertsOnlyAddedLanguageLine()
    {
        using var tmp = new TempDir();
        var channel = Path.Combine(tmp.Path, "LIVE");
        Directory.CreateDirectory(Path.Combine(channel, "Bin64"));
        File.WriteAllText(Path.Combine(channel, "user.cfg"), "r_MotionBlur = 0\n");
        var zip = Path.Combine(tmp.Path, "pack.zip");
        WritePackZip(zip, "item_Name=Test");

        var installer = new PackInstaller();
        await installer.InstallFromZipAsync(channel, zip, "0.1.0");
        var result = installer.Uninstall(channel);
        Assert.True(result.Success);
        Assert.False(File.Exists(Path.Combine(channel, "data", "Localization", "english", "global.ini")));
        Assert.False(File.Exists(Path.Combine(channel, ".sc-info-pack-version.json")));
        var cfg = File.ReadAllText(Path.Combine(channel, "user.cfg"));
        Assert.Contains("r_MotionBlur = 0", cfg);
        Assert.DoesNotContain("g_language", cfg);
    }

    private static void WritePackZip(string zipPath, string iniBody)
    {
        using var archive = ZipFile.Open(zipPath, ZipArchiveMode.Create);
        var entry = archive.CreateEntry("data/Localization/english/global.ini");
        using var writer = new StreamWriter(entry.Open());
        writer.Write(iniBody);
    }
}
