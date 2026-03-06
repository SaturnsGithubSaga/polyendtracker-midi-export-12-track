# 🎹 Polyend Tracker to MIDI Converter (12-Track / Chord FX Edition)

> 🤖 **Context:** This is a specialized fork designed to run as a Docker Container with a Web Interface. It translates Polyend Tracker project files (`.mt`) and pattern files (`.mtp`) into standard MIDI files (`.mid`).
> 
> The original architecture was created by [DataGreed](https://github.com/DataGreed/polyendtracker-midi-export).

## 👽 Disclaimer: AI-Assisted Development ("Vibecoding")
This project is a result of **Vibecoding**.
* **The Code:** All patches, Docker configurations, and the web interface were written by Google Gemini (Pro model).
* **The Maintainer:** A musician fond of the original tool who stepped in to help fix it, combining domain knowledge with AI collaboration.
* **The Process:** The Maintainer provided the crash logs, hex data reverse-engineering, and workflow context. The AI analyzed the stack traces, mapped the payloads, and generated the patches. 

*If the code looks unconventional, blame the AI. If it works perfectly, credit the collaboration.*

## 🚀 Key Features & Fixes
* **12-Track & Legacy Support:** Fully compatible with modern Polyend Tracker 12-track firmware payloads (`0x2428` offsets), featuring dynamic backward compatibility for legacy 8-track projects and mixed-firmware `.mtp` archives.
* **Polyphonic Chord FX Translation:** Accurately parses the internal Chord FX (Type ID `0x0E`) and generates simultaneous multi-note MIDI arrays for perfect polyphony.
* **Dynamic Naming Output:** Automatically strips your original `.zip` or `.mtp` extension and outputs a cleanly formatted `[filename]_convertedmidi.zip`.
* **Fix (FW 1.6+ Headers):** Updated the file header check to support newer firmware payload sizes.
* **Fix (Orphan Note-Offs):** Patched the `midiutil` library to prevent `IndexError` crashes caused by patterns starting with Note-Offs on all tracks (common in sample-choking tracking workflows).

## 🛠️ Usage

### Option 1: Docker (Recommended)
You can run this locally on any machine with Docker (like a Synology NAS).

```bash
sudo docker build -t polyend_tracker_image .
sudo docker run -d -p 8501:8501 --name polyend_converter polyend_tracker_image
```
Access the web interface at http://localhost:8501. Upload your zipped project folder to generate and download the .mid conversions.

### Option 2: Deploy to Cloud
You can host this for free on Render.com (for personal use or sharing).
[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

## 📜 Credits & License
* **Original Tool:** Created by [DataGreed](https://github.com/DataGreed/polyendtracker-midi-export).
* **Maintenance & Dockerization:** SaturnsGithubSaga.
* **Documentation:** Deep technical documentation for the `.mtp` hex structure is located in `docs/TRACKER_MTP_SPECS.md`.

This project is open-source and follows the license of the original repository.