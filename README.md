<div align="center">

<img src="assets/logo.png" alt="ShadowCipher logo" width="180">

# ShadowCipher

**Image steganography lab built with Python, OOP and Streamlit.**
Hide messages and files inside PNG images, extract them again, lock them for one specific person, and learn how to detect them.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![Educational](https://img.shields.io/badge/purpose-educational-27c4ff)

</div>

---

## Overview

ShadowCipher hides data in the **least significant bit (LSB)** of every pixel channel. The image looks unchanged to the eye, but the message travels inside it. The project covers the full cycle: embed, extract, protect, detect and analyse.

It was built as a final lab project for the **OOP in Python** course (Superior University Lahore) and demonstrates inheritance, polymorphism, encapsulation, the Strategy pattern and file handling.

## Screenshots

<table>
<tr>
<td width="50%"><img src="docs/screenshots/home.png" alt="Home"><br><sub><b>Home</b>: one tap to any feature</sub></td>
<td width="50%"><img src="docs/screenshots/menu.png" alt="Menu"><br><sub><b>Two-line menu</b>: opens only when clicked</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/hide.png" alt="Hide"><br><sub><b>Hide</b>: capacity meter and difference map</sub></td>
<td><img src="docs/screenshots/reveal.png" alt="Reveal"><br><sub><b>Reveal</b>: message extracted with checksum</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/detect_clean.png" alt="Detect clean"><br><sub><b>Detect</b>: clean image, score 0</sub></td>
<td><img src="docs/screenshots/detect_stego.png" alt="Detect stego"><br><sub><b>Detect</b>: image with a hidden file, score 98</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/keys.png" alt="Lock and key"><br><sub><b>Lock and key</b>: public-key messaging</sub></td>
<td><img src="docs/screenshots/game.png" alt="Game"><br><sub><b>Find the Secret</b>: X-ray reveals the LSB layer</sub></td>
</tr>
<tr>
<td colspan="2"><img src="docs/screenshots/reports.png" alt="Reports"><br><sub><b>Reports</b>: history of every operation (CSV file handling)</sub></td>
</tr>
</table>

## Features

| Level | Area | What it does |
|---|---|---|
| 1 | **Core engine** | Message header (magic, type, length, CRC32), capacity check, `SequentialLSB`, `Encoder` / `Decoder` |
| 2 | **Security** | Password-seeded `RandomLSB`, password encryption (PBKDF2 + Fernet), public-key **lock and key** (RSA-2048 + Fernet) |
| 3 | **Detection and reports** | LSB plane analyser, chi-square detector, `ReportManager` writing `reports.csv` |
| 4 | **UI and game** | Streamlit interface, JPEG survival test, *Find the Secret* game |

## How it works

1. The message is packed with a header, then turned into bits.
2. Each bit replaces the lowest bit of one colour value (R, G or B).
3. The result is always saved as **PNG**, because JPEG compression destroys LSB data.
4. Reveal reads the header first, checks the CRC32 and returns the message, or a clear error.

Capacity is `width x height x 3 / 8` bytes, minus the 13-byte header.

**Payload header**

| Field | Size | Purpose |
|---|---|---|
| Magic `STEG` | 4 bytes | marks the image as carrying a message |
| Type | 1 byte | 0 = text, 1 = file (bit `0x80` = encrypted) |
| Length | 4 bytes | message length, big-endian |
| CRC32 | 4 bytes | integrity checksum (`zlib.crc32`) |
| Data | rest | the message |

**Lock and key.** The receiver creates a key pair and shares only the *lock* (public key). Anyone can lock a message with it, but only the receiver's *key* (private key) can open it.

## OOP design

| Concept | Where |
|---|---|
| Inheritance | `Message` -> `TextMessage`, `FileMessage`; `Detector` -> `LSBPlaneAnalyzer`, `ChiSquareDetector` |
| Polymorphism | strategies and detectors are used through the same interface |
| Strategy pattern | `EmbeddingStrategy` -> `SequentialLSB`, `RandomLSB` |
| Encapsulation | keys and passwords stay private inside `Cipher`, `LockCipher`, `KeyCipher` |
| File handling | PNG load and save, CSV reports, file payloads, `.pem` key files |

## Project structure

```
ShadowCipher/
├── app.py              # Streamlit shell, menu, theme
├── models.py           # Message classes, ImageFile
├── strategies.py       # EmbeddingStrategy, SequentialLSB
├── codec.py            # Encoder, Decoder
├── secure.py           # RandomLSB, password Cipher
├── keys.py             # LockCipher, KeyCipher
├── detector.py         # Detectors
├── reports.py          # ReportManager
├── test_core.py        # round-trip and security tests
├── views/              # one file per UI area
├── assets/             # logo
├── data/samples/       # demo image
└── docs/screenshots/   # images used in this README
```

## Getting started

```bash
git clone https://github.com/develpoerhaseeb/ShadowCipher.git
cd ShadowCipher
python -m pip install -r requirements.txt
python test_core.py
python -m streamlit run app.py
```

Try it with `data/samples/sample.png`.

## Known limitations

- **Detection is an estimate, not proof.** The chi-square test works on random-looking data such as files or encrypted messages. Short or plain-text messages can pass undetected, because text bits are not random. The demo image in `data/samples` has an unusually clean LSB layer, so detection looks clearer than it would on a real photo.
- **PNG or BMP only.** Sending the image as a normal photo on apps that recompress it will destroy the message. Send it as a *document*.
- **Online deployments** upload images and keys to the server. Use dummy data there.

## Team

| Member | Role |
|---|---|
| **Haseeb** | Project lead, core engine, UI shell |
| **Umair Ahmad** | Strategies, key management, reports and views |
| **Abu Bakar** | Codec, tests, game and documentation |

Development follows a branch workflow: `main` holds stable code, `development` is the integration branch, and each task lives in its own branch (`l1-models-haseeb`) merged through a pull request.

## Ethics

ShadowCipher is an **educational tool**. Use it only on your own images or dummy data. Its purpose is to understand how hidden data works and how to spot it.
