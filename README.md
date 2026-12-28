# Refoss Cloud for Home Assistant (multi-outlet fork)

This is a fork of [flo1990m/refoss-cloud](https://github.com/flo1990m/refoss-cloud), an unofficial Home Assistant integration for Refoss smart plugs. It adds support for multi-outlet power strips such as the MSS425F: each outlet gets its own switch, named as in the Refoss app.

The integration itself (login, cloud connection, sensors) is the work of [flo1990m](https://github.com/flo1990m). This fork is based on version 1.0.11 and only adds what is listed below. The same changes are proposed to the original project in [pull request 3](https://github.com/flo1990m/refoss-cloud/pull/3).

> This project is not affiliated with, endorsed by, or supported by Refoss. It relies on undocumented cloud endpoints observed from the official Refoss application, so Refoss may change them at any time.

## What this fork adds

| | Original 1.0.11 | This fork 1.2.0 |
|---|---|---|
| Switches on an MSS425F | 1 (main switch only) | 6 (main, 4 outlets, USB) |
| Outlet names | None | Names set in the Refoss app |
| Switching from the Refoss app (MSS425F) | Seen at the next poll, up to 60 s later | Seen immediately through MQTT push |
| Single-outlet plugs | 1 switch | 1 switch, no change |

On a power strip, the entities are:

- "Main", the switch that the original integration already creates. It keeps its unique ID, so existing automations still work.
- One switch per outlet, with the name set in the Refoss app. If an outlet has no name, it is called "Outlet 1", "Outlet 2" and so on.
- One switch for the USB ports, also with the name set in the app, or "USB" if it has none.

When you rename an outlet in the Refoss app, Home Assistant picks up the new name within a few minutes. The entity ID does not change.

The default names follow the Home Assistant language (English, French or German). In French, for example: "Général", "Prise 1", "USB".

## Tested devices

| Model | Outlets | Tested by |
|---|---|---|
| MSS425F (hardware 3.0.0, firmware 3.1.4) | 4 + USB | This fork |
| MSS210, MSS301, MSS310 | 1 | Original project, not retested here |

The MSS425F does not report power or energy through this integration: its power, voltage, current and energy sensors stay unavailable.

Other multi-outlet models should get one switch per outlet too, because the outlet list comes from the Refoss cloud. For example, the MSS620 is listed with 2 outlets, but it has not been tested. Reports are welcome in the [issues of this fork](https://github.com/stephane-pollina/refoss-cloud/issues).

## Features from the original project

- Refoss account login through the Home Assistant UI, including two-factor authentication (2FA/MFA)
- Automatic refresh of rejected session tokens, and reauthentication when the password is no longer accepted
- Credential reconfiguration without removing the existing entry
- Discovery of the devices on the account, including those added later
- Cloud ON/OFF control, with MQTT push updates
- Connectivity binary sensor
- Power, voltage, current and daily energy on compatible devices
- Diagnostics with sensitive identifiers redacted

### Cloud control

Control goes through the Refoss cloud, not the local network. One Home Assistant instance can manage plugs in several homes, without a VPN or port forwarding. Each plug must be online and linked to the Refoss account configured in the integration. A plug that is offline or disconnected from the cloud cannot be controlled.

## Installation with HACS

1. Open HACS in Home Assistant.
2. Add `https://github.com/stephane-pollina/refoss-cloud` as a custom repository.
3. Select category **Integration**.
4. Install **Refoss Cloud**.
5. Restart Home Assistant completely.
6. Go to **Settings → Devices & services → Add integration**.
7. Search for **Refoss Cloud** and enter your Refoss account credentials.

### Switching from the original integration

Both versions use the same integration domain (`refoss_cloud`) and the same folder, so only one can be installed at a time. The configuration entry and the existing entity IDs are kept. On a power strip, the existing switch is now displayed as "Main" and the outlet switches are added next to it.

## Manual installation

Copy the folder:

`custom_components/refoss_cloud`

into your Home Assistant `/config/custom_components/` directory, then restart Home Assistant completely.

## Notes

- A full Home Assistant restart is recommended after upgrading the integration. Reloading the config entry alone may not reload changed Python files.
- Electricity sensors are only available on devices that answer the Refoss electricity namespace.
- `power_display` is exposed as an attribute on compatible switch entities, for example for use in a Tile card with `state_content: power_display`.
- The login flow, including authenticator-app MFA, has been tested with a Refoss account in France. Feedback from other regions is useful.

## Example Tile card with live power

```yaml
type: tile
entity: switch.chauffe_eau
name: Chauffe-eau
vertical: false
state_content: power_display
features_position: inline
icon: mdi:water-boiler
features:
  - type: toggle
grid_options:
  columns: 12
  rows: 1
```

## Privacy and security

The account email and password, plus the session credentials returned by Refoss (account key and access token), are stored locally in the Home Assistant config entry. They are sent only to the Refoss cloud endpoints used by the integration. The one-time MFA code is used only during sign-in and is never stored. Keep Home Assistant backups private because they may contain these credentials and session values.

The integration contains an application-level signing constant extracted from the official app. This is not a per-user secret.

## Updating account credentials manually

Open the Refoss Cloud integration entry in Home Assistant, choose **Reconfigure**, then enter the account email and current password. The credentials are verified against Refoss before the existing config entry is updated. If MFA is enabled, Home Assistant also asks for the current verification code. The same Refoss account must be used to preserve the devices and entity IDs.

## Authentication recovery

The integration automatically requests a fresh Refoss session when the cloud rejects an expired token, then retries the affected request once. If Refoss no longer accepts the saved password, Home Assistant opens a reauthentication flow. Enter the account password again; the existing integration entry, devices, and entity IDs are kept.

## Updating

When updating through HACS, restart Home Assistant completely after installation. Existing config entries and entity IDs are kept because the integration domain and unique IDs remain unchanged.

See `CHANGELOG.md` for release notes.

## Support / bug reports

For anything about power strips or outlet names, open an [issue on this fork](https://github.com/stephane-pollina/refoss-cloud/issues). Please include:

- Home Assistant version
- Refoss device model
- hardware/firmware version if known
- relevant Home Assistant logs

Do **not** post your Refoss email address, password, token, key, user ID, or device UUID publicly.

## Credits and license

Original integration by [flo1990m](https://github.com/flo1990m/refoss-cloud). Multi-outlet support by [stephane-pollina](https://github.com/stephane-pollina), written with Claude Code. Distributed under the MIT license, see `LICENSE`.
