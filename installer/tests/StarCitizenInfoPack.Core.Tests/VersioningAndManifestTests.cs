using Xunit;
using StarCitizenInfoPack.Core;

namespace StarCitizenInfoPack.Core.Tests;

public class VersioningAndManifestTests
{
    [Theory]
    [InlineData("v0.2.0", "0.1.0", true)]
    [InlineData("0.1.0", "0.1.0", false)]
    [InlineData("0.1.0", "0.2.0", false)]
    [InlineData("v1.0.0", "0.9.9", true)]
    public void ComparesReleaseVersions(string latest, string installed, bool newer)
    {
        Assert.Equal(newer, Versioning.IsNewer(latest, installed));
    }

    [Fact]
    public void ParsesLatestGitHubReleaseAssets()
    {
        var json = """
        {
          "tag_name": "v0.2.0",
          "name": "Star Citizen Info Pack 0.2.0",
          "body": "notes",
          "assets": [
            { "name": "StarCitizenInfoPack-0.2.0.zip", "browser_download_url": "https://example.test/pack.zip" },
            { "name": "manifest.json", "browser_download_url": "https://example.test/manifest.json" },
            { "name": "StarCitizenInfoPack-Installer.exe", "browser_download_url": "https://example.test/app.exe" }
          ]
        }
        """;
        var release = GitHubReleaseClient.ParseRelease(json);
        Assert.Equal("0.2.0", release.Version);
        Assert.Equal("https://example.test/pack.zip", release.ZipUrl);
        Assert.Equal("https://example.test/manifest.json", release.ManifestUrl);
    }

    [Fact]
    public void VerifiesSha256AndRejectsMismatch()
    {
        using var tmp = new TempDir();
        var file = Path.Combine(tmp.Path, "global.ini");
        File.WriteAllText(file, "hello");
        var hash = ManifestVerifier.Sha256File(file);
        var manifest = new PackManifest
        {
            Version = "0.1.0",
            Sha256 = new Dictionary<string, string> { ["global.ini"] = hash },
        };
        ManifestVerifier.VerifyFile(file, manifest, "global.ini");

        manifest.Sha256["global.ini"] = "00";
        Assert.Throws<InvalidOperationException>(() => ManifestVerifier.VerifyFile(file, manifest, "global.ini"));
    }

    [Fact]
    public void DefaultGitHubTargetIsTheInfoPackRepo()
    {
        Assert.Equal("RedLock-Code", AppConfig.GitHubOwner);
        Assert.Equal("star-citizen-info-pack", AppConfig.GitHubRepo);
        Assert.Equal("Star Citizen Info Pack", AppConfig.ProductName);
        Assert.Equal(".sc-info-pack-version.json", AppConfig.MarkerFileName);
    }
}
