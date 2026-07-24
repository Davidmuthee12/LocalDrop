import socket
import os
import shutil
import qrcode
import uvicorn
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse, FileResponse

app = FastAPI(title="LocalDrop")

# Storage directory on your PC
UPLOAD_DIR = os.path.join(os.getcwd(), "transfers")
os.makedirs(UPLOAD_DIR, exist_ok=True)


def get_local_ip():
    """Detect local IPv4 address on the active LAN interface."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Does not actually send data; used to route local interface
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


@app.get("/", response_class=HTMLResponse)
async def get_index():
    """Renders a simple UI on your phone to upload files to PC or download PC files."""
    files = os.listdir(UPLOAD_DIR)

    # Build list of downloadable files
    file_list_html = (
        "".join(
            f'<li><a href="/download/{f}" style="font-size: 1.1rem;">{f}</a></li>'
            for f in files
        )
        if files
        else "<li>No files uploaded yet.</li>"
    )

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>LocalDrop Hub</title>
        <style>
            body {{ font-family: system-ui, sans-serif; padding: 20px; max-width: 500px; margin: auto; background: #121212; color: #fff; }}
            .card {{ background: #1e1e1e; padding: 20px; border-radius: 12px; margin-bottom: 20px; }}
            input[type="file"] {{ display: block; margin: 15px 0; font-size: 1rem; max-width: 100% }}
            button {{ background: #007bff; color: white; border: none; padding: 12px 20px; border-radius: 8px; font-weight: bold; width: 100%; font-size: 1rem; }}
            a {{ color: #4da6ff; text-decoration: none; }}
            ul {{ padding-left: 20px; line-height: 1.8; }}
        </style>
    </head>
    <body>
        <h2> LocalDrop</h2>
        <div class="card">
            <h3>Upload to PC</h3>
            <form action="/upload" enctype="multipart/form-data" method="post">
                <input name="file" type="file" required>
                <button type="submit">Send File to PC</button>
            </form>
        </div>
        <div class="card">
            <h3>Download from PC</h3>
            <ul>{file_list_html}</ul>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Receives binary streams and writes them to the transfers folder."""
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    # Stream file to disk in chunks to avoid blowing up memory for large videos/zips
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return HTMLResponse(
        content=f'<h3>Uploaded "{file.filename}" successfully!</h3><a href="/">Go Back</a>'
    )


@app.get("/download/{filename}")
async def download_file(filename: str):
    """Serve files directly from the PC transfers folder back to the phone."""
    file_path = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(path=file_path, filename=filename)
    return HTMLResponse(content="<h3>File not found.</h3>", status_code=404)


if __name__ == "__main__":
    PORT = 8000
    host_ip = get_local_ip()
    url = f"http://{host_ip}:{PORT}"

    print("\n" + "=" * 50)
    print(f" LocalDrop running at: {url}")
    print(" Scan the QR code below using your phone camera:")
    print("=" * 50 + "\n")

    # Render ASCII QR Code directly inside terminal window
    qr = qrcode.QRCode()
    qr.add_data(url)
    qr.print_ascii(invert=True)

    # Launch server bound to all local network interfaces
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="warning")
