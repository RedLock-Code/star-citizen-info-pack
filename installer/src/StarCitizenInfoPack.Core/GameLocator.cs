using System.Runtime.InteropServices;
using System.Text.RegularExpressions;

namespace StarCitizenInfoPack.Core;

public sealed class GameLocator
{
    public static readonly string[] Channels = { "LIVE", "PTU", "HOTFIX", "EPTU", "TECH-PREVIEW" };

    private readonly IReadOnlyList<string> _extraRoots;
    private readonly string? _appData;
    private readonly string? _programFiles;
    private readonly string? _programFilesX86;

    public GameLocator(
        IEnumerable<string>? extraRoots = null,
        string? appData = null,
        string? programFiles = null,
        string? programFilesX86 = null)
    {
        _extraRoots = extraRoots?.Where(p => !string.IsNullOrWhiteSpace(p)).ToList()
            ?? new List<string>();
        _appData = appData;
        _programFiles = programFiles;
        _programFilesX86 = programFilesX86;
    }

    public IReadOnlyList<DetectedChannel> Detect()
    {
        var found = new Dictionary<string, DetectedChannel>(StringComparer.OrdinalIgnoreCase);
        foreach (var root in CandidateStarCitizenRoots())
        {
            foreach (var channel in ChannelsFromRoot(root))
            {
                found[channel.Path] = channel;
            }
        }

        return found.Values
            .OrderBy(c => Array.IndexOf(Channels, c.Name.ToUpperInvariant()) is var i && i >= 0 ? i : 99)
            .ThenBy(c => c.Path, StringComparer.OrdinalIgnoreCase)
            .ToList();
    }

    public IReadOnlyList<DetectedChannel> ChannelsFromRoot(string root)
    {
        var results = new List<DetectedChannel>();
        if (string.IsNullOrWhiteSpace(root) || !Directory.Exists(root))
        {
            return results;
        }

        var folderName = Path.GetFileName(root.TrimEnd(Path.DirectorySeparatorChar, Path.AltDirectorySeparatorChar));
        if (IsChannelName(folderName) && LooksLikeChannel(root))
        {
            results.Add(new DetectedChannel { Name = folderName.ToUpperInvariant(), Path = Path.GetFullPath(root) });
            return results;
        }

        foreach (var channel in Channels)
        {
            var path = Path.Combine(root, channel);
            if (Directory.Exists(path) && LooksLikeChannel(path))
            {
                results.Add(new DetectedChannel { Name = channel, Path = Path.GetFullPath(path) });
            }
        }

        var nested = Path.Combine(root, "StarCitizen");
        if (Directory.Exists(nested) && !string.Equals(Path.GetFullPath(nested), Path.GetFullPath(root), StringComparison.OrdinalIgnoreCase))
        {
            results.AddRange(ChannelsFromRoot(nested));
        }

        return results;
    }

    public static bool LooksLikeChannel(string path)
    {
        if (!Directory.Exists(path))
        {
            return false;
        }

        return File.Exists(Path.Combine(path, "Data.p4k"))
            || Directory.Exists(Path.Combine(path, "Bin64"))
            || File.Exists(Path.Combine(path, "StarCitizen.exe"))
            || File.Exists(Path.Combine(path, "StarCitizen_Launcher.exe"))
            || Directory.Exists(Path.Combine(path, "USER"));
    }

    public static bool IsChannelName(string? name) =>
        !string.IsNullOrWhiteSpace(name)
        && Channels.Any(c => c.Equals(name, StringComparison.OrdinalIgnoreCase));

    private IEnumerable<string> CandidateStarCitizenRoots()
    {
        var roots = new List<string>();
        roots.AddRange(_extraRoots);

        foreach (var library in ReadLauncherLibraryFolders())
        {
            roots.Add(library);
            roots.Add(Path.Combine(library, "StarCitizen"));
        }

        foreach (var programFiles in ProgramFilesCandidates())
        {
            roots.Add(Path.Combine(programFiles, "Roberts Space Industries", "StarCitizen"));
            roots.Add(Path.Combine(programFiles, "RSI", "StarCitizen"));
        }

        foreach (var registryPath in ReadRegistryInstallPaths())
        {
            roots.Add(registryPath);
        }

        return roots
            .Where(r => !string.IsNullOrWhiteSpace(r))
            .Select(r => r.Trim())
            .Distinct(StringComparer.OrdinalIgnoreCase);
    }

    private IEnumerable<string> ProgramFilesCandidates()
    {
        if (!string.IsNullOrWhiteSpace(_programFiles))
        {
            yield return _programFiles;
        }
        else
        {
            var pf = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);
            if (!string.IsNullOrWhiteSpace(pf))
            {
                yield return pf;
            }
        }

        if (!string.IsNullOrWhiteSpace(_programFilesX86))
        {
            yield return _programFilesX86;
        }
        else
        {
            var pf86 = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86);
            if (!string.IsNullOrWhiteSpace(pf86))
            {
                yield return pf86;
            }
        }
    }

    private IEnumerable<string> ReadLauncherLibraryFolders()
    {
        var appData = _appData ?? Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData);
        if (string.IsNullOrWhiteSpace(appData))
        {
            yield break;
        }

        var logPath = Path.Combine(appData, "rsilauncher", "logs", "log.log");
        if (!File.Exists(logPath))
        {
            yield break;
        }

        string text;
        try
        {
            text = File.ReadAllText(logPath);
        }
        catch
        {
            yield break;
        }

        var matches = Regex.Matches(text, "\"libraryFolder\"\\s*:\\s*\"([^\"]+)\"");
        string? last = null;
        foreach (Match match in matches)
        {
            var value = match.Groups[1].Value.Replace("\\\\", "\\").Trim();
            if (!string.IsNullOrWhiteSpace(value))
            {
                last = value;
            }
        }

        if (!string.IsNullOrWhiteSpace(last))
        {
            yield return last;
        }
    }

    private static IEnumerable<string> ReadRegistryInstallPaths()
    {
        if (!RuntimeInformation.IsOSPlatform(OSPlatform.Windows))
        {
            yield break;
        }

        foreach (var path in ReadRegistryInstallPathsWindows())
        {
            yield return path;
        }
    }

    [System.Runtime.Versioning.SupportedOSPlatform("windows")]
    private static IEnumerable<string> ReadRegistryInstallPathsWindows()
    {
        var keys = new[]
        {
            @"SOFTWARE\Roberts Space Industries\RSI Launcher",
            @"SOFTWARE\WOW6432Node\Roberts Space Industries\RSI Launcher",
        };

        foreach (var keyPath in keys)
        {
            string? value = null;
            try
            {
                using var key = Microsoft.Win32.Registry.LocalMachine.OpenSubKey(keyPath);
                value = key?.GetValue("InstallFolder") as string
                    ?? key?.GetValue("InstallPath") as string
                    ?? key?.GetValue("LibraryFolder") as string;
            }
            catch
            {
                // Registry access is best-effort.
            }

            if (!string.IsNullOrWhiteSpace(value))
            {
                yield return value;
            }
        }
    }
}
