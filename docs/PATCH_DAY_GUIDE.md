# Patch day guide

This guide is for RedLock (or anyone maintaining **Star Citizen Info Pack**) after Cloud Imperium ships a new Star Citizen patch.

The pack builder starts from the game's own English text, then applies the rule files in `pack/rules/`. After a patch, that English text can change. Some keys get renamed. Some items get new stats. Your job is:

1. Get the new vanilla `global.ini`
2. Update the rule JSON (and DataCore lookups when numbers or keys changed)
3. Build the pack
4. Read the diff report
5. Push a `v*` tag so GitHub Actions publishes the release

Players then open the installer and click **Install / Update**.

You do **not** need to rebuild the Windows installer unless the installer code itself changed. The installer always downloads the latest pack ZIP from GitHub Releases.

## Before you start

Install these once:

- [Python 3.12+](https://www.python.org/downloads/) (the builder uses only the Python standard library)
- [Git](https://git-scm.com/)
- A GitHub account that can push to [RedLock-Code/star-citizen-info-pack](https://github.com/RedLock-Code/star-citizen-info-pack)
- [unp4k](https://github.com/dolkensp/unp4k/releases) — the community tool that opens Star Citizen's `Data.p4k`

On Windows, download the unp4k zip, right-click it, choose **Properties**, tick **Unblock** if it is there, then extract it.

Work from a clone of this repo:

```bash
git clone https://github.com/RedLock-Code/star-citizen-info-pack.git
cd star-citizen-info-pack
```

Close Star Citizen before you copy files out of the game folder.

## Step 1 — Extract `global.ini` from `Data.p4k`

Star Citizen does not leave a loose `global.ini` in the install folder for normal play. The live English text sits inside `Data.p4k`:

```text
StarCitizen\LIVE\Data.p4k
  └── Data\Localization\english\global.ini
```

A typical LIVE path is:

```text
C:\Program Files\Roberts Space Industries\StarCitizen\LIVE\Data.p4k
```

If you installed the game on another drive, use that `LIVE` (or `PTU`) folder instead.

### Easy way: unp4k.gui

1. Open `unp4k.gui.exe`.
2. Open your `Data.p4k`.
3. Browse to `Data / Localization / english / global.ini`.
4. Extract that file to a folder you control, for example `Desktop\sc-patch`.

### Command line way

In a terminal, from the unp4k folder:

```bat
unp4k.exe "C:\Program Files\Roberts Space Industries\StarCitizen\LIVE\Data.p4k" global.ini
```

That writes the matching files under a `Data` folder next to where you ran the command. The file you want is:

```text
Data\Localization\english\global.ini
```

Use the **vanilla** file from `Data.p4k`. Do not use a `global.ini` that already has this pack (or any other language pack) installed. If the pack is currently installed, uninstall it first, or extract from `Data.p4k` anyway — the archive still holds the game's own text.

## Step 2 — Copy the file into the repo

Create the drop-in folder if it is missing, then copy the extracted file to this exact path:

```text
pack/base/global.ini
```

On Windows PowerShell, from the repo root:

```powershell
New-Item -ItemType Directory -Force -Path pack\base | Out-Null
Copy-Item "$env:USERPROFILE\Desktop\sc-patch\global.ini" pack\base\global.ini
```

`pack/base/global.ini` is gitignored on purpose. The real game dump stays on your machine unless you choose to include it for a release (see Step 8).

Find the Star Citizen build id if you can. It often looks like `sc-alpha-4.x.x_live_########` and appears in the launcher, `Game.log`, or patch notes. You will pass it to the builder as `--sc-build`. If you do not have it yet, use a short label such as `live-2026-12-23`.

## Step 3 — Update rules and DataCore lookups

The builder does **not** read DataCore by itself. The source of truth is the JSON in `pack/rules/`. After a patch, compare the new game data with those files and edit the JSON.

Read [STYLE_AND_RULES.md](STYLE_AND_RULES.md) for every field. The short version:

| If this changed in the patch | Edit this file |
| --- | --- |
| Contract titles, blueprint pools, reputation, haul routes, chain steps, Pyro / CrimeStat flags | `pack/rules/contracts.json` |
| Shield / power / cooler / quantum names or stats | `pack/rules/components.json` |
| Weapon DPS, damage type, velocity | `pack/rules/weapons.json` |
| Missile seekers | `pack/rules/missiles.json` |
| Magazines, armor, backpacks, illegal goods, MultiTool names | `pack/rules/fps.json` |
| Ore names, mining HUD labels, laser / module / gadget modifiers, Where to Mine locations | `pack/rules/mining.json` and `pack/rules/journal.json` |
| Food, drink, medpen effects | `pack/rules/consumables.json` |
| Journal cheat-sheet text | `pack/rules/journal.json` |
| Color tags | `pack/rules/style.json` |
| Keys that must never change (ship names) | `pack/rules/protect.json` |

### How to look up keys in the new `global.ini`

Open `pack/base/global.ini` in a text editor that can handle a large UTF-8 file (VS Code or Notepad++). Search for the item or contract name. Each line looks like:

```text
item_NameSHLD_GODI_S01_FR66=FR-66
BHG_Bounty_HRT_title=HRT Bounty: ~mission(TargetName)
```

The part **before** `=` is the key. That key is what the rule files use (`key`, `descKey`, `titleKeys`, `descKeys`).

If a search finds nothing, the key probably changed. Search by the display name, copy the new key into the matching rule file, and keep any `~mission(...)` tokens exactly as they appear. The builder refuses to drop those tokens.

### How to look up stats in DataCore

Item stats, blueprint pools, and contract details live in the game database (DataCore), not only in `global.ini`.

1. Extract the database from `Data.p4k` with unp4k:

```bat
unp4k.exe "C:\Program Files\Roberts Space Industries\StarCitizen\LIVE\Data.p4k" *.dcb
```

2. Convert it to readable XML with unforge from the same unp4k suite. Current builds usually ship `Data\Game2.dcb` (older builds used `Game.dcb`):

```bat
unforge.cli.exe Data\Game2.dcb
```

This can take a long time and writes a lot of XML under `Data\libs\foundry\records\`.

3. Search that XML (or browse `Game2.dcb` in `unp4k.gui`) for the item, contract, or blueprint you care about.
4. Copy the new numbers into the matching `pack/rules/*.json` file. Use the same units the pack already shows in-game, for example `"hp": "4,200"` or `"dps": 612`.

You can also use `unp4k.gui` and open `Game2.dcb` directly. Records appear as XML, which is enough for looking up one shield or one bounty.

Only change what the patch actually changed. Leave unrelated entries alone.

### Journal keys on a live dump

`journal.json` writes into the `titleKey` and `bodyKey` values listed there. The sample fixture includes placeholder keys such as `InfoPack_Journal_Ore_Title`. A real Star Citizen `global.ini` only updates keys that already exist. If the diff report lists those journal keys as missing, point `titleKey` / `bodyKey` at real journal localization keys from the new `global.ini`, or add a later builder change that can insert new keys. Until those keys exist in the base file, the Where to Mine page will not appear in the live game.

## Step 4 — Run the builder

From the repo root:

```bash
python pack/build_pack.py --sc-build sc-alpha-x.y.z_live_########
```

If `pack/base/global.ini` exists, the builder uses it automatically. You can also point at a file yourself:

```bash
python pack/build_pack.py --base pack/base/global.ini --sc-build sc-alpha-x.y.z_live_########
```

To try the builder without a live dump:

```bash
python pack/build_pack.py --base pack/fixtures/global.sample.ini --sc-build sample
```

On Windows, `python` may be `py -3` instead.

A successful build prints the output paths and a count for each module. Files land in `dist/`:

| File | What it is |
| --- | --- |
| `dist/data/Localization/english/global.ini` | The patched in-game text |
| `dist/StarCitizenInfoPack-<version>.zip` | The pack players download |
| `dist/manifest.json` | Version, hashes, and What's new |
| `dist/diff-report.txt` | Every changed string, plus missing keys |
| `dist/release-notes.md` | Release notes GitHub will publish |
| `dist/user.cfg` | The small language helper file |

If you still have the previous release's `manifest.json`, you can pass it so What's new can compare blueprint lists:

```bash
python pack/build_pack.py --sc-build sc-alpha-x.y.z_live_######## --previous path\to\old\manifest.json
```

## Step 5 — Check the diff report

Open `dist/diff-report.txt`. Read it from top to bottom.

1. **Changed keys** — skim a few contracts, a shield, a weapon, and a medpen. Confirm titles, badges, and stat strips look right.
2. **Official vs unofficial titles** — official names should be wrapped in `<EM4>...</EM4>`. Unofficial names should be wrapped in `<EM2>...</EM2>`. Chain tags such as `[Chain 2/5]` stay outside the color wrap.
3. **Mission tokens** — any `~mission(...)` text from the original line must still be there.
4. **Ship names** — search the report for `vehicle_Name`. Those lines must not change. The builder also stops with an error if a protected ship name was edited.
5. **Missing rule keys** — this number should be `0` for a live dump, or you should understand every leftover. A missing key means the rule file points at a line that is not in the new `global.ini`. Fix the key, or remove the stale entry.

Also open `dist/manifest.json` and read `whatsNew`. That is the text the Windows installer shows in **What's new in this patch**.

Spot-check the built file:

```text
dist/data/Localization/english/global.ini
```

Look at one official bounty title, one unofficial title, one component description, and the journal Where to Mine page.

## Step 6 — Run the tests

```bash
PYTHONPATH=pack python -m unittest discover -s pack/tests -v
dotnet test installer/tests/StarCitizenInfoPack.Core.Tests/StarCitizenInfoPack.Core.Tests.csproj
```

The pack tests use the sample fixture, not your live dump. They still catch broken markup, lost mission tokens, and ship-name edits. If a test fails, fix that before you tag a release.

## Step 7 — Bump the version and commit

Open `pack/VERSION` and raise the number, for example `0.1.0` → `0.1.1`. Use the same number you will put in the git tag, without the `v`.

Commit the rule updates, version bump, and any doc fixes:

```bash
git add pack/VERSION pack/rules docs README.md
git commit -m "Update pack for Star Citizen patch <build id>"
git push origin main
```

Do not commit `dist/`. Do not commit a player's installed `global.ini`.

## Step 8 — Push a `v*` tag to publish the release

GitHub Actions publishes a release when you push a tag that starts with `v`:

```bash
git tag v0.1.1
git push origin v0.1.1
```

The [Release workflow](../.github/workflows/release.yml) then:

1. Runs the pack tests
2. Builds the pack
3. Runs the installer tests
4. Publishes `StarCitizenInfoPack-Installer.exe`
5. Creates a GitHub Release with:
   - `StarCitizenInfoPack-<version>.zip`
   - `manifest.json`
   - `StarCitizenInfoPack-Installer.exe`

Watch the run on the repo's **Actions** tab. When it is green, open **Releases** and confirm those three files are attached.

### Important: the live `global.ini` and GitHub Actions

`pack/base/global.ini` is listed in `.gitignore`, so a normal commit does **not** upload the live dump. The release workflow looks for that file on the tagged commit. If it is missing, the workflow currently builds from the **sample fixture**. That sample is only for tests. Players need a pack built from the real patch file.

For a real player release, include the extracted vanilla file in the tagged commit:

```bash
git add -f pack/base/global.ini
git commit -m "Add vanilla global.ini for <build id>"
git push origin main
git tag v0.1.1
git push origin v0.1.1
```

After the release is published, you can remove the dump from git again if you do not want the full localization file to stay in the repo history. The release ZIP already contains the patched `global.ini` players need.

Installed copies pick up the new pack from `RedLock-Code/star-citizen-info-pack` the next time the player opens the installer.

## Step 9 — Smoke-check as a player

1. Download the new `StarCitizenInfoPack-Installer.exe` from the release page (or reuse the one you already have).
2. Click **Install / Update**.
3. Launch Star Citizen.
4. Open a contract, a shop item, and the journal.
5. If something looks wrong, fix the rules, bump the patch version again (`0.1.2`), and publish a new tag. Do not reuse an old tag.

## If something goes wrong

| Problem | What to do |
| --- | --- |
| `Base global.ini not found` | Copy the extracted file to `pack/base/global.ini`, or pass `--base`. |
| Builder stops on protected keys | A rule edited a ship name. Remove that edit. Ship names stay vanilla. |
| Builder stops on mission tokens | A title rewrite dropped `~mission(...)`. Keep those tokens in the new title. |
| Diff report lists missing keys | The patch renamed or removed those lines. Search the new `global.ini` and update the rule file. |
| GitHub Release has sample-looking text | The tag was built without `pack/base/global.ini`. Add the real file and publish a new version tag. |
| Installer cannot find the game | Click **Browse** and pick the `LIVE` or `PTU` folder that contains `Data.p4k`. |
| Extra text disappeared after a game patch | The game replaced `global.ini`. Build a new pack for that patch, publish it, then **Install / Update**. |
| JSON will not load | Rule files allow `//` comments on their own lines. Trailing commas are not allowed. |

## Checklist

- [ ] Extracted vanilla `global.ini` from the new patch `Data.p4k`
- [ ] Copied it to `pack/base/global.ini`
- [ ] Updated rule JSON / DataCore lookups for changed keys and stats
- [ ] Ran `python pack/build_pack.py --sc-build <build id>`
- [ ] Read `dist/diff-report.txt` (changes, tokens, ship names, missing keys)
- [ ] Pack tests and installer tests passed
- [ ] Bumped `pack/VERSION`
- [ ] Included the live base file in the tagged commit (`git add -f pack/base/global.ini`)
- [ ] Pushed `vX.Y.Z`
- [ ] GitHub Release has the ZIP, `manifest.json`, and installer
- [ ] Installed the new pack and checked the game
