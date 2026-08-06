# hasica

[![GitHub Release](https://img.shields.io/github/v/release/exergyheat/hasica?style=for-the-badge)](https://github.com/exergyheat/hasica/releases)
[![HACS](https://img.shields.io/badge/HACS-Custom-orange?style=for-the-badge)](https://my.home-assistant.io/redirect/hacs_repository/?owner=exergyheat&repository=hasica&category=integration)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-orange?style=for-the-badge)](https://conventionalcommits.org)

**hasica** is a Home Assistant custom integration that brings Bitcoin miner monitoring and control into Home Assistant alongside your other smart home and IoT devices.

Once a miner is added, its hashrate, power, temperatures, pool stats, and controls become first-class HA entities. From there it is yours: drive miners from thermostats, tie them to solar production or a home battery, script them into scenes and automations, expose them on your dashboards — however you want to use them.

Powered by [asic-rs](https://github.com/256-Foundation/asic-rs) via the `pyasic-rs` Python bindings.

---

## Supported Hardware

hasica supports every miner family that `asic-rs` supports. Today that includes:

- **Whatsminer** (BTMiner / WMv2 / WMv3 APIs)
- **Braiins OS** (Antminer S9/S17/S19-family and compatible hardware running Braiins OS)
- **LuxOS** (LuxOS-flashed Antminers)
- **Bitaxe** (AxeOS)
- **Canaan Avalon** (Avalon Home / Q / Nano / Mini series)

Which entities appear on a given miner depends on what its firmware exposes. `asic-rs` reports per-model capability flags (e.g. `supports_pause`, `supports_set_power_limit`, `supports_factory_reset`), and hasica only surfaces controls the miner actually supports. Read-only sensors are best-effort across all supported models.

Communication is local-only over the miner's LAN API. No cloud services, no accounts.

---

## Installation

### HACS (recommended)

> Requires [HACS](https://hacs.xyz/docs/use/download/download/) already installed in Home Assistant.

1. Open **HACS** in Home Assistant.
2. Open the **⋮** menu (top-right) → **Custom repositories**.
3. Add `https://github.com/exergyheat/hasica` with category **Integration**.
4. Search for **hasica** and install.
5. Restart Home Assistant.

### Manual (sideload)

1. Download the [latest release](https://github.com/exergyheat/hasica/releases/latest).
2. Copy the `custom_components/hasica/` folder into your Home Assistant config directory so it lives at `<config>/custom_components/hasica/`.
3. Restart Home Assistant.

---

## Configuration

After Home Assistant restarts:

1. Go to **Settings → Devices & Services → Add Integration**.
2. Search for **hasica**.
3. Choose one of two flows:
   - **Enter IP manually** — provide the miner's IP or hostname and, if the miner requires them, a username and password.
   - **Scan network** — the subnet is pre-filled from your Home Assistant host; edit if needed, then pick your miner from the discovered list.
4. Each miner becomes its own Device in Home Assistant, with entities attached.

To add more miners, repeat the flow. Each miner is tracked by MAC address, so its entities survive IP changes and DHCP churn.

---

## Entities

hasica exposes a consistent entity surface across miner families. Which entities exist on a specific miner depends on that model's firmware capabilities.

### Sensors

| Entity | Description |
| --- | --- |
| Hashrate | Current hashrate |
| Expected Hashrate | Firmware-reported target hashrate |
| Power Consumption | Current watts drawn |
| Efficiency | J/TH |
| Average Temperature | Average across boards |
| Fluid Temperature | Inlet fluid temp (hydro miners) |
| Outlet Fluid Temperature | Outlet fluid temp (hydro miners) |
| Uptime | Time since last restart |
| Total Active Chips | Working chip count across all boards |
| Tuning Percent | Current tuning level, where reported |
| Hostname / Serial Number / API Version | Diagnostic identity fields |
| Active Pool / Pool Worker User | Currently-mining pool endpoint and worker |
| Pool Accepted Shares / Pool Rejected Shares | Aggregate share counters |
| Board *N* Hashrate / Temperature / Inlet Chip Temp / Outlet Chip Temp / Working Chips / Frequency / Voltage | Per-hashboard telemetry |
| Fan *N* RPM | Per-fan speed |
| Pool *g.p* URL / User / Accepted / Rejected | Per-configured-pool detail (group / index) |

### Binary sensors

| Entity | Description |
| --- | --- |
| Mining | Whether the miner is actively hashing |
| Fault Light | Whether the locate/fault LED is lit |
| Pool Connected | Whether any configured pool is alive |
| Pool *g.p* Active | That pool is the currently-mining one |
| Pool *g.p* Alive | That pool endpoint is reachable |

### Switches

| Entity | Description |
| --- | --- |
| Mining | Pause / resume mining |
| Fault Light | Toggle the locate/fault LED |

### Number

| Entity | Description |
| --- | --- |
| Power Limit | Set the miner's power target in watts. Min/max bounds come from the miner's own tuning capabilities where reported; otherwise a safe default range is used. |

### Buttons

| Entity | Description |
| --- | --- |
| Restart | Reboot the miner |
| Factory Reset | Wipe miner configuration (destructive — only shown when the miner supports it) |

### Device page

Each miner's device page in Home Assistant links directly to the miner's own web UI.

---

## Diagnostics

hasica supports Home Assistant's built-in **Download Diagnostics** action on both the config entry and each miner device. The dump includes the full `MinerData` snapshot and recent hasica logs, with IP addresses and MAC addresses redacted, and is safe to attach to bug reports.

---

## Repo Structure

```
custom_components/hasica/
├── __init__.py           # integration setup / unload
├── manifest.json         # HA metadata, requirements
├── const.py              # domain constant
├── config_flow.py        # manual + subnet-scan setup UI
├── coordinator.py        # DataUpdateCoordinator, polls the miner
├── entity.py             # shared MinerEntity base (device info, unique IDs)
├── sensor.py             # sensor platform
├── binary_sensor.py      # binary sensor platform
├── switch.py             # switch platform
├── number.py             # number platform (power limit)
├── button.py             # button platform (restart, factory reset)
├── diagnostics.py        # HA diagnostics dump
├── _device_utils.py      # device-info + unique-id helpers
├── _pool_utils.py        # pool-list normalization
├── strings.json          # UI strings
└── translations/         # localized strings
```

Top-level:

- `hacs.json` — HACS metadata
- `pyproject.toml` — Python project metadata and pinned dependencies
- `docker-compose.yml` — optional local HA container for development

---

## Requirements

- **Home Assistant** `2026.1.0` or newer
- **Python** `3.14.2+` (the version bundled with recent HA)
- **`pyasic-rs`** `>=0.7.3,<0.8` — installed automatically by Home Assistant from the manifest

---

## Development

A `docker-compose.yml` is included that runs the official Home Assistant container with `custom_components/hasica/` mounted directly for live iteration:

```bash
docker compose up -d
# open http://localhost:8123
docker compose restart homeassistant   # to pick up code changes
```

A VS Code devcontainer based on the [official HA devcontainer image](https://github.com/home-assistant/devcontainer) is also available — open the repo and choose **Reopen in Container**.

Releases are cut via the **Release** workflow in GitHub Actions: bump version → regenerate `CHANGELOG.md` via [git-cliff](https://git-cliff.org) → tag → publish.

---

## Credits

hasica is Exergy's fork of [`hass-asic-rs`](https://github.com/b-rowan/hass-asic-rs) by **Brett Rowan**, built on top of Brett's [`asic-rs`](https://github.com/256-Foundation/asic-rs) library and its `pyasic-rs` Python bindings. Huge thanks to Brett and the 256 Foundation for the underlying work.
