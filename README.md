# Star Citizen Info Pack

**Star Citizen Info Pack** adds extra details *inside* Star Citizen. Contract titles, shop items, mining gear, food, medpens, and a few Mobiglas journal pages get short, useful notes. You still play the normal game. There is no second window, no overlay, and no ship renaming.

This is an **unofficial community localization**. It edits the game's own English text file (`global.ini`). It is not made by, endorsed by, or connected to Cloud Imperium Games or Roberts Space Industries.

Players install and update with one Windows app: **Star Citizen Info Pack**.

- Download: [latest GitHub Release](https://github.com/RedLock-Code/star-citizen-info-pack/releases/latest)
- Source: [RedLock-Code/star-citizen-info-pack](https://github.com/RedLock-Code/star-citizen-info-pack)

## Install in 3 steps (players)

You need Windows and Star Citizen installed. Close the game before you install or uninstall.

1. **Download** `StarCitizenInfoPack-Installer.exe` from the [latest release](https://github.com/RedLock-Code/star-citizen-info-pack/releases/latest).
2. **Run** the installer. It looks for Star Citizen (`LIVE`, and `PTU` / `HOTFIX` / `EPTU` if you have them) and **checks GitHub for the latest pack**. If it cannot find the game, click **Browse** and pick your `LIVE` or `PTU` folder.
3. **Click Install / Update**. When it finishes, launch Star Citizen. The extra details show up in contracts, shops, mining, and the journal.

Windows may warn that the app is from an unknown publisher, because the installer is not code-signed. Choose **More info**, then **Run anyway**, if you downloaded it from the official GitHub release above.

### Update later

Open the same installer again. It checks for a newer pack automatically. If one is ready, the window says **Update available**. Click **Install / Update**. The **What's new** box lists what changed.

### Uninstall in 1 click

Open the installer, pick the same Star Citizen folder, and click **Uninstall**. The extra text is removed and the game goes back to its normal wording.

The installer never overwrites an existing `user.cfg`. If needed, it only adds `g_language = english` so the pack can load. Uninstall undoes that change when the pack was the one that added it.

## What you see in-game

Star Citizen colors some text with its own tags. In these examples, `<EM4>` is the blue highlight and `<EM2>` is the red / warning highlight. You will see the colors in-game, not the tags themselves.

### Contracts

- **Official contracts** use a blue title: `<EM4>HRT Bounty: ~mission(TargetName)</EM4> <EM4>[500 Rep + BP]</EM4>`
- **Unofficial contracts** use a red title: `<EM2>Remove the Witness</EM2> [Chain 2/5] <EM2>[300 Rep]</EM2>`
- **Chain tags** stay plain and easy to read: `[Chain 2/5]` when the total is known, `[Chain #2]` when it is not
- **Reward badges**:
  - `[500 Rep + BP]` — reputation and a blueprint
  - `[50 Rep]` — reputation only
  - `[BP]` — blueprint only
  - `[BP*]` — shared contract text; a drop is possible, not guaranteed
- **Warnings** in red: `[Pyro]`, `[CS Risk]`, `[Unmonitored]`
- **Direct hauls** keep an underlined `<EM3>Direct</EM3>` label, then the route

### Ships, guns, and gear

- Component names get a short tag, for example `FR-66  S1 · Mil-A · FR-66`
- Component descriptions get a blue stat strip, for example `<EM4>HP 4,200 · Regen 420/s</EM4>`
- Weapons get size and type, for example `Omnisky XII Cannon  S4 · Laser`, plus `<EM4>DPS 612 · Laser · 1480 m/s</EM4>`
- Missiles show the seeker: `Arrow II  [EM]`, `Pioneer I  [IR]`, `Tempest III  [CS]`
- Mining lasers, modules, and gadgets get a blue strip, for example `<EM4>Power +12% · Instability -4% · Resistance -6%</EM4>`

### FPS, food, and medpens

- Magazines show the gun: `[P4-AR]`
- Armor and backpacks show weight and capacity: `[H · 180k]`
- Illegal goods get a `[!]` mark
- Food and drink show hunger and hydration, for example `<EM4>Hunger +18% · Hydration +4%</EM4>`
- Medpens show what they treat, for example `<EM4>Treats T1 injuries</EM4>`

### Mobiglas journal

The pack fills journal pages with cheat sheets, including an alphabetical **Where to Mine** list with rarity and locations:

```text
WHERE TO MINE
Bexalite [Rare] — Aaron Halo, Lyria, Wala
Quantanium [Legendary] — Lyria, Aberdeen, Magda
```

## What this pack does not do

- It does not rename ships. Ship names stay vanilla.
- It does not add an overlay or a second HUD.
- It does not change combat, prices, or mission rewards. It only adds text.
- After a Star Citizen patch, wait for a new pack release, then click **Install / Update**. A game patch can replace `global.ini` and hide the extra text until you update.

## For maintainers

RedLock updates the pack after each Star Citizen patch. Start here:

1. [Patch day guide](docs/PATCH_DAY_GUIDE.md) — extract `global.ini`, update rules, build, check the diff, push a `v*` tag
2. [Style and rules guide](docs/STYLE_AND_RULES.md) — `style.json` tags (`EM1`–`EM5`) and every rule file

Quick sample build, no live game dump needed:

```bash
python pack/build_pack.py --base pack/fixtures/global.sample.ini --sc-build sample
```

Tests:

```bash
PYTHONPATH=pack python -m unittest discover -s pack/tests -v
dotnet test installer/tests/StarCitizenInfoPack.Core.Tests/StarCitizenInfoPack.Core.Tests.csproj
```

## Disclaimer

Star Citizen Info Pack is an unofficial fan project. Star Citizen and related marks belong to Cloud Imperium Games and Roberts Space Industries. Use the pack at your own risk. Game patches can overwrite localization files. Always keep the installer handy so you can update or uninstall in one click.
