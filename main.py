import os
import threading
from tkinter import filedialog, messagebox
import customtkinter as ctk
from tkinterdnd2 import DND_FILES, TkinterDnD
from ascii_engine import generate_color_ascii

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ColorAsciiApp(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self):
        super().__init__()
        self.TkdndVersion = TkinterDnD._require(self)

        self.title("Color ASCII Studio")
        self.geometry("1080x680")
        self.minsize(850, 560)

        self.current_image_path = None
        self.output_image = None
        self.output_text = ""
        self.preview_ctk_image = None

        self._build_ui()

        # Enable drag-and-drop across the entire window
        self.drop_target_register(DND_FILES)
        self.dnd_bind("<<Drop>>", self.on_drop)

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Left Sidebar (Controls) ---
        sidebar = ctk.CTkFrame(self, width=290, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar, text="Color ASCII Studio", font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(22, 4), padx=20, anchor="w")

        ctk.CTkLabel(
            sidebar, text="Drag & drop an image anywhere", text_color="gray", font=ctk.CTkFont(size=12)
        ).pack(pady=(0, 18), padx=20, anchor="w")

        # Manual file picker button
        self.select_btn = ctk.CTkButton(sidebar, text="Select Image...", height=38, command=self.select_file)
        self.select_btn.pack(fill="x", padx=20, pady=(0, 18))

        # Width slider
        self.width_label = ctk.CTkLabel(sidebar, text="Columns (Width): 135")
        self.width_label.pack(padx=20, anchor="w")
        self.width_slider = ctk.CTkSlider(sidebar, from_=40, to=250, number_of_steps=210, command=self._on_width_change)
        self.width_slider.set(135)
        self.width_slider.pack(fill="x", padx=20, pady=(4, 16))

        # Brightness slider
        self.bright_label = ctk.CTkLabel(sidebar, text="Brightness: 1.8")
        self.bright_label.pack(padx=20, anchor="w")
        self.bright_slider = ctk.CTkSlider(sidebar, from_=0.5, to=3.0, number_of_steps=25, command=self._on_bright_change)
        self.bright_slider.set(1.8)
        self.bright_slider.pack(fill="x", padx=20, pady=(4, 20))

        # Regenerate button
        self.render_btn = ctk.CTkButton(
            sidebar, text="Regenerate Preview", height=38, state="disabled", command=self.start_render
        )
        self.render_btn.pack(fill="x", padx=20, pady=(0, 12))

        # Save As button
        self.save_btn = ctk.CTkButton(
            sidebar,
            text="Save As...",
            height=40,
            fg_color="#16a34a",
            hover_color="#15803d",
            state="disabled",
            command=self.save_as,
        )
        self.save_btn.pack(fill="x", padx=20, pady=(12, 10))

        # Status & metadata at bottom of sidebar
        self.meta_label = ctk.CTkLabel(
            sidebar, text="No image loaded", text_color="gray", justify="left", wraplength=240
        )
        self.meta_label.pack(side="bottom", pady=20, padx=20, anchor="w")

        # --- Right Area (Preview Canvas) ---
        preview_frame = ctk.CTkFrame(self, fg_color="#000000", corner_radius=12)
        preview_frame.grid(row=0, column=1, sticky="nsew", padx=18, pady=18)
        preview_frame.grid_rowconfigure(0, weight=1)
        preview_frame.grid_columnconfigure(0, weight=1)

        self.preview_label = ctk.CTkLabel(
            preview_frame,
            text="Drop an image here\nor click 'Select Image...'",
            font=ctk.CTkFont(size=16),
            text_color="#9ca3af",
        )
        self.preview_label.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)

    def _on_width_change(self, value):
        self.width_label.configure(text=f"Columns (Width): {int(value)}")

    def _on_bright_change(self, value):
        self.bright_label.configure(text=f"Brightness: {value:.1f}")

    def on_drop(self, event):
        files = self.tk.splitlist(event.data)
        if files:
            self.load_image(files[0])

    def select_file(self):
        path = filedialog.askopenfilename(
            title="Select an Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.webp *.bmp"), ("All Files", "*.*")],
        )
        if path:
            self.load_image(path)

    def load_image(self, path: str):
        if not os.path.isfile(path):
            return
        self.current_image_path = path
        self.render_btn.configure(state="normal")
        self.start_render()

    def start_render(self):
        if not self.current_image_path:
            return

        self.render_btn.configure(state="disabled")
        self.save_btn.configure(state="disabled")
        self.preview_label.configure(image="", text="Rendering Color ASCII...")
        self.meta_label.configure(text="Processing...")

        width = int(self.width_slider.get())
        brightness = round(self.bright_slider.get(), 1)

        threading.Thread(
            target=self._render_worker,
            args=(self.current_image_path, width, brightness),
            daemon=True,
        ).start()

    def _render_worker(self, path: str, width: int, brightness: float):
        try:
            out_img, ascii_txt, total_chars = generate_color_ascii(path, width=width, brightness=brightness)
            self.after(0, lambda: self._on_render_done(out_img, ascii_txt, total_chars))
        except Exception as exc:
            self.after(0, lambda: self._on_render_error(str(exc)))

    def _on_render_done(self, out_img, ascii_txt: str, total_chars: int):
        self.output_image = out_img
        self.output_text = ascii_txt

        # Fit preview nicely inside the right panel while preserving aspect ratio
        max_w, max_h = 720, 600
        scale = min(max_w / out_img.width, max_h / out_img.height, 1.0)
        disp_size = (max(1, int(out_img.width * scale)), max(1, int(out_img.height * scale)))

        self.preview_ctk_image = ctk.CTkImage(light_image=out_img, dark_image=out_img, size=disp_size)
        self.preview_label.configure(image=self.preview_ctk_image, text="")

        filename = os.path.basename(self.current_image_path)
        self.meta_label.configure(
            text=f"File: {filename}\nOutput: {out_img.width} × {out_img.height} px\nCharacters: {total_chars:,}"
        )
        self.render_btn.configure(state="normal")
        self.save_btn.configure(state="normal")

    def _on_render_error(self, error_msg: str):
        self.preview_label.configure(text=f"Failed to render:\n{error_msg}")
        self.meta_label.configure(text="Error")
        self.render_btn.configure(state="normal")

    def save_as(self):
        if self.output_image is None:
            return

        base_name = os.path.splitext(os.path.basename(self.current_image_path))[0]
        save_path = filedialog.asksaveasfilename(
            title="Save Color ASCII As",
            initialfile=f"{base_name}_ascii",
            defaultextension=".png",
            filetypes=[
                ("PNG Image", "*.png"),
                ("JPEG Image", "*.jpg"),
                ("WebP Image", "*.webp"),
                ("BMP Image", "*.bmp"),
                ("Plain Text ASCII", "*.txt"),
            ],
        )
        if not save_path:
            return

        ext = os.path.splitext(save_path)[1].lower()
        try:
            if ext == ".txt":
                with open(save_path, "w", encoding="utf-8") as f:
                    f.write(self.output_text)
            elif ext in (".jpg", ".jpeg"):
                self.output_image.save(save_path, format="JPEG", quality=95)
            elif ext == ".webp":
                self.output_image.save(save_path, format="WEBP", quality=95)
            elif ext == ".bmp":
                self.output_image.save(save_path, format="BMP")
            else:
                self.output_image.save(save_path, format="PNG")

            messagebox.showinfo("Saved", f"File saved successfully:\n{save_path}")
        except Exception as exc:
            messagebox.showerror("Save Error", f"Could not save file:\n{exc}")


if __name__ == "__main__":
    app = ColorAsciiApp()
    app.mainloop()