# LocalDrop

A lightweight, zero-dependency, zero-cloud local file transfer web server written in Python. Built as a quick and reliable alternative to AirDrop or USB transfers over LAN.

---

## Purpose

LocalDrop enables instant bidirectional file transfers between a host PC and any local device (mobile phones, tablets, or other PCs) connected to the same Wi-Fi network. No app installations or USB connections are required.

---

## Architectural Design

```text
+-----------------+                      +-------------------+
|     Host PC     |                      |   Mobile / Device |
|  (FastAPI server| <--- Local Wi-Fi ---> | (Standard browser)|
|   + QR console) |                      +-------------------+
+-----------------+
```

1. **Host setup:** Launches a lightweight FastAPI web server bound to the host's active LAN interface (`0.0.0.0`).
2. **Device connection:** Dynamically generates and prints an ASCII QR code in the host terminal pointing to the local IP URL.
3. **Transfer mechanism:**
   - **Upload (Device → PC):** HTML `multipart/form-data` streamed directly to the `./transfers/` directory on disk.
   - **Download (PC → Device):** Serves stored files via binary HTTP streams.

---

## Required Libraries

| Library            | Role                                                                    |
| :----------------- | :---------------------------------------------------------------------- |
| `fastapi`          | High-performance Web API framework handling routing and file transfers. |
| `uvicorn`          | ASGI server implementation to serve the FastAPI application.            |
| `python-multipart` | Stream-parser for `multipart/form-data` uploads.                        |
| `qrcode`           | Terminal-native ASCII QR code generator for connection pairing.         |

---

## Quick Start

1. **Install dependencies:**

   ```bash
   pip install fastapi uvicorn python-multipart qrcode
   ```

2. **Run the server:**

   ```bash
   python app.py
   ```

3. **Transfer:** Scan the terminal QR code with your phone and start transferring files.
