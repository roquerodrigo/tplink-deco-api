# TMP opcode catalog

Every TMP request the Deco app 3.10.795 makes, extracted from the
decompiled APK and grouped by the app feature that sends it. `Kind` is
`get` (read) or `set` (changes the router). Classes are the app's Java
beans; their fields are the JSON keys. **X20** is how an X20 v3.0 on
firmware 1.4.0 (access-point mode) answered the parameterless reads:
✅ answered, — not implemented (business error 12 → −3222), `error 1`
an `error_code` in the reply. Blank: not probed (needs parameters, or
is a write). `?` marks params the extraction could not resolve.

See [`tmp.md`](./tmp.md) for the wire protocol.

## account/feedback

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x422E` | get | `—` | `FeedbackLogResult` |  |

## account/subscription

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4280` | set | `AviraServiceStateParams` | `Boolean` |  |
| `0x428F` | set | `—` | `Boolean` |  |
| `0x43C6` | set | ? | `Boolean` |  |

## adfiltering/repository

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4110` | get | `—` | `AdFilteringSettingBean` | — (−3222) |
| `0x4111` | set | ? | `AdFilteringSettingBean` |  |
| `0x4112` | set | `AdFilteringClientAllowListSetParams` | `AdFilteringSettingBean` |  |
| `0x4113` | set | `AdFilteringClientAllowListSetParams` | `AdFilteringSettingBean` |  |
| `0x4114` | set | `AdFilteringWebsiteAllowListSetParams` | `AdFilteringSettingBean` |  |
| `0x4115` | set | `AdFilteringWebsiteAllowListSetParams` | `AdFilteringSettingBean` |  |
| `0x4116` | get | `—` | `AdFilteringInsightBean` | — (−3222) |
| `0x4117` | get | `—` | `AdFilteringActivityBean` | — (−3222) |

## afc

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4376` | get | `—` | `AfcSettingBean` | — (−3222) |
| `0x4377` | set | `AfcSettingBean` | `Boolean` |  |
| `0x4387` | set | `AfcDevicesParams` | `Boolean` |  |

## ai/adaptivewifi

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4414` | get | `AIAdaptiveWiFiEnableParams` | `Boolean` |  |
| `0x4415` | get | `AIAdaptiveWiFiClientParams` | `AIAdaptiveWiFiResult` |  |

## ai/antiinterference

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4421` | set | `NotNull AntiInterferenceOptimizeParams` | `Boolean` |  |
| `0x4422` | set | `NotNull AntiInterferenceOperationType` | `Boolean` |  |
| `0x4423` | get | `NotNull AntiInterferenceDateParams` | `AntiInterferenceSummaryResult` |  |
| `0x4424` | get | `NotNull AntiInterferenceDateParams` | `AntiInterferenceChannelAvailabilityResult` |  |

## analysis/repository

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4239` | get | `—` | `DataAnalysisListResult` | ✅ |
| `0x431A` | get | `—` | `DeviceResourceAnalysisListResult` | — (−3222) |
| `0x437E` | set | `DataAnalysisSetParams` | `Boolean` |  |
| `0x437F` | get | `—` | `DataAnalysisSetParams` |  |

## antivirus/avira

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4261` | get | `—` | `AntivirusResult` | ✅ |
| `0x4262` | set | ? | `AntivirusResult` |  |
| `0x4267` | get | `—` | `AntivirusSettingsResult` | ✅ |
| `0x4268` | set | ? | `AntivirusSettingsResult` |  |
| `0x4323` | get | `—` | `AntivirusWebsiteWhiteListResult` | ✅ |
| `0x4324` | set | `AntivirusWebsiteWhiteListParams` | `Boolean` |  |
| `0x4325` | set | `AntivirusWebsiteWhiteListParams` | `Boolean` |  |
| `0x437B` | get | `—` | `AntivirusWhiteListResult` | ✅ |
| `0x437C` | set | ? | `Boolean` |  |
| `0x437D` | set | ? | `Boolean` |  |

## antivirus/tm

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x403B` | get | `—` | `SettingInfoResult` | ✅ |
| `0x403C` | set | ? | `SettingInfoResult` |  |
| `0x403D` | get | `—` | `HistoryListResult` | ✅ |
| `0x403E` | set | ? | `HistoryListResult` |  |
| `0x403F` | set | `HistoryRemoveParams` | `HistoryListResult` |  |
| `0x4201` | get | `CategoryOrRuleListParams` | `CategoryOrRuleListResult` |  |
| `0x4202` | get | `CategoryOrRuleListParams` | `CategoryOrRuleListResult` |  |
| `0x4237` | set | `—` | `Boolean` |  |
| `0x423A` | get | `—` | `WhitelistResult` | error 1 |
| `0x423B` | set | `WhitelistParams` | `WhitelistResult` |  |
| `0x423C` | set | `WhitelistParams` | `WhitelistResult` |  |

## avs

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4281` | get | `ProductDeviceListParams` | `ProductMetadataResult` |  |
| `0x4282` | set | `ProductAuthParams` | `Boolean` |  |
| `0x4283` | set | `ProductDeviceListParams` | `ProductActionResult` |  |
| `0x4284` | get | `ProductDeviceParams` | `ProductSoundBean` |  |
| `0x4285` | set | `ProductSoundBean` | `Boolean` |  |
| `0x4286` | get | `ProductDeviceParams` | `ProductBluetoothBean` |  |
| `0x4287` | set | `ProductBluetoothBean` | `Boolean` |  |
| `0x4288` | get | `—` | `ProductInfoResult` | — (−3222) |
| `0x4288` | get | `ProductDeviceListParams` | `ProductInfoResult` |  |
| `0x4289` | set | `ProductVoiceLangParams` | `ProductActionResult` |  |
| `0x428A` | set | ? | `Boolean` |  |

## backhaul

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4310` | get | `—` | `DedicatedBackhaulBean` | ✅ |
| `0x4311` | set | ? | `DedicatedBackhaulBean` |  |
| `0x4318` | get | `—` | `BackhaulOptimizationBean` | — (−3222) |
| `0x4319` | set | ? | `BackhaulOptimizationBean` |  |

## bandwidthenhance

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4251` | get | `—` | `BandwidthEnhanceBean` | error 1 |
| `0x4252` | set | `BandwidthEnhanceBean` | `BandwidthEnhanceBean` |  |

## beamforming

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x421B` | get | `—` | `BeamformingBean` | ✅ |
| `0x421C` | set | `BeamformingBean` | `BeamformingBean` |  |

## bridgeport

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4244` | get | `—` | `BridgePortBean` | — (−3222) |
| `0x4245` | set | ? | `BridgePortBean` |  |

## camerasecurity

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x43BE` | get | `—` | `CameraSecurityBean` | ✅ |
| `0x43BF` | set | ? | `CameraSecurityBean` |  |
| `0x43C4` | get | `BlockPeriodParams` | `BlockPeriodBean` |  |

## clientisolation

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4302` | get | `—` | `ClientIsolationBean` | ✅ |
| `0x4303` | set | ? | `ClientIsolationBean` |  |

## comboport

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x43A6` | get | `—` | `a` |  |
| `0x43A7` | set | ? | `b` |  |

## configbackup

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x43EA` | get | `ConfigBackupParams` | `ConfigBackupFileResult` |  |
| `0x43EB` | set | `ConfigBackupParams` | `ConfigBackupSetResult` |  |
| `0x43EC` | get | `—` | `ConfigBackupAutoResult` | — (−3222) |
| `0x43ED` | set | `Var, ConfigBackupAutoResult` | `Boolean` |  |

## core

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4001` | get | ? | `NegotiationResult` |  |
| `0x4003` | set | ? | `DeviceListResult` |  |
| `0x400F` | get | `—` | `DeviceListResult` | ✅ |
| `0x4016` | set | `DeviceIdListParams` | `DeviceRebootResult` |  |
| `0x4022` | set | `DeviceRemoveParams` | `DeviceListResult` |  |
| `0x4038` | set | `AccountModifyParams` | `Boolean` |  |
| `0x4091` | set | ? | `DeviceListResult` |  |
| `0x4094` | get | `DeviceIdParams` | `SignalLevelListResult` |  |
| `0x40A6` | set | `DeviceAliasParams` | `Boolean` |  |
| `0x4204` | set | `SyncParams` | `Boolean` |  |
| `0x420F` | set | `DeviceGatewayParams` | `DeviceGatewayResult` |  |
| `0x4217` | set | `—` | `Boolean` |  |
| `0x422F` | get | `DeviceIdListParams` | `DeviceSpeedListResult` |  |
| `0x4253` | set | `OwnershipTransferParams` | `Boolean` |  |
| `0x4317` | get | `DeviceIdListParams` | `DeviceResourceInfoResult` |  |
| `0x4327` | get | `DeviceEthPortParam` | `DeviceEthPortResult` |  |
| `0x4511` | set | `AccountModifyParams` | `Boolean` |  |

## ddns

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x40D0` | get | `—` | `DDNSSettingBean` | ✅ |
| `0x40D1` | set | ? | `DDNSSettingBean` |  |
| `0x40D1` | set | `DDNSInfoBean` | `DDNSSettingBean` |  |

## dmz

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4328` | get | `—` | `DMZSetting` | — (−3222) |
| `0x4329` | set | ? | `DMZSetting` |  |

## doh

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x43D0` | get | `—` | `DohSettingBean` | — (−3222) |
| `0x43D1` | set | ? | `DohSettingBean` |  |
| `0x43D3` | get | `DohSettingBean` | `DohSettingBean` |  |

## dslsetting

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x42A0` | get | `—` | `DSLSettingBean` | error 1 |
| `0x42A1` | set | ? | `DSLSettingBean` |  |

## dslstatus

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4292` | get | `—` | `DslStatusResult` | — (−3222) |

## dslwan

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x42D1` | set | `DslWanParams` | `Boolean` |  |
| `0x42D2` | get | `—` | `DslWanBean` | error 1 |

## easymesh

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4389` | get | `—` | `EasyMeshInfoBean` | — (−3222) |
| `0x438A` | set | ? | `EasyMeshInfoBean` |  |

## ecomode

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x43C0` | get | `—` | `EcoModeBean` | ✅ |
| `0x43C1` | set | ? | `EcoModeBean` |  |
| `0x43C7` | get | ? | `SavingPowerPeriodBean` |  |
| `0x43C7` | get | `—` | `SavingPowerPeriodBean` | — (−3222) |
| `0x43C8` | set | ? | `Boolean` |  |
| `0x43C8` | set | `—` | `Boolean` |  |
| `0x43CA` | get | `—` | `EcoModeAdvancedBean` | — (−3222) |
| `0x43CB` | set | `EcoModeAdvancedBean` | `Boolean` |  |
| `0x43CC` | get | `—` | `EcoDeviceListResult` | — (−3222) |
| `0x43CD` | get | `—` | `EcoModeRealtimePowerListResult` | — (−3222) |
| `0x43CE` | get | `—` | `EcoModeGamingAppListResult` | — (−3222) |
| `0x43CF` | get | `—` | `EcoModePredictEcoLevelResult` | — (−3222) |

## firewall

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x42F3` | get | `—` | `FirewallBean` | — (−3222) |
| `0x42F4` | set | ? | `FirewallBean` |  |

## firewall_ipv6

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4230` | get | `—` | `FirewallResult` | ✅ |
| `0x4231` | set | `FirewallParams` | `FirewallResult` |  |
| `0x4232` | set | ? | `FirewallResult` |  |
| `0x4233` | set | `FirewallParams` | `FirewallResult` |  |
| `0x4234` | get | `—` | `IPv6ClientResult` | ✅ |

## firmware

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x401C` | get | `—` | `LatestFirmwareBean` | ✅ |
| `0x401D` | get | `—` | `UpdateTimeBean` | error 1 |
| `0x401E` | get | `—` | `UpdateProgressBean` | ✅ |
| `0x4205` | get | `—` | `Boolean` |  |
| `0x4235` | get | `—` | `UpdateSyncBean` | ✅ |
| `0x427E` | get | `—` | `AutoUpdateBean` | ✅ |
| `0x427F` | set | ? | `AutoUpdateBean` |  |
| `0x4301` | get | `—` | `LatestFirmwareV3Result` | ✅ |

## fixedwanport

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4242` | get | `—` | `FixedWanPortBean` | ✅ |
| `0x4243` | set | `FixedWanPortBean` | `Boolean` |  |

## heatmap

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4410` | get | `—` | `HeatmapBssMacResult` | — (−3222) |
| `0x4411` | get | `HeatmapRssiRequestParam` | `Boolean` |  |
| `0x4412` | get | `HeatmapRssiParam` | `HeatmapRssiResult` |  |
| `0x4413` | get | `HeatmapRssiSupportParam` | `HeatmapRssiSupportResult` |  |

## hybridmesh

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x423E` | get | `—` | `HybridMeshComponentBean` | error 1 |
| `0x42EC` | get | `—` | `HybridMeshInfoBean` | error 1 |
| `0x42ED` | set | `HybridMeshInfoBean` | `Boolean` |  |

## internetbackup

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x43E0` | get | `—` | `InternetBackupBean` | — (−3222) |
| `0x43E1` | set | ? | `InternetBackupBean` |  |
| `0x43E2` | get | `—` | `HotspotScanBean` |  |
| `0x43E3` | set | `HotspotBean` | `HotspotBean` |  |
| `0x43E4` | set | `HotspotBean` | `HotspotInternetTestStartResult` |  |
| `0x43E5` | get | `—` | `HotspotInternetTestResult` |  |
| `0x43E6` | set | `HotspotBean` | `HotspotBean` |  |
| `0x43E7` | set | `HotspotRemoveParam` | `Boolean` |  |

## ipmacbinding

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x43F0` | get | `—` | `IpMacBindingListResult` | — (−3222) |
| `0x43F1` | set | `IpMacBindingStatusParams` | `IpMacBindingListResult` |  |
| `0x43F2` | set | `IpMacBindingParams` | `IpMacBindingListResult` |  |
| `0x43F3` | set | `IpMacBindingParams` | `IpMacBindingListResult` |  |
| `0x43F4` | set | `IpMacBindingModifyParams` | `IpMacBindingListResult` |  |

## ipreservation

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x40C0` | get | `—` | `ReservationListBean` | ✅ |
| `0x40C1` | set | `ReservationListBean` | `ReservationListBean` |  |
| `0x40C2` | set | `ReservationBean` | `ReservationListBean` |  |
| `0x40C3` | set | `ReservationRemoveParams` | `ReservationListBean` |  |
| `0x423D` | get | `—` | `ClientLeaseListBean` | ✅ |

## iptv

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4224` | get | `—` | `IPTVBean` | ✅ |
| `0x4225` | set | `IPTVBean` | `IPTVBean` |  |

## lan

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4211` | get | `—` | `LanIPResult` | ✅ |
| `0x4212` | set | `LanIPParam` | `LanIPResult` |  |
| `0x4213` | get | `—` | `DHCPServerBean` | ✅ |
| `0x4214` | set | ? | `DHCPServerBean` |  |

## led

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x401A` | get | `—` | `LEDBean` | ✅ |
| `0x401B` | set | ? | `LEDBean` |  |
| `0x42F7` | get | `—` | `DeviceResultBean` | — (−3222) |

## macclone

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4226` | get | `—` | `MacCloneBean` | ✅ |
| `0x4227` | set | ? | `MacCloneBean` |  |
| `0x4293` | get | `—` | `MacCloneClientListResult` | ✅ |

## managers

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4229` | get | `—` | `ManagerPermission` | ✅ |
| `0x422A` | set | ? | `ManagerPermission` |  |
| `0x4246` | get | `—` | `ManagerPermissionV2Bean` | — (−3222) |
| `0x4247` | set | `ModifyManagerPermissionV2Params` | `ManagerPermissionV2Bean` |  |
| `0x4248` | set | `RemoveManagerPermissionParams` | `ManagerPermissionV2Bean` |  |

## network/client

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4012` | get | `—` | `ClientListResult` | ✅ |
| `0x4013` | set | `ClientSetParams` | `Boolean` |  |
| `0x4014` | get | `—` | `ClientSpeedListResult` | ✅ |
| `0x4015` | get | `ClientMacParams` | `ClientSpeedBean` |  |
| `0x4017` | set | `ClientBlockParams` | `Boolean` |  |
| `0x4018` | get | `—` | `ClientBlockListResult` | ✅ |
| `0x4019` | set | `ClientUnblockParams` | `Boolean` |  |
| `0x4090` | set | `ClientRemoveParams` | `Boolean` |  |
| `0x4401` | get | `—` | `AccessControlModeBean` | ✅ |
| `0x4402` | set | `AccessControlModeBean` | `Boolean` |  |
| `0x4403` | get | `—` | `ClientWhiteListResult` | ✅ |
| `0x4404` | set | `ClientBlockParams` | `Boolean` |  |
| `0x4405` | set | `ClientUnblockParams` | `Boolean` |  |
| `0x4406` | get | `—` | `ClientAccessResult` | error 1 |
| `0x4407` | set | `ClientAccessSetParams` | `Boolean` |  |

## network/dpiqos

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4378` | get | `—` | `DpiQosInfoResult` | — (−3222) |
| `0x4379` | set | `DpiQosModifyParams` | `DpiQosModeInfo` |  |
| `0x437A` | set | `DpiQosModeRemoveParams` | `Boolean` |  |

## network/message

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4028` | get | `—` | `MessageResult` | ✅ |
| `0x409A` | get | ? | `AlertListResult` |  |

## network/qos

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4036` | get | `—` | `QosBean` | ✅ |
| `0x4037` | set | ? | `QosBean` |  |
| `0x4219` | get | `—` | `BandWidthBean` | ✅ |
| `0x421A` | set | ? | `BandWidthBean` |  |

## nfc

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x43D4` | get | `—` | `NfcSettingBean` | — (−3222) |
| `0x43D5` | set | `NfcWifiSetParams` | `NfcWifiSetResult` |  |
| `0x43D6` | set | `NfcWifiClearParams` | `NfcWifiSetResult` |  |

## ofdma

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x43B5` | get | `—` | `OfdmaBean` | ✅ |
| `0x43B6` | set | ? | `OfdmaBean` |  |

## optimization

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x424F` | get | `—` | `NetworkScanResult` | ✅ |
| `0x4250` | set | `—` | `Boolean` |  |
| `0x4269` | set | `OptimizationScheduleBean` | `Boolean` |  |
| `0x426A` | get | `—` | `OptimizationScheduleBean` | — (−3222) |
| `0x4295` | get | `—` | `NetworkOptimizeInfoResult` | — (−3222) |

## other

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4101` | get | `—` | `AggregationConnectionBean` | — (−3222) |
| `0x4102` | set | `NotNull final AggregationConnectionBean` | `Boolean` |  |
| `0x4263` | set | `AviraScanParams` | `Boolean` |  |
| `0x4264` | set | ? | `Boolean` |  |
| `0x4265` | get | ? | `AviraScanResult` |  |
| `0x4266` | set | `—` | `Boolean` |  |
| `0x4426` | set | `NetworkAiDataUploadStateParams` | `Boolean` |  |

## pair

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x424C` | get | `—` | `PairResult` |  |
| `0x424D` | set | `PairParams` | `PairResult` |  |

## parentalcontrol/avira

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x40E1` | get | `—` | `HomeCareOwnerListResult` | — (−3222) |
| `0x40E2` | set | `HomeCareOwnerBean` | `HomeCareOwnerAddResult` |  |
| `0x40E3` | set | ? | `Boolean` |  |
| `0x40E4` | set | `HomeCareOwnerBean` | `Boolean` |  |
| `0x40E5` | get | `HomeCareHistoryParams` | `HomeCareOwnerBean` |  |
| `0x40E6` | get | `HomeCareInsightLocalDataParams` | `HomeCareInsightLocalDataResult` |  |
| `0x40E7` | set | `HomeCareWhiteListParams` | `Boolean` |  |
| `0x40E8` | set | `HomeCareWhiteListParams` | `Boolean` |  |
| `0x40E9` | get | `Context context, final HomeCareAppBlockParams` | `HomeCareAppBlockResult` |  |
| `0x40EA` | set | `HomeCareOwnerBean` | `HomeCareAppLimitAddResult` |  |
| `0x40EB` | set | `M9,` | `Boolean` |  |
| `0x40EC` | set | ? | `Boolean` |  |
| `0x40ED` | get | `HomeCareHistoryParams` | `HomeCareInsightHistoryResult` |  |
| `0x40EE` | set | `HomeCareInsightHistoryRemoveParams` | `Boolean` |  |
| `0x40EF` | set | `HomeCareOwnerBonusParams` | `Boolean` |  |
| `0x40F6` | set | `HomeCareIgnoreRequestParams` | `Boolean` |  |
| `0x4270` | get | `—` | `OwnerListResult` | ✅ |
| `0x4271` | set | `OwnerBean` | `OwnerAddResult` |  |
| `0x4272` | set | ? | `Boolean` |  |
| `0x4273` | set | `OwnerBean` | `Boolean` |  |
| `0x4274` | set | `OwnerBonusParams` | `Boolean` |  |
| `0x4275` | get | `InsightTimeUsageParams` | `InsightTimeUsageResult` |  |
| `0x4276` | get | `InsightLocalDataParams` | `InsightLocalDataResult` |  |
| `0x4277` | set | `IgnoreRequestParams` | `Boolean` |  |
| `0x4278` | get | `—` | `FamilyTimeBean` | ✅ |
| `0x4279` | set | `FamilyTimeBean` | `Boolean` |  |
| `0x427A` | set | `WhiteListParams` | `Boolean` |  |
| `0x427B` | set | `WhiteListParams` | `Boolean` |  |
| `0x428B` | get | `Context context, final DpiAppBlockParams` | `DpiAppBlockResult` |  |
| `0x428C` | get | `Context context, final AppBlockParams` | `AppBlockResult` |  |
| `0x428D` | set | `OwnerBean` | `DpiAppLimitAddResult` |  |
| `0x429D` | set | `OwnerBean` | `Boolean` |  |
| `0x429F` | set | ? | `Boolean` |  |
| `0x4330` | get | `—` | `AviraFeatureLimitResult` | ✅ |

## parentalcontrol/scaffold

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x424E` | get | `—` | `HomeCareServerInfoBean` | ✅ |

## parentalcontrol/tm

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4029` | get | `—` | `OwnerListObtainResult` | error 1 |
| `0x402A` | set | `OwnerAddNewParams` | `OwnerListObtainResult` |  |
| `0x402B` | set | ? | `OwnerListObtainResult` |  |
| `0x402C` | set | ? | `OwnerBean` |  |
| `0x402C` | set | `OwnerModifyNameParams` | `OwnerBean` |  |
| `0x402C` | set | `OwnerModifyTimeParams` | `OwnerBean` |  |
| `0x402D` | get | `OwnerObtainParams` | `OwnerObtainResult` |  |
| `0x402E` | set | `OwnerBlockInternetParams` | `OwnerBean` |  |
| `0x402F` | get | `OwnerObtainParams` | `OwnerObtainInsightResult` |  |
| `0x4030` | set | `OwnerBlockWebsiteParams` | `OwnerBean` |  |
| `0x4031` | get | `OwnerObtainParams` | `OwnerObtainInsightHistoryResult` |  |
| `0x4033` | set | `OwnerAddClientParams` | `OwnerBean` |  |
| `0x4034` | set | `OwnerRemoveClientParams` | `OwnerBean` |  |
| `0x4035` | get | `—` | `OwnerDefaultFilterLevelResult` | error 1 |
| `0x403A` | get | `Context context, final OwnerDefaultWebsiteParams` | `OwnerDefaultWebsiteResult` |  |
| `0x4220` | get | `OwnerRemoveInsightsParams` | `Boolean` |  |
| `0x4236` | set | `OwnerBlockWebsiteParams` | `OwnerBean` |  |

## portforwarding

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x40B0` | get | `—` | `PortForwardingListResult` | ✅ |
| `0x40B1` | set | ? | `PortForwardingListResult` |  |
| `0x40B2` | set | ? | `PortForwardingListResult` |  |
| `0x40B3` | set | `PortForwardingIdBean` | `PortForwardingListResult` |  |

## pp

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4385` | get | `—` | `AcceptPpInfo` | — (−3222) |
| `0x4386` | set | `AcceptPpInfo` | `Boolean` |  |

## preamblepuncturing

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4392` | get | `—` | `PreamblePuncturingBean` | — (−3222) |
| `0x4393` | set | ? | `PreamblePuncturingBean` |  |

## quicksetup/repository

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4002` | get | `QsModeParams` | `QsNegotiationResult` |  |
| `0x400A` | get | `—` | `QsLocationResult` | ✅ |
| `0x400B` | set | `QsSlaverTryParams` | `Boolean` |  |
| `0x400C` | get | `QsModeParams` | `InternetBean` |  |
| `0x401F` | set | `QsMasterTryParams` | `Boolean` |  |
| `0x4020` | set | `QsMasterParams` | `QsMasterResult` |  |
| `0x4021` | set | `QsSlaverParams` | `QsSlaverResult` |  |
| `0x4097` | set | `QsSyncConfigParams` | `QsSyncConfigResult` |  |
| `0x4098` | get | `—` | `QsWifiStatusResult` | — (−3222) |
| `0x40A5` | set | `—` | `QsTssSyncResult` |  |
| `0x40AA` | get | `QsReplaceFapParams` | `QsReplaceFapResult` |  |
| `0x4206` | get | `QsHeartBeatParams` | `Boolean` |  |
| `0x4207` | get | `EponymousParams` | `EponymousResult` |  |
| `0x420A` | get | `QsDiscoveredDeviceListParams` | `DiscoveredDeviceListResult` |  |
| `0x420B` | set | `DeviceAliasBatchParams` | `DeviceAliasBatchResult` |  |
| `0x420C` | set | `QsWanParams` | `Boolean` |  |
| `0x4331` | get | `—` | `QsEasyMeshControllerResult` | — (−3222) |
| `0x4332` | set | `—` | `Boolean` |  |
| `0x4333` | set | `—` | `Boolean` |  |
| `0x4334` | get | `—` | `QsEasyMeshAgentBean` | — (−3222) |
| `0x4335` | set | `QsEasyMeshAgentParams` | `QsMasterResult` |  |
| `0x4388` | set | `QsEasyMeshAliasBean` | `QsEasyMeshAliasBean` |  |
| `0x438B` | set | `QsEasyMeshBean` | `Boolean` |  |
| `0x438C` | get | `—` | `QsEasyMeshBean` | — (−3222) |
| `0x438D` | set | `QsEasyMeshBean` | `Boolean` |  |

## rebootschedule

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x42E0` | get | `—` | `RebootScheduleBean` | ✅ |
| `0x42E1` | set | ? | `RebootScheduleBean` |  |

## report

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x40E0` | get | `—` | `f` |  |
| `0x4221` | set | `—` | `Boolean` |  |
| `0x4222` | get | `—` | `MonthlyReportMgrBean` | ✅ |
| `0x4223` | set | ? | `Boolean` |  |

## roaming

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4208` | get | `—` | `FastRoamingBean` | ✅ |
| `0x4209` | set | `FastRoamingBean` | `Boolean` |  |

## routestatic

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4294` | get | `—` | `RouteStaticListResult` | ✅ |
| `0x4296` | set | ? | `RouteStaticRemoveResult` |  |
| `0x4297` | set | `RouteStaticBean` | `RouteStaticListResult` |  |
| `0x4298` | get | `—` | `RouteSystemListResult` | ✅ |
| `0x4299` | set | `RouteStaticBean` | `RouteStaticAddResult` |  |

## sip

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x421D` | get | `—` | `SipAlgBean` | ✅ |
| `0x421E` | set | ? | `SipAlgBean` |  |

## smart/client

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4040` | get | `—` | `IotClientListResult` | ✅ |
| `0x4041` | set | ? | `Boolean` |  |
| `0x4042` | set | ? | `Boolean` |  |
| `0x4043` | set | `ModifyIotDeviceParams` | `Boolean` |  |
| `0x4044` | set | `ScanIotDeviceParams` | `IotClientListResult` |  |
| `0x4045` | get | ? | `IotProductProfileBean` |  |
| `0x4047` | set | ? | `Boolean` |  |
| `0x4048` | set | ? | `Boolean` |  |
| `0x4049` | get | ? | `IotClientListResult` |  |
| `0x404A` | set | `IdentifyIotDeviceParams` | `Boolean` |  |
| `0x404C` | set | `B0,` | `Boolean` |  |
| `0x40A7` | get | `IotTssParams` | `IotTssResult` |  |
| `0x4100` | set | `—` | `d` |  |
| `0x4238` | set | `ModifyIotDeviceParams` | `Boolean` |  |
| `0x42F5` | set | `AccountSyncParam` | `Boolean` |  |
| `0x43AA` | set | `MatterNotifyCommissionParams` | `Boolean` |  |
| `0x43AB` | get | `NotNull MatterFetchCompleteParams` | `MatterFetchCompleteResult` |  |
| `0x43AC` | get | `MatterParingCodeParams` | `MatterParingCodeResult` |  |

## smart/smartaction

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4070` | get | `—` | `OneClickListResult` | ✅ |
| `0x4071` | set | ? | `OneClickSetResultBean` |  |
| `0x4073` | set | ? | `OneClickSceneBean` |  |
| `0x4074` | set | ? | `Boolean` |  |
| `0x4075` | set | ? | `Boolean` |  |
| `0x4076` | set | ? | `OneClickActionBean` |  |
| `0x4077` | set | ? | `Boolean` |  |
| `0x4078` | set | ? | `Boolean` |  |
| `0x4079` | get | `—` | `OneClickHistoryResult` | ✅ |
| `0x407A` | set | ? | `Boolean` |  |
| `0x4080` | get | `—` | `AutomationListResult` | ✅ |
| `0x4082` | set | ? | `AutomationTaskBean` |  |
| `0x4083` | set | ? | `Boolean` |  |
| `0x4084` | set | ? | `Boolean` |  |
| `0x4086` | set | ? | `AutomationTriggerBean` |  |
| `0x4087` | set | ? | `Boolean` |  |
| `0x4088` | set | ? | `Boolean` |  |
| `0x4089` | set | ? | `OneClickActionBean` |  |
| `0x408A` | set | ? | `Boolean` |  |
| `0x408B` | set | ? | `Boolean` |  |
| `0x408C` | get | `—` | `AutomationHistoryResult` | ✅ |
| `0x408D` | set | ? | `Boolean` |  |
| `0x408E` | set | ? | `Boolean` |  |

## smart/space

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4050` | get | `—` | `ObtainSpaceResult` | ✅ |
| `0x4051` | set | `AddSpaceParams` | `Boolean` |  |
| `0x4052` | set | `ModifySpaceParams` | `ObtainSpaceResult` |  |
| `0x4053` | set | `RemoveSpaceParams` | `ObtainSpaceResult` |  |
| `0x4054` | set | `SetupSpaceParams` | `Boolean` |  |

## smart/tss

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x40A8` | get | `—` | `DeviceTssLocalResult` | — (−3222) |
| `0x40A9` | set | `DeviceTssLocalParams` | `DeviceTssLocalResult` |  |
| `0x43BB` | get | `—` | `DeviceTssListResult` | ✅ |

## smartantenna

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x43A0` | get | `—` | `CoverageTypeBean` | ✅ |
| `0x43A1` | set | `CoverageTypeBean` | `CoverageTypeBean` |  |

## smartdhcp

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4092` | get | `—` | `SmartDHCPBean` | ✅ |
| `0x4093` | set | `SmartDHCPBean` | `SmartDHCPBean` |  |

## speednegotiation

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4321` | get | `—` | `SpeedNegotiationBean` | — (−3222) |
| `0x4322` | set | ? | `SpeedNegotiationBean` |  |

## speedtest

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4010` | get | `—` | `SpeedTestBean` | ✅ |
| `0x4011` | set | ? | `Boolean` |  |
| `0x4228` | get | `—` | `SpeedTestServerResult` | ✅ |

## systemtime

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x400E` | set | `SystemTimeBean` | `Boolean` |  |
| `0x427C` | get | `—` | `SystemTimeBean` | ✅ |
| `0x427D` | set | ? | `SystemTimeBean` |  |

## trafficusage

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x40F2` | get | `TrafficUsageInfoParam` | `TrafficUsageInfoResult` |  |
| `0x40F3` | get | `—` | `TrafficUsageSettingBean` | — (−3222) |
| `0x40F4` | set | `TrafficUsageSettingBean` | `Boolean` |  |
| `0x40F5` | get | `TrafficUsageInfoParam` | `TrafficUsageClientInfoResult` |  |
| `0x40F7` | get | `TrafficUsageInfoParam` | `TrafficUsageClientInfoResult` |  |

## upnp

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x424A` | get | `—` | `UPnPBean` | ✅ |
| `0x424B` | set | `UPnPBean` | `UPnPBean` |  |

## usb

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x42B9` | get | `—` | `UsbDeviceListResult` | error 1 |
| `0x42BA` | set | `UsbDevicesEjectParams` | `UsbDevicesEjectResult` |  |
| `0x42BB` | get | `—` | `UsbServerInfoBean` | error 1 |
| `0x42BC` | set | `UsbServerInfoBean` | `Boolean` |  |
| `0x432B` | get | `—` | `TimeMachineListResult` | — (−3222) |
| `0x432C` | set | `TimeMachineParams` | `TimeMachineSettingResult` |  |
| `0x4380` | get | `—` | `ScanTimeBean` | — (−3222) |
| `0x4381` | get | `—` | `UsbDeviceListResult` | — (−3222) |
| `0x4382` | set | `UsbDeviceListEjectParams` | `UsbDevicesEjectResult` |  |
| `0x4383` | get | `—` | `UsbSettingBean` | — (−3222) |
| `0x4384` | set | `UsbSettingBean` | `Boolean` |  |

## vlan

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x405B` | get | `—` | `IPTVMultiWanInfoResult` | — (−3222) |
| `0x405C` | set | `MultiWanInfoParam` | `Boolean` |  |
| `0x405D` | get | `—` | `IPTVMultiWanProfilesListResult` | — (−3222) |
| `0x405E` | set | ? | `IPTVMultiWanProfilesListResult` |  |
| `0x405F` | set | ? | `IPTVMultiWanProfilesListResult` |  |
| `0x4069` | set | ? | `IPTVMultiWanProfilesListResult` |  |
| `0x420D` | get | `—` | `VlanResult` | ✅ |
| `0x420E` | set | `VlanParams` | `VlanBean` |  |

## voip

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x406B` | get | `—` | `VoIPMultiWanInfoResult` | — (−3222) |
| `0x406C` | set | `VoIPProfileInfoBean` | `Boolean` |  |
| `0x406D` | get | `—` | `VoIPMultiWanProfilesListResult` | — (−3222) |
| `0x406E` | set | ? | `VoIPMultiWanProfilesListResult` |  |
| `0x406F` | set | ? | `VoIPMultiWanProfilesListResult` |  |
| `0x4072` | set | ? | `VoIPMultiWanProfilesListResult` |  |
| `0x429A` | get | `—` | `SipInfoBean` | — (−3222) |
| `0x429B` | set | ? | `SipInfoBean` |  |
| `0x42A2` | get | `—` | `EmergencyBean` | error 1 |
| `0x42A3` | set | ? | `EmergencyBean` |  |
| `0x42A4` | set | ? | `EmergencyBean` |  |
| `0x42A5` | get | `—` | `ContactInfoResult` | error 1 |
| `0x42A6` | set | ? | `ContactInfoResult` |  |
| `0x42A7` | set | `ContactRemoveParams` | `ContactInfoResult` |  |
| `0x42A8` | set | ? | `ContactInfoResult` |  |
| `0x42A9` | get | `—` | `PhoneNumberSettingBean` | error 1 |
| `0x42AA` | set | ? | `PhoneNumberSettingBean` |  |
| `0x42AB` | get | `—` | `PhoneNumberResult` | error 1 |
| `0x42AC` | set | `PhoneNumberBean` | `PhoneNumberAddResult` |  |
| `0x42AD` | set | `PhoneNumberBean` | `Boolean` |  |
| `0x42AE` | set | `PhoneNumberRemoveParams` | `Boolean` |  |
| `0x42AF` | get | `—` | `PhoneDeviceResult` | error 1 |
| `0x42B0` | set | ? | `PhoneDeviceResult` |  |
| `0x42B1` | set | `TelephonyDeviceBean` | `Boolean` |  |
| `0x42B2` | get | `VoiceMailListParams` | `VoiceMailListResult` |  |
| `0x42B3` | set | ? | `VoiceMailListResult` |  |
| `0x42B4` | set | `VoiceMailModifyParams` | `Boolean` |  |
| `0x42B5` | set | ? | `VoiceMailListResult` |  |
| `0x42B6` | get | `—` | `VoiceMailSettingBean` | error 1 |
| `0x42B7` | set | ? | `VoiceMailSettingBean` |  |
| `0x42B8` | get | `VoiceDownloadParams` | `VoiceDownloadResult` |  |
| `0x42BD` | get | `CallLogParams` | `CallLogResult` |  |
| `0x42BE` | set | `CallLogRemoveParams` | `CallLogResult` |  |
| `0x42BF` | set | ? | `CallLogResult` |  |
| `0x42D3` | get | `—` | `DectDeviceResult` | error 1 |
| `0x42D4` | set | ? | `DectDeviceResult` |  |
| `0x42D5` | set | ? | `DectDeviceResult` |  |
| `0x42D6` | set | `TelephonyDeviceBean` | `Boolean` |  |
| `0x42D7` | set | `—` | `Boolean` |  |
| `0x42D8` | get | `—` | `DectPairResult` |  |
| `0x42D9` | set | `CallLogModifyParams` | `CallLogResult` |  |
| `0x42DA` | get | `—` | `CallForwardingBean` | error 1 |
| `0x42DB` | set | ? | `CallForwardingBean` |  |
| `0x42DC` | set | ? | `CallForwardingBean` |  |
| `0x42DD` | set | ? | `CallForwardingBean` |  |
| `0x42DE` | get | `—` | `DndBean` | error 1 |
| `0x42DF` | set | ? | `DndBean` |  |
| `0x42E2` | set | ? | `CallBlockingBean` |  |
| `0x42E3` | set | ? | `CallBlockingBean` |  |
| `0x42E4` | set | ? | `CallBlockingBean` |  |
| `0x42E5` | get | `VoiceMailUnreadListParams` | `VoiceMailUnreadListResult` |  |
| `0x42E6` | get | `VoiceMailUnreadListParams` | `CallLogUnreadResult` |  |
| `0x42E7` | set | `DectRemoveParams` | `DectDeviceResult` |  |
| `0x42E8` | get | `—` | `CallBlockingBean` | error 1 |
| `0x42E9` | set | ? | `CallBlockingBean` |  |

## vpn

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4360` | get | `—` | `VPNServerInfoBean` | ✅ |
| `0x4361` | get | `VPNServerBean` | `VPNServerBean` |  |
| `0x4362` | set | ? | `Boolean` |  |
| `0x4363` | set | `VPNServerBean` | `Boolean` |  |
| `0x4364` | set | ? | `Boolean` |  |
| `0x4365` | set | `VPNServerClientDisconnectParams` | `Boolean` |  |
| `0x4366` | set | `VPNServerBean` | `VPNServerAddResult` |  |
| `0x4367` | set | `NotNull final VPNAccountRemoveParams` | `VPNAccountRemoveResult` |  |
| `0x4368` | set | `VPNServerBean` | `Boolean` |  |
| `0x4369` | set | `—` | `Boolean` |  |
| `0x436A` | get | `—` | `VPNCertResult` | error 1 |
| `0x436B` | get | `—` | `WireGuardKeyResult` |  |
| `0x436C` | set | `WireGuardAccountParams` | `Boolean` |  |
| `0x436D` | get | `WireGuardAccountParams` | `WireGuardAccountConfigResult` |  |
| `0x436E` | get | `—` | `AccountBean` | ✅ |
| `0x4370` | get | `—` | `VPNClientInfoBean` | ✅ |
| `0x4371` | set | `NotNull final VPNClientInfoBean` | `Boolean` |  |
| `0x4372` | get | `—` | `ServerListBean` | ✅ |
| `0x4373` | set | `NotNull final ServerSettingBean` | `ServerSettingBean` |  |
| `0x4374` | set | `ServerRemoveParams` | `ServerRemoveResult` |  |
| `0x4375` | set | `Var, ServerSettingBean` | `Boolean` |  |

## wan

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4004` | get | `—` | `WanIPv4Result` | ✅ |
| `0x4005` | set | ? | `IPv4InfoBean` |  |
| `0x4006` | get | `—` | `WanIPv6Result` | ✅ |
| `0x4007` | set | ? | `IPv6InfoBean` |  |
| `0x400C` | get | `—` | `WanInternetStatusResult` | ✅ |
| `0x404E` | get | `—` | `WanIspResult` | — (−3222) |
| `0x404F` | set | ? | `WanIspResult` |  |
| `0x404F` | set | `WanIspResult` | `Boolean` |  |
| `0x4057` | get | `—` | `MultiWanProfilesListResult` | — (−3222) |
| `0x4058` | set | ? | `MultiWanProfilesListResult` |  |
| `0x4059` | set | ? | `MultiWanProfilesListResult` |  |
| `0x405A` | set | ? | `MultiWanProfilesListResult` |  |
| `0x407B` | get | `—` | `MultiWanInfoResult` | — (−3222) |
| `0x407C` | set | `InternetProfileInfoBean` | `Boolean` |  |
| `0x4099` | get | `—` | `CellularWanBean` | — (−3222) |

## wifischedule

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x43C2` | get | `—` | `WifiScheduleBean` | ✅ |
| `0x43C3` | set | ? | `WifiScheduleBean` |  |

## wiredquickmesh

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x40AB` | get | `—` | `WiredQuickMeshBean` | — (−3222) |
| `0x40AC` | set | `WiredQuickMeshBean` | `Boolean` |  |
| `0x40AD` | get | `—` | `WiredDiscoveredDeviceResult` | — (−3222) |

## wireless

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4008` | set | ? | `WirelessInfoBean` |  |
| `0x4009` | get | `—` | `WirelessInfoBean` | ✅ |
| `0x42F0` | get | `—` | `WirelessBandwidthSwitchBean` | ✅ |
| `0x42F1` | set | ? | `WirelessBandwidthSwitchBean` |  |
| `0x42F2` | get | `—` | `BandwidthSwitchGetResult` | ✅ |
| `0x4390` | get | `—` | `WirelessChannelLimitsBean` | ✅ |
| `0x4391` | set | ? | `WirelessChannelLimitsBean` |  |
| `0x43B0` | get | `—` | `WirelessMloInfoBean` | — (−3222) |
| `0x43B1` | set | ? | `WirelessMloInfoBean` |  |
| `0x43B9` | get | ? | `CaptivePortalBean` |  |
| `0x43BA` | set | ? | `CaptivePortalBean` |  |
| `0x43FB` | get | `—` | `WirelessCongestionReliefBean` | — (−3222) |
| `0x43FC` | set | ? | `WirelessCongestionReliefBean` |  |

## wol

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x43F6` | get | `—` | `WolListResult` | — (−3222) |
| `0x43F7` | set | `WolAddParams` | `Boolean` |  |
| `0x43F8` | set | `WolAddParams` | `Boolean` |  |
| `0x43F9` | set | `WolAddParams` | `WolWakeResult` |  |

## workingmode

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x40A0` | get | `—` | `WorkingModeBean` | ✅ |
| `0x40A1` | set | `WorkingModeParams` | `WorkingModeBean` |  |
| `0x40A2` | set | ? | `WorkingModeBean` |  |
| `0x42EA` | get | `—` | `DslBackupBean` | error 1 |
| `0x42EB` | set | `DslBackupBean` | `Boolean` |  |
| `0x43D2` | set | `—` | `Boolean` |  |

## wps

| Opcode | Kind | Params | Result | X20 |
|---|---|---|---|---|
| `0x4215` | get | `—` | `WPSInfoResult` | ✅ |
| `0x4216` | set | ? | `i` |  |
| `0x4216` | set | `V1,` | `i` |  |

