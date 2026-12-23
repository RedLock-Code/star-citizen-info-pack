using Xunit;
using StarCitizenInfoPack.Core;

namespace StarCitizenInfoPack.Core.Tests;

public class GameLocatorTests
{
    [Fact]
    public void DetectsLivePtuHotfixAndEptuFromLibraryFolder()
    {
        using var tmp = new TempDir();
        var library = Path.Combine(tmp.Path, "Games");
        foreach (var channel in new[] { "LIVE", "PTU", "HOTFIX", "EPTU" })
        {
            var dir = Path.Combine(library, "StarCitizen", channel);
            Directory.CreateDirectory(Path.Combine(dir, "Bin64"));
        }

        var locator = new GameLocator(extraRoots: new[] { library });
        var found = locator.Detect();
        Assert.Equal(new[] { "LIVE", "PTU", "HOTFIX", "EPTU" }, found.Select(c => c.Name).ToArray());
    }

    [Fact]
    public void DetectsChannelFromLauncherLogLibraryFolder()
    {
        using var tmp = new TempDir();
        var library = Path.Combine(tmp.Path, "RSI");
        Directory.CreateDirectory(Path.Combine(library, "StarCitizen", "LIVE", "Bin64"));
        var appData = Path.Combine(tmp.Path, "AppData");
        var logDir = Path.Combine(appData, "rsilauncher", "logs");
        Directory.CreateDirectory(logDir);
        File.WriteAllText(
            Path.Combine(logDir, "log.log"),
            "{ \"event\": \"INSTALLER@INSTALL\", \"libraryFolder\": \"" + library.Replace("\\", "\\\\") + "\" }\n");

        var locator = new GameLocator(appData: appData, programFiles: Path.Combine(tmp.Path, "missing-pf"));
        var found = locator.Detect();
        Assert.Contains(found, c => c.Name == "LIVE");
    }

    [Fact]
    public void BrowseAcceptsAChannelFolderDirectly()
    {
        using var tmp = new TempDir();
        var live = Path.Combine(tmp.Path, "LIVE");
        Directory.CreateDirectory(Path.Combine(live, "Bin64"));
        var locator = new GameLocator();
        var found = locator.ChannelsFromRoot(live);
        Assert.Single(found);
        Assert.Equal("LIVE", found[0].Name);
    }
}

internal sealed class TempDir : IDisposable
{
    public string Path { get; } = System.IO.Path.Combine(System.IO.Path.GetTempPath(), "scip-" + Guid.NewGuid().ToString("N"));

    public TempDir() => Directory.CreateDirectory(Path);

    public void Dispose()
    {
        try { Directory.Delete(Path, recursive: true); } catch { /* best effort */ }
    }
}
