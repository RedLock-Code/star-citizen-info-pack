using System.Net.Http.Headers;
using System.Text.Json;

namespace StarCitizenInfoPack.Core;

public sealed class GitHubReleaseClient
{
    private readonly HttpClient _http;
    private readonly string _latestUrl;

    public GitHubReleaseClient(HttpClient? http = null, string? latestUrl = null)
    {
        _http = http ?? new HttpClient();
        _latestUrl = latestUrl ?? AppConfig.LatestReleaseUrl;
        if (!_http.DefaultRequestHeaders.UserAgent.Any())
        {
            _http.DefaultRequestHeaders.UserAgent.Add(new ProductInfoHeaderValue(AppConfig.UserAgent, "1.0"));
        }

        if (!_http.DefaultRequestHeaders.Accept.Any())
        {
            _http.DefaultRequestHeaders.Accept.Add(new MediaTypeWithQualityHeaderValue("application/vnd.github+json"));
        }
    }

    public async Task<ReleaseInfo> GetLatestAsync(CancellationToken cancellationToken = default)
    {
        using var response = await _http.GetAsync(_latestUrl, cancellationToken).ConfigureAwait(false);
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync(cancellationToken).ConfigureAwait(false);
        var release = ParseRelease(json);

        PackManifest? manifest = null;
        if (!string.IsNullOrWhiteSpace(release.ManifestUrl))
        {
            var manifestJson = await _http.GetStringAsync(release.ManifestUrl, cancellationToken).ConfigureAwait(false);
            manifest = ManifestVerifier.Parse(manifestJson);
        }

        return new ReleaseInfo
        {
            Version = Versioning.Normalize(manifest?.Version ?? release.TagName),
            TagName = release.TagName,
            ZipUrl = release.ZipUrl,
            ManifestUrl = release.ManifestUrl,
            Notes = release.Notes,
            Manifest = manifest,
        };
    }

    public static ReleaseInfo ParseRelease(string json)
    {
        var options = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };
        var release = JsonSerializer.Deserialize<GitHubRelease>(json, options)
            ?? throw new InvalidOperationException("GitHub did not return a usable release.");

        var zip = release.Assets.FirstOrDefault(a =>
            a.Name.EndsWith(".zip", StringComparison.OrdinalIgnoreCase)
            && a.Name.Contains("StarCitizenInfoPack", StringComparison.OrdinalIgnoreCase))
            ?? release.Assets.FirstOrDefault(a => a.Name.EndsWith(".zip", StringComparison.OrdinalIgnoreCase));

        var manifest = release.Assets.FirstOrDefault(a =>
            a.Name.Equals("manifest.json", StringComparison.OrdinalIgnoreCase));

        return new ReleaseInfo
        {
            Version = Versioning.Normalize(release.TagName),
            TagName = release.TagName,
            ZipUrl = zip?.DownloadUrl,
            ManifestUrl = manifest?.DownloadUrl,
            Notes = release.Body,
        };
    }

    public async Task DownloadFileAsync(string url, string destination, CancellationToken cancellationToken = default)
    {
        using var response = await _http.GetAsync(url, cancellationToken).ConfigureAwait(false);
        response.EnsureSuccessStatusCode();
        Directory.CreateDirectory(Path.GetDirectoryName(destination)!);
        await using var input = await response.Content.ReadAsStreamAsync(cancellationToken).ConfigureAwait(false);
        await using var output = File.Create(destination);
        await input.CopyToAsync(output, cancellationToken).ConfigureAwait(false);
    }
}
