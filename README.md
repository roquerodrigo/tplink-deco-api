# tplink-deco-api

[![CI](https://github.com/roquerodrigo/tplink-deco-api/actions/workflows/ci.yml/badge.svg)](https://github.com/roquerodrigo/tplink-deco-api/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/tplink-deco-api)](https://pypi.org/project/tplink-deco-api/)

[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%9D%A4-db61a2?logo=githubsponsors&logoColor=white&style=for-the-badge)](https://github.com/sponsors/roquerodrigo)

Python SDK for controlling **TP-Link Deco** mesh Wi-Fi routers via the internal HTTP API.

## Installation

```bash
pip install tplink-deco-api
```

## Usage

```python
from tplink_deco_api import DecoClient

with DecoClient("192.168.68.1", "admin", "your-password") as deco:
    for client in deco.get_client_list():
        print(client.name, client.ip, client.connection_type)
```

## Available methods

### Session

| Method | Returns |
|--------|---------|
| `login()` | `LoginResult` |
| `logout()` | `None` |
| `is_authenticated()` | `bool` |

### Typed queries

| Method | Returns |
|--------|---------|
| `get_device_list()` | `list[Device]` |
| `get_device_mode()` | `DeviceMode` |
| `get_wlan_config()` | `WlanConfig` |
| `get_performance()` | `Performance` |
| `get_client_list(deco_mac?)` | `list[ClientDevice]` |
| `get_client_totals(deco_mac?)` | `NetworkTotals` |
| `get_internet_status()` | `InternetStatus` |
| `get_wan_info(device_mac?)` | `WanInfo` |
| `get_dsl_status(device_mac?)` | `DslStatus` |
| `get_wireless_power(device_mac?)` | `WirelessPower` |
| `get_time_settings(device_mac?)` | `TimeSettings` |
| `get_log_types()` | `list[LogType]` |
| `get_system_log(severity, page?)` | `SystemLogPage` |

### Client management — `deco.clients`

| Method | Returns |
|--------|---------|
| `update(mac, name, client_type?)` | `None` |
| `remove(mac)` | `None` |
| `get_blocked()` | `list[BlockedClient]` |
| `block(mac, name, client_type)` | `None` |
| `unblock(mac)` | `None` |

`update` always sends the name: the firmware ignores an edit that does not
carry one, so pass the current name to change only the device type. `remove`
forgets an offline client; the router lists it again if it reconnects.

### Fixed IPs — `deco.address_reservations`

| Method | Returns |
|--------|---------|
| `get_table()` | `AddressReservationTable` |
| `add(reservation)` | `None` |
| `modify(current, replacement)` | `None` |
| `remove(mac)` | `None` |

```python
from tplink_deco_api import AddressReservation, DecoClient

with DecoClient("192.168.68.1", "admin", "your-password") as deco:
    deco.address_reservations.add(AddressReservation("AA:BB:CC:DD:EE:FF", "192.168.68.50"))
    deco.clients.update("AA:BB:CC:DD:EE:FF", "Living Room TV")
```

MAC addresses are accepted with `:` or `-` separators. Malformed MAC or IPv4
input raises `ValueError` before any request is sent.

### LAN address — `deco.network`

| Method | Returns |
|--------|---------|
| `get_lan_ip(device_mac?)` | `LanIp` |
| `set_lan_ip(ip, mask, device_mac?)` | `None` |

`set_lan_ip` moves the router to a new address, so the current session stops
answering; open a new `DecoClient` on the new IP.

### Wi-Fi — `deco.wireless`

| Method | Returns |
|--------|---------|
| `get_fast_roaming()` | `bool` |
| `get_ht160_enabled()` | `bool` |
| `get_operation_mode()` | `str` |
| `get_bridge()` | `WirelessBridge` |
| `set_wlan(band, *, guest?, ssid?, password?, enable?)` | `None` |

`set_wlan` sends only the arguments you pass; SSID and password are
base64-encoded for you.

### Mesh nodes — `deco.devices`

| Method | Returns |
|--------|---------|
| `reboot(*macs)` | `None` |

`reboot` takes node MACs as returned by `get_device_list()`; rebooting the
gateway drops the session.

### Supported endpoints — `deco.capabilities`

| Method | Returns |
|--------|---------|
| `probe(interval?)` | `list[EndpointCapability]` |

`probe` sends every documented read (never a write) and tells you, per
`path` + `form`, whether this model answers it: `ok`, `empty`, `absent`
(HTTP 404, module not in the firmware) or `error` (with the HTTP status or
`error_code`). It takes under a minute.

### Raw access

`request(path, form, data)` and `request_list(path, form, data)` send an
authenticated, encrypted request to any endpoint and return the decrypted
`result` (as an object or a list respectively). Use them for the endpoints
that have no typed wrapper yet — the full catalogue is documented in
[`docs/endpoints/`](./docs/endpoints/README.md).

## Channel optimization — `DecoAppClient`

Recent firmware no longer offers network optimization through the web API.
The Deco app runs it over its own protocol, TMP, which it tunnels through SSH
on port 20001 ([`docs/protocol/tmp.md`](./docs/protocol/tmp.md)).
`DecoAppClient` speaks TMP. Log in with the **TP-Link ID that owns the mesh**:
its e-mail and its password.

```python
from tplink_deco_api import DecoAppClient

with DecoAppClient("192.168.68.1", "you@example.com", "password") as app:
    # Network-quality scan: what the app shows on most current firmware.
    app.optimization.start_quality_scan()
    quality = app.optimization.get_network_quality()  # poll while quality.is_scanning
    if quality.can_optimize:
        app.optimization.optimize_channels()

    # Older and newer generations, announced as TMP components.
    if app.supports_anti_interference:    # AI anti-interference (newer firmware)
        app.optimization.start_anti_interference("scanAndOptimize")
        summary = app.optimization.get_anti_interference_summary()
    elif app.supports_network_optimization:  # classic scan → optimize
        scan = app.optimization.scan()
        if scan.need_optimize:
            app.optimization.optimize()
```

| `app.optimization` method | Component | Returns |
|---------------------------|-----------|---------|
| `start_quality_scan()` | — (`avira_scan` in the cloud) | `None` |
| `get_network_quality()` | — | `NetworkQuality` |
| `stop_quality_scan()` | — | `None` |
| `optimize_channels()` | — | `None` |
| `scan()` | `network_optimization` | `NetworkScan` |
| `optimize()` | `network_optimization` | `None` |
| `get_status()` | `network_optimization` | `NetworkOptimizationStatus` |
| `start_anti_interference(operation)` | `anti_interference` | `None` |
| `get_anti_interference_summary(date?)` | `anti_interference` | `AntiInterferenceSummary` |
| `get_channel_availability(date?)` | `anti_interference` | `ChannelAvailability` |
| `set_auto_optimize(auto_optimize?, period_scan?)` | `anti_interference` | `None` |

The router's own component list is incomplete, so the network-quality
methods are not gated on it: a router without a feature raises
`ApiError` with `error_code == -3222`, and the session stays usable.

`operation` is `"scan"`, `"optimize"` or `"scanAndOptimize"`, and `date` is
`"today"` or `"yesterday"`. Wi-Fi clients may drop for a few seconds while
the radios change channel.

Some things to know:

- The router locks the account after repeated failed SSH logins, so check
  the credentials before retrying.
- A session idle for a few seconds is dropped. Either call `ping()` while you
  wait or open a new client for each operation.
- `request(opcode, params)` sends any other TMP opcode raw.

To try it from a shell, run `examples/optimize_channels.py`. It only reads
unless you pass `--scan`, `--optimize` or `--ai`.

### Other app-only features

`DecoAppClient` also covers what the app does over TMP and the web API does
not (on an X20 v3.0, firmware 1.4.0, the web API answers those forms with an
error or HTTP 404). Setters take keyword arguments and send only the fields
given, as the app does. Times of day are minutes after midnight.
[`docs/protocol/tmp-opcodes.md`](./docs/protocol/tmp-opcodes.md) lists every
opcode the app sends.

Router-mode services (`app.router`) only take effect when the main Deco
routes; in access-point mode it answers but ignores them.

| Service | Methods | Models |
|---------|---------|--------|
| `app.mesh` | `get_devices()`, `reboot(device_ids)`, `get_device_speeds(device_ids)` | `Device`, `DeviceSpeed` |
| `app.wireless` | `get_beamforming()` / `set_beamforming()`, `get_client_isolation()` / `set_client_isolation()`, `get_channel_limits()` / `set_channel_limits()`, `get_ofdma()` / `set_ofdma()`, `get_dedicated_backhaul()` / `set_dedicated_backhaul()`, `get_coverage_type()` / `set_coverage_type()`, `get_channel_widths()`, `set_band_channel(band, bandwidth=, auto_bandwidth=, channel=, auto_channel=)`, `get_channel_switch_status()`, `get_iot_network()` / `set_iot_network(band2_4=, band5=, …)`, `get_wps()`, `start_wps()`, `stop_wps()` | `BandChannelWidth`, `OfdmaSettings`, `DedicatedBackhaul`, `IotNetwork`, `WpsStatus`, `WpsNode` |
| `app.clients` | `get_client_links()`, `set_preferred_deco(mac, device_id)`, `set_client_mesh(mac, enabled=)`, `set_client_name(mac, name)`, `get_client_speeds()`, `get_client_speed(mac)`, `get_access_control()` / `set_access_control(mode=, guest_network_access=, new_device_notify=)`, `get_allow_list()`, `allow_client(mac, name, client_type)`, `disallow_client(mac)`, `get_ipv6_clients()`, `get_dhcp_leases()`, `get_messages()` | `ClientLink`, `ClientSpeed`, `AccessControl`, `AllowList`, `NamedClient`, `DhcpLease`, `AppMessage` |
| `app.firmware` | `get_firmware_updates()`, `start_firmware_upgrade()`, `get_upgrade_progress()`, `get_upgrade_sync()`, `get_auto_update()` / `set_auto_update(enabled=, start=, end=)`, `get_reboot_schedule()` / `set_reboot_schedule(enabled=, mode=, time=, day=)` | `FirmwareUpdate`, `UpgradeProgress`, `UpgradeSync`, `AutoUpdate`, `RebootSchedule` |
| `app.qos` | `get_qos()` / `set_qos(mode=, priorities=)`, `get_bandwidth()` / `set_bandwidth(enabled=, downstream=, upstream=)` | `QosSettings`, `BandwidthLimit` |
| `app.homeshield` | `get_subscription()`, `get_profiles()`, `set_profile_internet_blocked(owner_id, blocked=)`, `add_bonus_time(owner_id, minutes=)`, `get_family_time()`, `start_family_time(minutes=, client_macs=)`, `stop_family_time()`, `get_antivirus()` / `set_antivirus(enabled=)`, `get_protection()` / `set_protection()`, `get_antivirus_allow_list()`, `get_allowed_websites()` | `HomeShieldSubscription`, `ParentalProfiles`, `ParentalProfile`, `FamilyTime`, `ProtectionSettings`, `AntivirusAllowList` |
| `app.smart_home` | `get_iot_devices()`, `get_spaces()`, `get_scenes()`, `run_scene(scene_id)`, `get_scene_history()`, `get_automations()`, `get_automation_history()`, `get_camera_security()` | `IotDevice`, `Space`, `SmartScene`, `AutomationTask`, `SmartActionRun`, `CameraSecurity` |
| `app.router` | `get_upnp()` / `set_upnp()`, `get_sip_alg()` / `set_sip_alg()`, `get_smart_dhcp()` / `set_smart_dhcp()`, `get_monthly_report()` / `set_monthly_report()`, `get_dhcp_server()`, `get_port_forwarding()`, `get_ddns()`, `get_static_routes()`, `get_system_routes()`, `get_iptv()`, `get_ipv6_firewall()`, `get_vpn_client()` | `DhcpServer`, `PortForwardingRule`, `DdnsStatus`, `StaticRoutes`, `Route`, `IptvSettings`, `FirewallRule`, `VpnClient` |
| `app.eco` | `get_led()` / `set_led()`, `get_eco_mode()` / `set_eco_mode()`, `get_wifi_schedule()` / `set_wifi_schedule()` | `LedSettings`, `EcoMode`, `WifiSchedule` |

```python
with DecoAppClient("192.168.68.1", "you@example.com", "password") as app:
    for unit in app.mesh.get_devices():
        print(unit.nickname, unit.device_ip, unit.inet_status)
    app.eco.set_led(night_mode=True, night_start=23 * 60, night_end=7 * 60)
    app.wireless.set_band_channel("band5", channel=36, auto_channel=False)
```

A manual channel only works on models whose `get_channel_widths()` lists
`supported_bandwidths` for the band; others (such as an X20 v3.0 on 1.4.0)
refuse it with `ApiError`.

## Models

Every method returns typed dataclasses — no generic dictionaries.

```python
client.mac              # "AA:BB:CC:DD:EE:FF"
client.name             # "MacBook Pro"
client.ip               # "192.168.68.10"
client.connection_type  # "band6"
client.online           # True

device.device_model     # "BE65"
device.software_ver     # "1.2.10 Build 20251229"

wlan.band2_4.host.ssid      # "My Network"
wlan.band2_4.guest.password # "guest-password"

perf.cpu_usage  # 0.03
perf.mem_usage  # 0.42
```

## Requirements

- Python 3.14+
- TP-Link Deco router reachable on the local network

## Support

This SDK is built and maintained on personal time, on hardware bought for the purpose. If it is useful to you, consider [sponsoring the work](https://github.com/sponsors/roquerodrigo) — it keeps the devices, the testing and the releases coming.

## License

[MIT](./LICENSE)
