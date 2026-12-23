using System.Security.Cryptography;
using System.Text.Json;

namespace StarCitizenInfoPack.Core;

public static class ManifestVerifier
{
    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        PropertyNameCaseInsensitive = true,
    };

    public static PackManifest Parse(string json) =>
        JsonSerializer.Deserialize<PackManifest>(json, JsonOptions)
        ?? throw new InvalidOperationException("The update information could not be read.");

    public static string Sha256File(string path)
    {
        using var stream = File.OpenRead(path);
        var hash = SHA256.HashData(stream);
        return Convert.ToHexString(hash).ToLowerInvariant();
    }

    public static string Sha256Bytes(byte[] data) =>
        Convert.ToHexString(SHA256.HashData(data)).ToLowerInvariant();

    public static void VerifyFile(string path, PackManifest manifest, string manifestKey)
    {
        if (!manifest.Sha256.TryGetValue(manifestKey, out var expected) || string.IsNullOrWhiteSpace(expected))
        {
            return;
        }

        var actual = Sha256File(path);
        if (!actual.Equals(expected, StringComparison.OrdinalIgnoreCase))
        {
            throw new InvalidOperationException(
                "The downloaded pack did not match the published checksum. Please try again.");
        }
    }
}
