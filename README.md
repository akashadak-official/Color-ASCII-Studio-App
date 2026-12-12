<img width="1918" height="1013" alt="Screenshot 2026-12-12 185924" src="https://github.com/user-attachments/assets/6392e588-8e4e-480f-8315-836be95a9810" />
<img width="1918" height="1022" alt="Screenshot 2026-12-12 185843" src="https://github.com/user-attachments/assets/c57dd51a-8aca-42d6-b015-d61bbafffd28" />
# Color ASCII Studio (Desktop App)

A standalone dark-themed desktop application built with **CustomTkinter**, **tkinterdnd2**, and **Pillow**. Drop any image straight from your file manager onto the window to generate full-color ASCII art, preview it live, and export via your OS's native **Save As** dialog.

## Features

- **Native Window & Dark UI**: Runs as a dedicated desktop app with no browser or local server required.
- **Window-Wide Drag-and-Drop**: Drag an image directly from File Explorer anywhere onto the window, or use the **Select Image...** button.
- **Non-Blocking Rendering**: Runs the Pillow conversion in a background thread so the window stays responsive while rendering high-column images.
- **Live Parameter Controls**: Fine-tune **Columns (Width)** (`40–250`, default `135`) and **Brightness** (`0.5–3.0`, default `1.8`).
- **Native "Save As" Dialog**: Choose any destination folder, filename, and format (`.PNG`, `.JPG`, `.WEBP`, `.BMP`, or plain `.TXT`).
- **Output Metadata**: Displays the loaded filename, final pixel resolution, and total character count in the sidebar.

## Project Structure

```text
color-ascii-app/
├── main.py                 # CustomTkinter desktop UI, drag-and-drop, threading, and Save As dialog
├── ascii_engine.py         # Pillow color ASCII rendering engine
└── requirements.txt        # Python dependencies (customtkinter, tkinterdnd2, pillow)
```

## How the Engine Works

1. Loads the image in `RGBA` mode and composites it over a black `RGB` canvas (handling both transparent PNGs and opaque JPGs without alpha errors).
2. Resizes to `w` columns (default `135`) and computes `h = int(height / width * w * 8 / 14)` to maintain proper aspect ratio.
3. Applies brightness enhancement (default `1.8x`) and maps grayscale pixel values to the character ramp `" .:-+*#%@"`.
4. Draws each character in its original boosted RGB color on an `8 × 14 px` grid using **Consolas Bold** (`consolab.ttf`, with automatic monospace fallbacks).

## Prerequisites

- Python 3.9 or higher (with Tkinter included)
- Windows 10/11 (also compatible with macOS and Linux)

## Installation & Setup

1. **Clone the repository**
   ```bash
   git clone [https://github.com/akashadak-official/color-ascii-app.git](https://github.com/akashadak-official/color-ascii-app.git)
   cd color-ascii-app
   ```

2. **Create and activate a virtual environment (recommended)**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the application**
   ```bash
   python main.py
   ```

## Usage

1. Launch the window and drag any image (`.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`) onto it—or click **Select Image...**.
2. The Color ASCII preview renders automatically in the right panel.
3. Adjust **Columns (Width)** or **Brightness** in the left sidebar and click **Regenerate Preview**.
4. Click **Save As...**, choose your folder and file type (`.png`, `.jpg`, `.webp`, `.bmp`, or `.txt`), and save.

## Troubleshooting

- **`tkinterdnd2` import or Tk error on Windows**: Make sure you are using a standard Python installer from python.org (which bundles Tk/Tcl) rather than a minimal/headless Python build.
- **Blurry or missing font**: On Windows, the app uses `consolab.ttf` (Consolas Bold) from system fonts. On Linux, install `fonts-dejavu` if the fallback font looks too small.

## Tech Stack

- **GUI**: CustomTkinter, tkinterdnd2
- **Image Processing**: Pillow (PIL)
- **Concurrency**: Python `threading`
