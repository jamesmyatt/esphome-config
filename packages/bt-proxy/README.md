# Bluetooth Proxy

Configuration packages related to ESPHome Bluetooth Proxies

See <https://github.com/esphome/bluetooth-proxies> and <https://github.com/agittins/bermuda/wiki/ESPHome-Configurations>.

Note that ESPHome has implemented WiFi/BLE software co-existence since 2025.5.0
and dynamic scan windows since 2026.8.0.

These configs are optimised for devices which are primarily Bluetooth Proxies.

## Example

```yaml
packages:
 - url: https://github.com/jamesmyatt/esphome-config
   files:
    - packages/bt-proxy/esp32.yaml
   ref: main

logger:
 baud_rate: !remove  # re-enable logging over UART
```

## Known issues

As of December 2026,
an ESP-IDF bug can make all new BLE connections fail until the device reboots
with BLE 5.0 features enabled (`CONFIG_BT_BLE_50_FEATURES_SUPPORTED`)
alongside the bluetooth proxy.
Starting with 2026.12.0, ESPHome rejects this combination.
See [PR #23548][PR-23548] for details.

[PR-23548]: https://github.com/esphome/esphome/pull/23548
