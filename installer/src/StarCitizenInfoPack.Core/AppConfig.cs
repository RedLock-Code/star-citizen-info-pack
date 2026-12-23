namespace StarCitizenInfoPack.Core;

/// <summary>
/// Single place to rename the product or point the updater at another GitHub repo.
/// </summary>
public static class AppConfig
{
    public const string ProductName = "Star Citizen Info Pack";
    public const string GitHubOwner = "RedLock-Code";
    public const string GitHubRepo = "star-citizen-info-pack";
    public const string MarkerFileName = ".sc-info-pack-version.json";
    public const string LanguageLine = "g_language = english";
    public const string LocalizationRelativePath = "data/Localization/english/global.ini";
    public const string UserAgent = "StarCitizenInfoPack-Installer";

    public static string GitHubRepoSlug => $"{GitHubOwner}/{GitHubRepo}";
    public static string LatestReleaseUrl =>
        $"https://api.github.com/repos/{GitHubOwner}/{GitHubRepo}/releases/latest";
}
