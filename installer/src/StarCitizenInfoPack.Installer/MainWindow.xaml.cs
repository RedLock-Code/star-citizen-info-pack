using System.IO;
using System.Windows;
using Microsoft.Win32;
using StarCitizenInfoPack.Core;

namespace StarCitizenInfoPack.Installer;

public partial class MainWindow : Window
{
    private readonly GameLocator _locator = new();
    private readonly GitHubReleaseClient _github = new();
    private readonly PackInstaller _installer = new();
    private ReleaseInfo? _latest;
    private bool _busy;

    public MainWindow()
    {
        InitializeComponent();
        Loaded += async (_, _) => await RefreshAsync();
        ChannelBox.SelectionChanged += (_, _) => UpdateSelectedChannel();
    }

    private async Task RefreshAsync()
    {
        try
        {
            var channels = _locator.Detect();
            ChannelBox.ItemsSource = channels;
            if (channels.Count > 0)
            {
                ChannelBox.SelectedIndex = 0;
                StatusText.Text = "Star Citizen found. You can install with one click.";
            }
            else
            {
                StatusText.Text = "Star Citizen was not found automatically. Use Browse and pick your LIVE or PTU folder.";
            }

            _latest = await _github.GetLatestAsync();
            ShowWhatsNew(_latest);
            UpdateSelectedChannel();
        }
        catch (Exception)
        {
            WhatsNewText.Text = "Could not check for updates right now. You can still try again in a moment.";
            StatusText.Text = "The latest pack could not be reached. Check your internet connection.";
        }
    }

    private void ShowWhatsNew(ReleaseInfo release)
    {
        var lines = release.Manifest?.WhatsNew?.Lines;
        if (lines != null && lines.Count > 0)
        {
            var summary = release.Manifest?.WhatsNew?.Summary;
            WhatsNewText.Text = string.IsNullOrWhiteSpace(summary)
                ? string.Join(Environment.NewLine, lines.Select(l => "• " + l))
                : summary + Environment.NewLine + Environment.NewLine
                  + string.Join(Environment.NewLine, lines.Select(l => "• " + l));
            return;
        }

        WhatsNewText.Text = string.IsNullOrWhiteSpace(release.Notes)
            ? $"Latest pack: {release.Version}"
            : release.Notes;
    }

    private DetectedChannel? SelectedChannel => ChannelBox.SelectedItem as DetectedChannel;

    private void UpdateSelectedChannel()
    {
        var channel = SelectedChannel;
        if (channel == null)
        {
            InstallPathText.Text = "No folder selected.";
            VersionText.Text = "";
            return;
        }

        InstallPathText.Text = channel.Path;
        var installed = _installer.InstalledVersion(channel.Path);
        var latest = _latest?.Version;
        if (string.IsNullOrWhiteSpace(installed))
        {
            VersionText.Text = latest == null
                ? "This pack is not installed yet."
                : $"Not installed yet. Latest pack: {latest}";
        }
        else if (latest != null && Versioning.IsNewer(latest, installed))
        {
            VersionText.Text = $"Installed {installed}. Update available: {latest}";
        }
        else
        {
            VersionText.Text = $"Installed {installed}. You are up to date.";
        }
    }

    private void BrowseButton_Click(object sender, RoutedEventArgs e)
    {
        var dialog = new OpenFolderDialog
        {
            Title = "Choose your Star Citizen LIVE or PTU folder",
        };
        if (dialog.ShowDialog() != true)
        {
            return;
        }

        var channels = _locator.ChannelsFromRoot(dialog.FolderName);
        if (channels.Count == 0)
        {
            StatusText.Text = "That folder does not look like a Star Citizen install. Pick LIVE, PTU, or the StarCitizen folder.";
            return;
        }

        ChannelBox.ItemsSource = channels;
        ChannelBox.SelectedIndex = 0;
        StatusText.Text = "Folder selected.";
        UpdateSelectedChannel();
    }

    private async void InstallButton_Click(object sender, RoutedEventArgs e)
    {
        if (_busy)
        {
            return;
        }

        var channel = SelectedChannel;
        if (channel == null)
        {
            StatusText.Text = "Choose your Star Citizen folder first.";
            return;
        }

        _busy = true;
        InstallButton.IsEnabled = false;
        try
        {
            StatusText.Text = "Downloading the latest pack...";
            _latest ??= await _github.GetLatestAsync();
            if (string.IsNullOrWhiteSpace(_latest.ZipUrl))
            {
                StatusText.Text = "The latest pack is missing its download. Please try again later.";
                return;
            }

            var tempDir = Path.Combine(Path.GetTempPath(), "StarCitizenInfoPack");
            Directory.CreateDirectory(tempDir);
            var zipPath = Path.Combine(tempDir, "StarCitizenInfoPack.zip");
            await _github.DownloadFileAsync(_latest.ZipUrl, zipPath);
            StatusText.Text = "Installing...";
            var result = await _installer.InstallFromZipAsync(
                channel.Path,
                zipPath,
                _latest.Version,
                _latest.Manifest);
            StatusText.Text = result.Message;
            UpdateSelectedChannel();
        }
        catch (Exception)
        {
            StatusText.Text = "Install did not finish. Close Star Citizen if it is running, then try again.";
        }
        finally
        {
            _busy = false;
            InstallButton.IsEnabled = true;
        }
    }

    private void UninstallButton_Click(object sender, RoutedEventArgs e)
    {
        var channel = SelectedChannel;
        if (channel == null)
        {
            StatusText.Text = "Choose your Star Citizen folder first.";
            return;
        }

        var result = _installer.Uninstall(channel.Path);
        StatusText.Text = result.Message;
        UpdateSelectedChannel();
    }
}
