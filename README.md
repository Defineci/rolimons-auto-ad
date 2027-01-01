# Rolimons Auto Ad

A Chrome extension that **automatically posts your [Rolimons](https://www.rolimons.com) trade ad on a schedule**, with a visual item picker, live market announcements, desktop notifications, update detection and a multilingual interface.

> **Unofficial project.** Not affiliated with, endorsed by, or sponsored by Roblox Corporation or Rolimons. See the [disclaimer](#disclaimer).

## Screenshots

| Your offer | Your request |
|---|---|
| ![Add to offer tab](docs/offer.png) | ![Add to request tab](docs/request.png) |
| **Settings** | **Announcements** |
| ![Settings panel](docs/settings.png) | ![Announcements panel](docs/announcements.png) |

<sub>Screenshots show sample data with placeholder pictures.</sub>

## Features

- **Automatic trade ads.** Posts the ad you configure every N minutes (default 30, minimum 15) while Chrome is running.
- **Visual picker modelled on Rolimons.** Item cards with thumbnails, RAP, Value and Projected/Rare badges. Two tabs, just like the site: *Add to offer* and *Add to request*, including Rolimons' own tag images (Any, Demand, Rares, RAP, Wishlist, Robux, Upgrade, Downgrade, Adds, Projecteds).
- **Account auto-detection.** Finds the Roblox account you are logged into and loads your limited inventory with one click (or type a username manually).
- **Hold-aware inventory.** Items you traded recently (on hold) are shown as such and cannot be added to an offer; the inventory refreshes itself when you open the popup.
- **Open items on the web.** Hover an item card to open it on Rolimons or Roblox; hover a slot in your ad and click the arrow.
- **Inventory worth.** Total Value (RAP for items without a Value), total RAP and number of limiteds.
- **Ad preview ticket.** Shows both sides of your ad with totals and a live countdown to the next post.
- **Announcements.** A bell with an unread counter, an attention-grabbing banner, a toolbar icon that changes when something new arrives, and optional desktop notifications. Every type can be switched on or off separately (see [Announcements](#announcements-and-notifications)).
- **Update detection.** The extension checks this repository's latest release and announces new versions.
- **7 languages.** English, Türkçe, Español, Português, Deutsch, Français and Bahasa Indonesia. The language follows your browser automatically, falls back to English, and can be changed in the settings.

## Requirements

- A Chromium-based browser that supports Manifest V3 (Chrome, Edge, Brave, ...).
- You must be **logged in to [rolimons.com](https://www.rolimons.com)** (and have verified your account there) and to **[roblox.com](https://www.roblox.com)** in the same browser profile.

## Installation

### Windows (recommended, updates itself)

1. Download [**RolimonsAutoAd-Setup.cmd**](https://github.com/Defineci/rolimons-auto-ad/releases/latest/download/RolimonsAutoAd-Setup.cmd) and double-click it. Windows may warn that the publisher is unknown: choose **More info > Run anyway** (or **Run**). No admin rights are needed.
2. Open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and paste the folder path the installer copied to your clipboard (`%USERPROFILE%\RolimonsAutoAd\extension`).

That's all. New versions are downloaded by a scheduled task and the extension reloads itself.

### Other systems (manual)

Download the [latest release zip](../../releases/latest), extract it and load that folder with **Load unpacked**. To update, extract the new zip over it and press reload.

## Getting started

1. Make sure you are logged in to Rolimons and Roblox in this browser.
2. Click the extension icon. On first launch it detects your Roblox account and loads your limiteds. If detection fails, type your username and press **Load**, or press **My account** to try again.
3. **Add to offer** tab: click up to **4** items from your inventory (the empty **+** slots on the left jump to the right tab for you).
4. **Add to request** tab: pick up to **4** items from the catalog and/or tags. Items and tags share the same four slots, as on Rolimons.
5. Choose the interval (minutes between ads, minimum 15).
6. Press **Start**. The first ad is posted immediately and then on schedule. **Send now** posts once, which is handy for testing.

Your selection is saved, so you only have to set it up once. The extension keeps posting in the background as long as Chrome is running; you can close the popup.

> Rolimons enforces a cooldown of 15 minutes between ads and a daily limit of 55 ads. At the default 30 minutes you post 48 ads per day.

## Announcements and notifications

Click the bell to see announcements, or the sliders icon to open the settings. Each type has two independent switches: **Announcement** (show it in the extension) and **Notification** (also show a desktop notification). You can therefore receive announcements without notifications.

| Type | When it fires |
| --- | --- |
| **New accessory** | Roblox adds a new accessory to the catalog, limited or not. Many limiteds first go on sale as normal items. |
| **Became limited** | An item newly appears in Rolimons' limited list. |
| **Cheap listing deals** | A limited is listed at least *X*% below its RAP (default 10%, with a minimum RAP filter, default 100). Both are adjustable. |
| **Ad problems** | An ad could not be posted, for example because your Rolimons login expired. |
| **App updates** | A new version of this extension is released here. |

On the first run the extension records what already exists as the baseline, so you are only notified about *new* things afterwards.

## Language

The interface language is detected from your browser's language. If it is not one of the supported languages the extension uses English. You can change it any time in **Settings > Language**.

## Updating

With the Windows installer there is nothing to do: the scheduled task **RolimonsAutoAdUpdate** checks the latest release every 10 minutes using the `curl` and `tar` tools built into Windows, replaces the files without showing a window, and the extension reloads itself and announces the new version. The task starts the updater through Windows Script Host (VBScript), which Microsoft plans to turn off by default in Windows releases from 2027.

To uninstall, remove the extension in `chrome://extensions`, run `schtasks /delete /tn RolimonsAutoAdUpdate /f` and delete the `%USERPROFILE%\RolimonsAutoAd` folder.

## Permissions and privacy

| Permission | Why it is needed |
| --- | --- |
| `storage` | Saves your selection, settings and announcements locally. |
| `alarms` | Schedules ad posting and the background checks. |
| `cookies` | Only to check that the `_RoliVerification` cookie exists (i.e. that you are logged in to Rolimons). Its value is never read or stored. |
| `notifications` | Optional desktop notifications. |
| `favicon` | Showing the Rolimons and Roblox logos on the item card links. |
| `api.rolimons.com`, `www.rolimons.com` | Posting ads, item data, deals feed, inventory data, tag images. |
| `users.roblox.com`, `www.roblox.com` | Detecting which Roblox account is logged in. |
| `thumbnails.roblox.com` | Item and avatar images. |
| `catalog.roblox.com` | Detecting new accessories. |
| `api.github.com` | Checking for new releases of this extension. |

Everything runs locally in your browser. There is no server, analytics or tracking. Requests to Rolimons and Roblox are made by your browser with your own session; the extension never sees your password or session cookie values.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| "Manifest file is missing or unreadable" when loading | You selected the wrong folder. Select the folder that directly contains `manifest.json` (the `extension` folder if you cloned the repo). |
| "Not logged in to Rolimons" | Log in at rolimons.com in the same browser profile, then press *Send now*. |
| Status says the cooldown has not passed (400) | Normal if you posted less than 15 minutes ago. It can also mean the selected items are not in your inventory. |
| Account not detected | Log in at roblox.com, then press **My account**, or type your username and press **Load**. |
| Inventory is private | Make your inventory public in Roblox privacy settings. |
| No limiteds found | Rolimons may not have scanned your profile yet. Visit your Rolimons profile once and retry. |
| An item shows "On hold" | It was traded recently and Rolimons reports it as on hold. It becomes available again by itself; reopen the popup to refresh. |
| Images are blank | They load from Roblox and appear a moment after the list. Retry if you were offline. |
| No desktop notifications | Check that notifications are allowed for Chrome in your operating system (for example Windows Focus Assist). |
| No update announcements | The repository must be public and have at least one release. |

## Development

```
extension/            the Chrome extension (Manifest V3)
  manifest.json
  background.js       service worker: ad posting, watchers, announcements, update check
  popup.html / .js    the popup UI
  i18n.js             translations and language detection
  config.js           GitHub repository used for update checks
  icons/  fonts/      binary assets (generated by the release workflow)
scripts/make_icons.py generates the icons
.github/workflows/release.yml
```

There is no build step. Load the `extension` folder unpacked and reload it after changing code.

**Binary assets.** The icons are generated by `scripts/make_icons.py`. The font is [Unbounded](https://fonts.google.com/specimen/Unbounded) (SIL Open Font License 1.1), fetched from the `@fontsource-variable/unbounded` npm package. The release workflow generates and commits both on its first run if they are missing.

**Releasing:** bump `version` in `extension/manifest.json` and push to `main`. The *Release* workflow builds `rolimons-auto-ad-vX.Y.Z.zip` from the `extension` folder and publishes a GitHub Release. It does nothing if that version is already released.

**Adding a language:** open `extension/i18n.js`, add the language to `LANGS`, copy the `en` block in `STR`, translate the values (keep the `{placeholders}` as they are) and add it under the new language code. Pull requests are welcome.

## Contributing

Issues and pull requests are welcome, especially new or improved translations.

## Disclaimer

This project is not affiliated with Roblox Corporation or Rolimons. It automates actions on a third-party website using your own account. Automation may be restricted by the terms of the services involved, so read their rules and use the tool responsibly and at your own risk. The software is provided "as is", without warranty of any kind.

## License

[MIT](LICENSE). The bundled Unbounded font is licensed under the SIL Open Font License 1.1.
