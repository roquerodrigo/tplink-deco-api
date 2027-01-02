# TMP — the Deco app's own protocol (SSH port 20001)

Besides the LuCI web API on 443, every Deco runs a second local service that
the Deco app uses for most of its work: **TMP**, tunnelled through SSH. Some
features exist only there; on recent firmware (for example X20 v3,
1.4.0 Build 20260507) network optimization is one of them, and the web
API's `/admin/network_optimize` answers HTTP 404.

The SDK speaks TMP through [`DecoAppClient`](../../src/tplink_deco_api/app_client.py).
This page documents the wire format as read from the Deco Android app
(`com.tplink.tpm5` 3.10.795) and checked against the TDP reply of an X20.

---

## 1. Discovery (TDP, UDP 20002)

The app first asks the router how to reach TMP. Send a 16-byte probe to
**UDP 20002** (big-endian):

| Off | Size | Field | Probe value |
|-----|------|-------|-------------|
| 0 | 1 | version | `2` |
| 1 | 1 | reserved | `0` |
| 2 | 2 | opcode | `1` (discover) |
| 4 | 2 | payload length | `0` |
| 6 | 1 | flags | `0x21` unicast request (`0x11` broadcast) |
| 7 | 1 | sub-type | `0` |
| 8 | 4 | serial | random, below `0x10000000` |
| 12 | 4 | CRC-32 | of the packet with this field set to `0x5A6B7C8D` |

The reply has the same header followed by plain JSON:

```json
{ "error_code": 0,
  "result": { "ip": "192.168.68.11", "mac": "AA:BB:CC:…", "device_model": "X20",
              "hardware_version": "3.0", "role": "master", "tmp_port": [20001],
              "need_account_digest": true, "device_type": "HOMEWIFISYSTEM",
              "factory_default": false, "channel_2g": "10", "channel_5g": "48", … } }
```

- `tmp_port[0]` is the SSH port (20001).
- `need_account_digest` decides the SSH user name (below).
- Units that announce a `trans` object with SPAKE2+ use a TLS transport
  instead of SSH. The SDK does not implement it.

## 2. SSH (TCP 20001)

- **Server:** Dropbear. The app accepts any host key.
- **User name:** the TP-Link ID e-mail that owns the mesh, or its lowercase
  SHA-1 hex when `need_account_digest` is true.
- **Password:** the TP-Link ID password, plain. Only `password` authentication
  is used.
- **Lockout:** a refused login can list pseudo-methods such as
  `lockedMinute:N`, `remainAttempts:N` and `failedAttempts:N`. The router
  locks the account after repeated failures, so do not retry blindly.
- **Channel:** a `direct-tcpip` channel to **`127.0.0.1:20002`** on the router.
  It carries raw TMP bytes.

## 3. TMP v1 framing

All integers are big-endian. Header-only packets are 4 bytes:
`01 01 <type> <reason>`.

| Type | Name | Notes |
|------|------|-------|
| 4 | HELLO | Keepalive. The router echoes it. The app sends one every 3 s while idle. |
| 5 | DATA | 16-byte header + payload. |
| 6 | BYE | Closes the session. In a router BYE, byte 3 is the reason. |

DATA header:

| Off | Size | Field |
|-----|------|-------|
| 0 | 2 | `01 01` (version 1.1) |
| 2 | 1 | `05` |
| 3 | 1 | `00` |
| 4 | 2 | payload length |
| 6 | 1 | flags; bit 0 = payload gzipped |
| 7 | 1 | error. 0 = ok; 2 config version, 3 length, 4 serial, 5 checksum, 18 reply too large |
| 8 | 4 | serial: starts at 1, +1 per packet; a reply carries the request's serial |
| 12 | 4 | CRC-32 (zlib) of header + payload, computed with this field set to `0x5A6B7C8D` |

There is no association handshake in v1. The client sends DATA right away.

BYE reasons: 2 heartbeat timeout, 3 client limit, 4 reboot, 5 wireless down,
6 upgrade, 7 user count exceeded, 8 auth changed, 16 kicked out,
17 components changed.

## 4. AppBusiness v2 (inside DATA)

Each DATA payload starts with a 20-byte header:

| Off | Size | Field |
|-----|------|-------|
| 0 | 2 | `01 02` (business type 1, version 2) |
| 2 | 2 | opcode |
| 4 | 1 | step: 2 PUSH, 3 PUSH_ACK, 4 PULL, 5 PULL_ACK. Bit `0x08` = whole body gzipped. |
| 5 | 1 | error. 10 token expired, 11 token alloc failed, 12 business failed, others = protocol errors |
| 6 | 2 | transaction id: 0, 1, 2… per request |
| 8 | 4 | CRC-32 of the **whole** body (0 when empty) |
| 12 | 4 | total body length |
| 16 | 4 | offset of this fragment |

Bodies travel in fragments of at most **8156 bytes**. A transaction runs like
this:

1. PUSH every fragment of the request.
2. If the router answers the PUSH with a complete PULL_ACK, that is the
   reply. Otherwise it answers each fragment with PUSH_ACK, and the client
   sends PULL with offset 0.
3. If the PULL_ACK's total length exceeds the data it carries, PULL again at
   offsets 8156, 16312, …
4. Check the body CRC, then gunzip it if bit `0x08` was set.

**Session token.** Before any business opcode, send opcode `0x0001`
(TOKEN_ALLOC) with an empty body. The reply is an ASCII token bound to the
connection, and later requests do not carry it. Send `0x0003` (TOKEN_FREE)
with the token on close.

**JSON body.** Requests look like this, whether they read or write:

```json
{"config_version": <unix ms>, "params": { … }}
```

`params` is omitted when there are none. Replies are
`{"error_code": 0, "msg": "…", "result": …}`. A non-zero `error_code` is a
failure. There is no encryption inside TMP; SSH provides it.

## 5. Component negotiation (`0x4001`)

```json
{"config_version": …, "params": {"role": "ROLE_OWNER", "username": "<sha256 hex of the e-mail>"}}
```

`result.component_list` lists features, each as
`{"id": "<name>", "ver_code": N}`. The list is not complete: the app mostly
takes its component list from the TP-Link cloud. An X20 v3.0 on firmware
1.4.0 (access-point mode) announces only `firmware`, `11r` and `vlan`, yet
answers the network-quality scan (§6.0). An opcode the router does not
implement fails with business error byte 12. The SDK raises the app's code
for the byte as `ApiError`: bytes 2–12 become −3212 to −3222, any other
−3211. −3222 means "not supported", and the session stays open.

| Component | Feature |
|-----------|---------|
| `network_optimization` | Classic scan → optimize (§6.1) |
| `anti_interference` | AI anti-interference (§6.2) |
| `appv2_compress` | Router accepts gzipped request bodies (optional) |

## 6. Network optimization opcodes

### 6.0 Network-quality scan (app component `avira_scan`)

The app's "Network Optimization" screen when the cloud lists `avira_scan`
(`NetworkOptimizationArivaActivity`). Verified on an X20 v3.0, firmware 1.4.0.

| Opcode | Params | Result |
|--------|--------|--------|
| `0x4263` start scan | `{"scan_type": ["network_quality"]}` | boolean |
| `0x4264` stop scan | `{"scan_type": ["network_quality"]}` | boolean |
| `0x4265` result | `{"scan_type": ["network_quality"]}` | `{"network_quality": {"state", "detail": [{"type", "state"}]}}` |
| `0x4266` optimize | — | boolean |

`state` is `idle`, `scanning`, `waiting` or `abort`. Each `detail` entry is a
check (`channel_quality`) whose state is `optimal`, `optimizable`,
`optimizing`, `checking`, `waiting`, `abort` or `unknown`. The app polls
`0x4265` every 2 s until neither the scan nor any check is `scanning`,
`waiting` or `checking`, and offers to optimize when `channel_quality` is
`optimizable`.

SDK: `optimization.start_quality_scan()`, `get_network_quality()`,
`stop_quality_scan()`, `optimize_channels()`.

### 6.1 Classic (`network_optimization`)

| Opcode | Params | Result |
|--------|--------|--------|
| `0x424F` scan | — | `need_optimize`, `optimize_item.channel` (bool), `scan_time`, `optimize_time` |
| `0x4250` optimize | — | boolean |
| `0x4295` status | — | `status` (`idle` / `scanning`), `need_optimize`, `scan_time`, `optimize_time`, `optimize_item.{channel,topology}.{need_optimize,optimize_time}` |

SDK: `optimization.scan()`, `optimize()`, `get_status()`.

### 6.2 AI anti-interference (`anti_interference`)

| Opcode | Params | Result |
|--------|--------|--------|
| `0x4421` | `{"enableAutoOptimize": bool, "enablePeriodScan": bool}` (either may be omitted) | boolean |
| `0x4422` | `{"operationType": "scan" \| "optimize" \| "scanAndOptimize"}` | boolean |
| `0x4423` | `{"date": "today" \| "yesterday"}` | `state`, `timeZone`, `enableAutoOptimize`, `enablePeriodScan`, `enableFixChannel`, `interferenceList`, `optimizeList[{band, events[…]}]` |
| `0x4424` | `{"date": …}` | `timeZone`, `channelAvailability24G` / `5G` / `6G` `[{timestamp, channel, channelWidth, channelUtilization, nwifi, obss, optimizeEvent, bandEnable}]` |

Each event has these fields: `timestamp`, `action`, `oldChannel`,
`newChannel`, `newChannelBandwidth`, `channelUtilization`, `interference`,
`coChannel`, `adjacent` and `channelScoreList[{channel, score}]`.

SDK: `optimization.start_anti_interference()`,
`get_anti_interference_summary()`, `get_channel_availability()`,
`set_auto_optimize()`.

The app also schedules optimization (`network_optimize_schedule`
component). Those opcodes are not mapped yet.
