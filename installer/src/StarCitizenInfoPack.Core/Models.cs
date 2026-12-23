using System.Text.Json.Serialization;

namespace StarCitizenInfoPack.Core;

public sealed class DetectedChannel
{
    public required string Name { get; init; }
    public required string Path { get; init; }
    public string DisplayName => $"{Name}  —  {Path}";
}

public sealed class UserCfgState
{
    public bool CreatedFile { get; set; }
    public bool AppendedLanguage { get; set; }
    public bool AlreadyHadEnglish { get; set; }
}

public sealed class InstallMarker
{
    public string Pack { get; set; } = AppConfig.ProductName;
    public string Version { get; set; } = "";
    public string Channel { get; set; } = "";
    public string InstalledAt { get; set; } = "";
    public bool UserCfgCreated { get; set; }
    public bool UserCfgAppendedLanguage { get; set; }
    public string? PreviousGlobalIniBackup { get; set; }
}

public sealed class PackManifest
{
    public string Pack { get; set; } = "";
    public string Version { get; set; } = "";
    public string ScBuild { get; set; } = "";
    public Dictionary<string, string> Sha256 { get; set; } = new(StringComparer.OrdinalIgnoreCase);
    public WhatsNew? WhatsNew { get; set; }
}

public sealed class WhatsNew
{
    public string Summary { get; set; } = "";
    public List<string> Lines { get; set; } = new();
}

public sealed class GitHubRelease
{
    [JsonPropertyName("tag_name")]
    public string TagName { get; set; } = "";

    [JsonPropertyName("name")]
    public string Name { get; set; } = "";

    [JsonPropertyName("body")]
    public string Body { get; set; } = "";

    [JsonPropertyName("assets")]
    public List<GitHubAsset> Assets { get; set; } = new();
}

public sealed class GitHubAsset
{
    [JsonPropertyName("name")]
    public string Name { get; set; } = "";

    [JsonPropertyName("browser_download_url")]
    public string DownloadUrl { get; set; } = "";
}

public sealed class ReleaseInfo
{
    public required string Version { get; init; }
    public required string TagName { get; init; }
    public string? ZipUrl { get; init; }
    public string? ManifestUrl { get; init; }
    public string? Notes { get; init; }
    public PackManifest? Manifest { get; init; }
}

public sealed class InstallResult
{
    public bool Success { get; init; }
    public string Message { get; init; } = "";
}
