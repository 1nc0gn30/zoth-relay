# Zoth Relay VR & Meta Quest 3S over Tailscale

**Zoth Relay** is now a Zoth-first agent, voice, and live-machine workstation bridge — decoupling from Muse-specific workflows and adding dedicated **Meta Quest 3S VR** + **Pixel 10** live workstation support over private Tailscale HTTPS.

## Live Tailnet Endpoints (`zothos.tailb0828c.ts.net`)
- **Live Desktop Mirror & Remote Input Bridge (`zoth-pill-bridge`):** `https://zothos.tailb0828c.ts.net:8195`
  - `GET /stream.mjpg` — Live KDE Plasma 6 desktop MJPEG stream
  - `GET /api/screen.jpg` — Low-latency single-frame JPEG snapshot
  - `POST /api/input` — Normalized tap/click, trackpad move, scroll, and Bluetooth keyboard typing via `ydotool`
  - `GET /api/telemetry` — Live CPU/RAM/service health across Zoth Pill services
- **Mobile & Wearable AI Relay (`zoth-relay-mobile`):** `http://100.106.132.5:8766`
  - `POST /v1/ask`, `POST /v1/live/token`, `WS /v1/guide/stream`
- **Dedicated Companion APKs (on Tailscale App Hub `:8888`):**
  - `Zoth Relay VR` (`tech.nullai.zothrelay.vr`) — Meta Quest 3S wide spatial workstation + Bluetooth keyboard + live Zoth Pill desktop preview + Zoth Studio / Bot OS / Relay AI deck.
  - `Zoth Pill Capsule` (`tech.nullai.zothpill`) — Mobile Pixel 10 Pro live desktop preview + touch trackpad + capsule switcher.
