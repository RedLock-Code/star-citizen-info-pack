using System.Text;

namespace StarCitizenInfoPack.Core;

public static class UserCfg
{
    public static UserCfgState EnsureEnglish(string channelPath)
    {
        var path = Path.Combine(channelPath, "user.cfg");
        var state = new UserCfgState();

        if (!File.Exists(path))
        {
            File.WriteAllText(path, AppConfig.LanguageLine + Environment.NewLine, new UTF8Encoding(false));
            state.CreatedFile = true;
            state.AppendedLanguage = true;
            return state;
        }

        var original = File.ReadAllText(path);
        if (HasLanguageLine(original))
        {
            state.AlreadyHadEnglish = LanguageIsEnglish(original);
            return state;
        }

        var newline = original.Contains("\r\n") ? "\r\n" : "\n";
        var prefix = original.Length == 0 || original.EndsWith("\n") || original.EndsWith("\r")
            ? original
            : original + newline;
        File.WriteAllText(path, prefix + AppConfig.LanguageLine + newline, new UTF8Encoding(false));
        state.AppendedLanguage = true;
        return state;
    }

    public static void Revert(string channelPath, InstallMarker marker)
    {
        var path = Path.Combine(channelPath, "user.cfg");
        if (!File.Exists(path))
        {
            return;
        }

        if (marker.UserCfgCreated)
        {
            var text = File.ReadAllText(path);
            if (IsOnlyOurLanguageFile(text))
            {
                File.Delete(path);
            }
            else if (marker.UserCfgAppendedLanguage)
            {
                RemoveAppendedLanguageLine(path);
            }

            return;
        }

        if (marker.UserCfgAppendedLanguage)
        {
            RemoveAppendedLanguageLine(path);
        }
    }

    public static bool HasLanguageLine(string text)
    {
        foreach (var raw in SplitLines(text))
        {
            if (TryParseLanguage(raw, out _))
            {
                return true;
            }
        }

        return false;
    }

    public static bool LanguageIsEnglish(string text)
    {
        foreach (var raw in SplitLines(text))
        {
            if (TryParseLanguage(raw, out var value))
            {
                return value.Equals("english", StringComparison.OrdinalIgnoreCase);
            }
        }

        return false;
    }

    private static void RemoveAppendedLanguageLine(string path)
    {
        var text = File.ReadAllText(path);
        var newline = text.Contains("\r\n") ? "\r\n" : "\n";
        var lines = SplitLines(text).ToList();
        for (var i = lines.Count - 1; i >= 0; i--)
        {
            if (IsExactLanguageLine(lines[i]))
            {
                lines.RemoveAt(i);
                break;
            }
        }

        var rebuilt = string.Join(newline, lines);
        if (text.EndsWith("\n") || text.EndsWith("\r"))
        {
            rebuilt += newline;
        }

        if (string.IsNullOrWhiteSpace(rebuilt))
        {
            File.Delete(path);
            return;
        }

        File.WriteAllText(path, rebuilt, new UTF8Encoding(false));
    }

    private static bool IsOnlyOurLanguageFile(string text)
    {
        var lines = SplitLines(text).Where(l => !string.IsNullOrWhiteSpace(l)).ToList();
        return lines.Count == 1 && IsExactLanguageLine(lines[0]);
    }

    private static bool IsExactLanguageLine(string line) =>
        TryParseLanguage(line, out var value)
        && value.Equals("english", StringComparison.OrdinalIgnoreCase);

    private static bool TryParseLanguage(string line, out string value)
    {
        value = "";
        var trimmed = line.Trim();
        if (trimmed.StartsWith(";") || trimmed.StartsWith("#") || trimmed.StartsWith("--"))
        {
            return false;
        }

        var idx = trimmed.IndexOf('=');
        if (idx <= 0)
        {
            return false;
        }

        var key = trimmed[..idx].Trim();
        if (!key.Equals("g_language", StringComparison.OrdinalIgnoreCase))
        {
            return false;
        }

        value = trimmed[(idx + 1)..].Trim().Trim('"');
        return true;
    }

    private static IEnumerable<string> SplitLines(string text) =>
        text.Replace("\r\n", "\n").Replace('\r', '\n').Split('\n');
}
