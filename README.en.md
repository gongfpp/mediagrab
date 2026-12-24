# MediaGrab

[简体中文](README.md) | English

A Chrome extension plus a local helper service: click once on a video page and the video downloads. No guessing which of dozens of m3u8 streams is the one you are watching.

<p align="center">
  <img src="docs/screenshots/home.png" width="380" alt="MediaGrab popup: current-tab detection, download this page's video, copy direct link, download mode and quality settings" />
</p>

- **Browser download first.** When a page exposes a single-file direct link (e.g. progressive MP4 on X), the extension hands it to Chrome's own downloader. No background process, progress in the download bar you already know, and download-manager extensions can take over.
- **yt-dlp only when needed.** Pages without a direct link (split audio/video streams like YouTube or Bilibili) fall back to [yt-dlp](https://github.com/yt-dlp/yt-dlp): highest quality, segments fetched, audio merged with ffmpeg.
- **Handles self-made streams.** Sites like Telegram Web generate media streams inside the page at runtime. Fetching from an isolated world just 302s to a CDN and gets nothing; MediaGrab requests from the page's MAIN world so the request actually reaches the service worker.
- **Errors in plain language.** "Network hiccup, just retry" and "your proxy is down, retrying won't help" are different problems, and the panel tells them apart.

## Quick start (macOS)

Prerequisites: macOS, Node >= 20, Python >= 3.8, plus:

```bash
brew install yt-dlp ffmpeg
```

Install:

```bash
git clone https://github.com/gongfpp/mediagrab.git
cd mediagrab
./install.sh
```

The script generates your own extension key locally, deploys the local helper, registers it with Chromium-based browsers, and runs a protocol self-check. **The private key is generated on your machine**; the repo contains nobody's keys.

Then load the extension once: open `chrome://extensions`, enable Developer mode, choose "Load unpacked" and select the `extension/` directory. Click the extension icon; "Connected" means you are done.

## How it works

Extensions cannot run commands, so MediaGrab uses Chrome's official native messaging: the extension talks to a local stdio helper process. Long jobs fork a detached child process and return a job ID immediately, so downloads keep running even if you close the browser. Bytes for self-made streams are pulled in the page world (see above).

Built-in site rules: X / Twitter, YouTube, Bilibili, Vimeo, Instagram, TikTok, Weibo, Douyin, Twitch, Reddit, Facebook, Dailymotion, Bilibili Live. Pages with a direct-link `<video>` element get a button even if they are not on the list, and yt-dlp itself supports 1800+ sites.

## Notes

- For personal use only. Respect the terms of service and copyright rules of the sites you access.
- Depends on yt-dlp (GPL-3.0) and ffmpeg; check their licenses before installing.
- Some sites need a logged-in session: the helper can read cookies from your browser (Chrome by default). Cookies stay on your machine and are never uploaded.
- Uninstall with `./uninstall.sh`, then remove the extension in `chrome://extensions`.

## License

MIT + NO CLAUDE License (MITNC-1.0): MIT-style terms for everyone except Anthropic and its Claude systems. See [LICENSE](LICENSE).
