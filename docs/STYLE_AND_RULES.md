# Style and rules guide

The pack builder reads every file in `pack/rules/`. You do not edit Python to change a title, a stat, or a color. You edit JSON.

`//` comments are allowed on their own lines. Trailing commas are not allowed. After any edit, rebuild and read `dist/diff-report.txt`.

Related guides:

- Players: [README.md](../README.md)
- Patch day: [PATCH_DAY_GUIDE.md](PATCH_DAY_GUIDE.md)

## `style.json` — in-game color tags

Star Citizen does not use HTML colors in `global.ini`. It uses its own emphasis tags, `EM1` through `EM5`. This pack keeps those tags in one file so you can swap a color in one place.

Current file: [`pack/rules/style.json`](../pack/rules/style.json)

| Tag | Pack setting | Typical in-game look | Used for |
| --- | --- | --- | --- |
| `<EM1>` | `em1_open` / `em1_close` | Subtle emphasis | Reserved. Not used by the current modules. |
| `<EM2>` | `warning_open` / `warning_close` | Red / warning | Unofficial contract titles, unofficial `[Rep]` badges, `[Pyro]`, `[CS Risk]`, `[Unmonitored]` |
| `<EM3>` | `underline_open` / `underline_close` | Underline | `<EM3>Direct</EM3>` on direct hauls |
| `<EM4>` | `blue_open` / `blue_close` | Blue highlight | Official contract titles, official `[Rep + BP]` badges, stat strips, journal headers |
| `<EM5>` | `em5_open` / `em5_close` | Strong / alternate emphasis | Reserved. Not used by the current modules. |

Example official title the builder writes:

```text
<EM4>HRT Bounty: ~mission(TargetName)</EM4> <EM4>[500 Rep + BP]</EM4>
```

Example unofficial title:

```text
<EM2>Remove the Witness</EM2> [Chain 2/5] <EM2>[300 Rep]</EM2>
```

Chain tags stay outside the color wrap so they remain easy to read.

If a tag looks wrong in a new Star Citizen patch, change the open/close pair in `style.json` and rebuild. You do not need to hunt through every rule file.

## How a rule finds a line

Almost every rule points at a **localization key**. That is the left-hand side of a `global.ini` line:

```text
BHG_Bounty_HRT_title=HRT Bounty: ~mission(TargetName)
```

- `titleKeys` / `key` change the name or title
- `descKeys` / `descKey` add text to the description

If the key is missing from the base file, the builder skips it and lists it under **Missing rule keys** in the diff report.

Never delete `~mission(...)` tokens. The game fills those in at runtime (`TargetName`, `Location`, and so on).

## `contracts.json`

File: [`pack/rules/contracts.json`](../pack/rules/contracts.json)

This is the contract module. It can add blueprint lists, reputation, haul routes, threat notes, chain tags, official/unofficial title colors, and warning labels.

### `blueprints`

Adds a `BLUEPRINTS` block to the contract description and a `[BP]` or `[BP*]` badge on the title.

```json
{
  "titleKeys": ["BHG_Bounty_HRT_title"],
  "descKeys": ["BHG_Bounty_HRT_desc"],
  "shared": false,
  "rank": "Tracker License",
  "pool": ["FR-66 Shield", "Fortitude Power Plant", "XL-1 Quantum Drive"]
}
```

- `shared`: `true` means the contract text is shared, so the badge becomes `[BP*]`
- `rank`: shown in the description
- `pool`: possible blueprint drops

### `reputation`

Adds a reputation line to the description and a `[500 Rep]` / `[500 Rep + BP]` badge on the title.

```json
{
  "titleKeys": ["BHG_Bounty_HRT_title"],
  "descKeys": ["BHG_Bounty_HRT_desc"],
  "faction": "Bounty Hunters Guild",
  "amount": 500
}
```

If the same title also has a blueprint rule, the badge becomes `[500 Rep + BP]`.

### `haulingTitles`

Rewrites a haul title into a short route.

```json
{
  "key": "Covalex_HaulCargo_AtoB_title",
  "direct": true,
  "fromToken": "~mission(Location)",
  "toToken": "~mission(Destination)"
}
```

- `direct`: `true` writes `<EM3>Direct</EM3>` plus the route
- `direct`: `false` uses `label` (for example `"Collect"`) plus the route

Keep `fromToken` and `toToken` as real `~mission(...)` tokens from the original title or description.

### `threats`

Adds a threat / cooldown block to a bounty description.

```json
{
  "descKeys": ["BHG_Bounty_HRT_desc"],
  "hostileShips": 4,
  "acePilotChance": 15,
  "cooldownMinutes": 10
}
```

### `titles`

Marks unofficial contracts and chain steps. Official titles that the contracts module already touches (blueprint, reputation, haul, warning, or chain) wrap in blue `<EM4>`. Add a `titles` entry when you need a chain tag or an unofficial flag.

```json
{
  "titleKeys": ["Vaughn_Hit_title"],
  "unofficial": true,
  "chain_step": 2,
  "chain_total": 5
}
```

- `unofficial`: `true` wraps the title in `<EM2>` and paints the Rep badge with `<EM2>`
- `chain_step` + `chain_total` writes `[Chain 2/5]`
- `chain_step` alone writes `[Chain #2]`

### `warnings`

Puts red labels in front of the title and description.

```json
{
  "titleKeys": ["Pyro_RecoverCargo_title"],
  "descKeys": ["Pyro_RecoverCargo_desc"],
  "flags": ["pyro", "unmonitored"]
}
```

Allowed flags:

| Flag | Label |
| --- | --- |
| `pyro` | `[Pyro]` |
| `crimestat` or `cs` | `[CS Risk]` |
| `unmonitored` | `[Unmonitored]` |

## `components.json`

File: [`pack/rules/components.json`](../pack/rules/components.json)

Adds a size / class / grade tag to the item name, and a blue stat strip to the description.

```json
{
  "key": "item_NameSHLD_GODI_S01_FR66",
  "descKey": "item_DescSHLD_GODI_S01_FR66",
  "size": 1,
  "class": "Mil",
  "grade": "A",
  "code": "FR-66",
  "kind": "shield",
  "stats": { "hp": "4,200", "regen": "420" }
}
```

- `class`: `Mil`, `Civ`, `Ind`, `Stl`, or `Cmp`
- `grade`: `A`, `B`, `C`, or `D`
- `code`: optional model code
- `kind`: `shield`, `power`, `cooler`, `quantum`, `radar`, or `jump`

Stat fields by kind:

| Kind | Stats |
| --- | --- |
| `shield` | `hp`, `regen` |
| `power` | `output` |
| `cooler` | `cooling` |
| `quantum` | `speed`, `rangeClass` |
| `radar` / `jump` | optional `range`, `cooldown` |

In-game name example: `FR-66  S1 · Mil-A · FR-66`  
In-game description strip: `<EM4>HP 4,200 · Regen 420/s</EM4>`

## `weapons.json`

File: [`pack/rules/weapons.json`](../pack/rules/weapons.json)

```json
{
  "key": "item_NameBEHR_LaserCannon_S4",
  "descKey": "item_DescBEHR_LaserCannon_S4",
  "size": 4,
  "damage": "Laser",
  "dps": 612,
  "velocity": 1480
}
```

- `damage`: `Laser`, `Ballistic`, `Distortion`, `Plasma`, `Neutron`, or `Tachyon`
- Name becomes `Omnisky XII Cannon  S4 · Laser`
- Description gets `<EM4>DPS 612 · Laser · 1480 m/s</EM4>`

## `missiles.json`

File: [`pack/rules/missiles.json`](../pack/rules/missiles.json)

```json
{ "key": "item_NameMISL_S02_Arrow_EM", "seeker": "EM" }
```

`seeker` must be `EM`, `IR`, or `CS`. The name becomes `Arrow II  [EM]`.

## `fps.json`

File: [`pack/rules/fps.json`](../pack/rules/fps.json)

| Section | What it does | Example result |
| --- | --- | --- |
| `magazines` | Adds the gun name | `P4-AR Magazine (60 cap)  [P4-AR]` |
| `armor` | Adds weight and capacity | `ADP-mk4 Core  [H · 180k]` |
| `backpacks` | Same tag as armor | `MacFlex Backpack  [L · 80k]` |
| `illegal` | Prefixes `[!]` | `[!] SLAM` |
| `multitool` | Short attachment names | `Tractorbeam` |

Armor `weight` is `L`, `M`, or `H`. `capacity` is the inventory size shown before `k`.

## `mining.json`

File: [`pack/rules/mining.json`](../pack/rules/mining.json)

- `ores`: localization keys for ore names
- `shortNames`: long name → short HUD name (`Quantanium` → `Quant`)
- `hud`: mining screen labels, for example `MineMode_ScanResults_Header` → `SCAN`
- `gear`: laser / module / gadget description keys plus `power`, `instability`, and `resistance`

Raw ore names are normalized so `Raw Quantanium` becomes `Quant (Raw)`.

Gear strip example: `<EM4>Power +12% · Instability -4% · Resistance -6%</EM4>`

Where to Mine locations live in `journal.json`, not here.

## `consumables.json`

File: [`pack/rules/consumables.json`](../pack/rules/consumables.json)

```json
{
  "descKey": "item_Desc_medpen_hemozal",
  "treats": "T1 injuries"
}
```

Food and drink use `hunger` and `hydration`. Medpens use `treats`. You can also set a free-text `effect`.

Examples:

- `<EM4>Hunger +18% · Hydration +4%</EM4>`
- `<EM4>Treats T1 injuries</EM4>`

## `journal.json`

File: [`pack/rules/journal.json`](../pack/rules/journal.json)

Each entry fills one journal title and body:

```json
{
  "titleKey": "InfoPack_Journal_Ore_Title",
  "bodyKey": "InfoPack_Journal_Ore_Body",
  "title": "Ore Rarity & Mining Quick Guide",
  "whereToMine": [
    { "name": "Bexalite", "rarity": "Rare", "locations": ["Aaron Halo", "Lyria", "Wala"] }
  ],
  "sections": [
    {
      "header": "MINING QUICK GUIDE",
      "lines": ["Scan first. Break only the rocks that pay."]
    }
  ]
}
```

- `whereToMine` is sorted A–Z by ore name
- Each ore line looks like `<EM4>Bexalite</EM4> [Rare] — Aaron Halo, Lyria, Wala`
- `sections` are extra cheat-sheet blocks with a blue header

The sample fixture includes the `InfoPack_Journal_*` keys. On a live dump, those keys must already exist in `global.ini` or the diff report will list them as missing. See the patch day guide.

## `protect.json`

File: [`pack/rules/protect.json`](../pack/rules/protect.json)

Keys listed here, or keys that start with a protected prefix, must stay exactly as they are in the base file. Ship names use the `vehicle_Name` prefixes. If a build would change a protected key, the builder stops with an error.

Add a prefix or exact key here when a line must never be touched.

## After you edit a rule

1. Rebuild: `python pack/build_pack.py --base pack/base/global.ini --sc-build <build id>`
2. Read `dist/diff-report.txt`
3. Run `PYTHONPATH=pack python -m unittest discover -s pack/tests -v`
4. Follow [PATCH_DAY_GUIDE.md](PATCH_DAY_GUIDE.md) to publish a `v*` release

The sample rules in this repo match `pack/fixtures/global.sample.ini`. A live Star Citizen dump uses real keys from that patch. After the first live extract, expect to replace sample keys with the keys you find in the real `global.ini`.
