namespace StarCitizenInfoPack.Core;

public static class Versioning
{
    public static string Normalize(string? version)
    {
        if (string.IsNullOrWhiteSpace(version))
        {
            return "0.0.0";
        }

        var trimmed = version.Trim();
        if (trimmed.StartsWith("v", StringComparison.OrdinalIgnoreCase))
        {
            trimmed = trimmed[1..];
        }

        var cut = trimmed.Split('-', '+')[0];
        return string.IsNullOrWhiteSpace(cut) ? "0.0.0" : cut;
    }

    public static int Compare(string? left, string? right)
    {
        var a = Parse(Normalize(left));
        var b = Parse(Normalize(right));
        var len = Math.Max(a.Length, b.Length);
        for (var i = 0; i < len; i++)
        {
            var av = i < a.Length ? a[i] : 0;
            var bv = i < b.Length ? b[i] : 0;
            if (av != bv)
            {
                return av.CompareTo(bv);
            }
        }

        return 0;
    }

    public static bool IsNewer(string? latest, string? installed) =>
        Compare(latest, installed) > 0;

    private static int[] Parse(string version)
    {
        return version
            .Split('.', StringSplitOptions.RemoveEmptyEntries)
            .Select(part => int.TryParse(part, out var n) ? n : 0)
            .ToArray();
    }
}
