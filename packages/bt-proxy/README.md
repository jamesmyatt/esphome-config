# Bluetooth Proxy

Configuration packages related to ESPHome Bluetooth Proxies

See <https://github.com/esphome/bluetooth-proxies> and <https://github.com/agittins/bermuda/wiki/ESPHome-Configurations>.

These configurations are currently optimised for devices which are dedicated proxies.
Multi-purpose devices might need less aggressive settings.

## Example

```yaml
packages:
 - url: https://github.com/jamesmyatt/esphome-config
   files:
    - packages/bt-proxy/esp32.yaml
   ref: main

esp32_ble_tracker:
 scan_parameters:
  # reduced for stability
  window: 240ms # default 30ms, suggested 300ms
```
