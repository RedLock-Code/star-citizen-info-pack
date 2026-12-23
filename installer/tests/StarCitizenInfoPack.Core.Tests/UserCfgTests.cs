using Xunit;
using StarCitizenInfoPack.Core;

namespace StarCitizenInfoPack.Core.Tests;

public class UserCfgTests
{
    [Fact]
    public void CreatesUserCfgWhenMissing()
    {
        using var tmp = new TempDir();
        var state = UserCfg.EnsureEnglish(tmp.Path);
        Assert.True(state.CreatedFile);
        Assert.True(state.AppendedLanguage);
        Assert.Equal("g_language = english", File.ReadAllText(Path.Combine(tmp.Path, "user.cfg")).Trim());
    }

    [Fact]
    public void AppendsLanguageWithoutOverwritingExistingSettings()
    {
        using var tmp = new TempDir();
        var path = Path.Combine(tmp.Path, "user.cfg");
        File.WriteAllText(path, "r_MotionBlur = 0\n");
        var state = UserCfg.EnsureEnglish(tmp.Path);
        Assert.False(state.CreatedFile);
        Assert.True(state.AppendedLanguage);
        var text = File.ReadAllText(path);
        Assert.Contains("r_MotionBlur = 0", text);
        Assert.Contains("g_language = english", text);
    }

    [Fact]
    public void LeavesExistingUserCfgAloneWhenLanguageAlreadySet()
    {
        using var tmp = new TempDir();
        var path = Path.Combine(tmp.Path, "user.cfg");
        var original = "g_language = english\nr_Width = 1920\n";
        File.WriteAllText(path, original);
        var state = UserCfg.EnsureEnglish(tmp.Path);
        Assert.False(state.AppendedLanguage);
        Assert.True(state.AlreadyHadEnglish);
        Assert.Equal(original, File.ReadAllText(path));
    }

    [Fact]
    public void UninstallRemovesOnlyTheLineTheInstallerAdded()
    {
        using var tmp = new TempDir();
        var path = Path.Combine(tmp.Path, "user.cfg");
        File.WriteAllText(path, "r_MotionBlur = 0\n");
        UserCfg.EnsureEnglish(tmp.Path);
        UserCfg.Revert(tmp.Path, new InstallMarker { UserCfgAppendedLanguage = true });
        var text = File.ReadAllText(path);
        Assert.Contains("r_MotionBlur = 0", text);
        Assert.DoesNotContain("g_language", text);
    }

    [Fact]
    public void UninstallDeletesUserCfgOnlyWhenInstallerCreatedIt()
    {
        using var tmp = new TempDir();
        UserCfg.EnsureEnglish(tmp.Path);
        UserCfg.Revert(tmp.Path, new InstallMarker { UserCfgCreated = true, UserCfgAppendedLanguage = true });
        Assert.False(File.Exists(Path.Combine(tmp.Path, "user.cfg")));
    }
}
