import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk, colorchooser

from video_tool import build_video


def select_output_path(output_var):
    path = filedialog.asksaveasfilename(
        defaultextension=".mp4",
        filetypes=[("MP4 video", "*.mp4")],
        title="Lưu video dưới tên",
    )
    if path:
        output_var.set(path)


def select_background_image(background_path_var, bg_label):
    path = filedialog.askopenfilename(
        filetypes=[("Image files", "*.png *.jpg *.jpeg"), ("All files", "*.*")],
        title="Chọn hình background"
    )
    if path:
        background_path_var.set(path)
        # Display just filename, not full path
        filename = os.path.basename(path)
        bg_label.config(text=f"✓ {filename}")


def choose_text_color(text_color_var, color_button):
    color = colorchooser.askcolor(color=text_color_var.get())
    if color[1]:  # If user didn't cancel
        text_color_var.set(color[1])  # color[1] is hex
        color_button.config(bg=color[1], fg="white" if sum(int(color[1][i:i+2], 16) for i in (1, 3, 5)) > 382 else "black")


def open_text_file(text_widget):
    path = filedialog.askopenfilename(
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        title="Mở file script"
    )
    if path:
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            text_widget.delete("1.0", tk.END)
            text_widget.insert(tk.END, content)
        except Exception as exc:
            messagebox.showerror("Lỗi đọc file", f"Không thể đọc file:\n{exc}")


def generate_video(text_widget, output_var, status_label, button, max_chars_var, gender_var, rate_var, aspect_ratio_var, text_position_var, split_mode_var, text_color_var, background_path_var):
    script_text = text_widget.get("1.0", tk.END).strip()
    output_path = output_var.get().strip() or "output.mp4"

    if not script_text:
        messagebox.showwarning("Thiếu nội dung", "Vui lòng nhập đoạn script tiếng Anh.")
        return

    def run_task():
        try:
            status_label.config(text="Đang tạo video... vui lòng chờ")
            try:
                max_chars = int(max_chars_var.get())
            except Exception:
                max_chars = 80
            try:
                rate = int(rate_var.get())
            except Exception:
                rate = 150
            gender = gender_var.get()
            aspect_ratio = aspect_ratio_var.get()
            text_position = text_position_var.get()
            split_mode = split_mode_var.get()
            text_color = text_color_var.get()
            background_path = background_path_var.get().strip() or None
            
            build_video(
                script_text,
                output_path,
                max_chars=max_chars,
                gender=gender,
                rate=rate,
                aspect_ratio=aspect_ratio,
                split_mode=split_mode,
                text_position=text_position,
                text_color=text_color,
                background_image_path=background_path,
            )
            status_label.config(text=f"Đã hoàn thành: {output_path}")
            messagebox.showinfo("Hoàn tất", f"Video đã được tạo:\n{output_path}")
        except Exception as exc:
            status_label.config(text="Lỗi khi tạo video")
            messagebox.showerror("Lỗi", f"Không thể tạo video:\n{exc}")
        finally:
            button.config(state=tk.NORMAL)

    button.config(state=tk.DISABLED)
    thread = threading.Thread(target=run_task, daemon=True)
    thread.start()


def build_ui():
    root = tk.Tk()
    root.title("English Video Creator")
    root.geometry("900x800")
    root.resizable(False, False)

    header = tk.Label(root, text="Tạo video học tiếng Anh đơn giản", font=("Segoe UI", 16, "bold"))
    header.pack(pady=(10, 6))

    help_text = tk.Label(
        root,
        text="Nhập đoạn tiếng Anh ngắn, chọn nơi lưu video và nhấn 'Tạo video'.",
        font=("Segoe UI", 10),
    )
    help_text.pack(pady=(0, 12))

    frame = tk.Frame(root)
    frame.pack(fill=tk.BOTH, expand=True, padx=12)

    text_label = tk.Label(frame, text="Script tiếng Anh:", anchor="w")
    text_label.pack(fill=tk.X)

    text_widget = scrolledtext.ScrolledText(frame, wrap=tk.WORD, font=("Segoe UI", 12), height=11)
    text_widget.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

    control_frame = tk.Frame(frame)
    control_frame.pack(fill=tk.X, pady=(0, 10))

    output_var = tk.StringVar(value="output.mp4")
    output_entry = tk.Entry(control_frame, textvariable=output_var, font=("Segoe UI", 11))
    output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

    browse_button = tk.Button(control_frame, text="Chọn file", width=12, command=lambda: select_output_path(output_var))
    browse_button.pack(side=tk.LEFT, padx=(8, 0))

    # Max chars per slide control
    max_chars_var = tk.StringVar(value="80")
    max_chars_entry = tk.Entry(control_frame, textvariable=max_chars_var, width=6, font=("Segoe UI", 11))
    max_chars_label = tk.Label(control_frame, text=" Max chars/slide:")
    max_chars_label.pack(side=tk.LEFT, padx=(8, 0))
    max_chars_entry.pack(side=tk.LEFT)

    # Voice options frame
    voice_frame = tk.Frame(frame)
    voice_frame.pack(fill=tk.X, pady=(10, 0))

    # Gender
    gender_label = tk.Label(voice_frame, text="Giọng:", font=("Segoe UI", 11))
    gender_label.pack(side=tk.LEFT, padx=(0, 5))
    gender_var = tk.StringVar(value="female")
    gender_combo = ttk.Combobox(voice_frame, textvariable=gender_var, values=["female", "male"], width=10, state="readonly")
    gender_combo.pack(side=tk.LEFT, padx=(0, 20))

    # Rate
    rate_label = tk.Label(voice_frame, text="Tốc độ (50-300):", font=("Segoe UI", 11))
    rate_label.pack(side=tk.LEFT, padx=(0, 5))
    rate_var = tk.StringVar(value="150")
    rate_spinbox = tk.Spinbox(voice_frame, from_=50, to=300, textvariable=rate_var, width=6, font=("Segoe UI", 11))
    rate_spinbox.pack(side=tk.LEFT)

    # Aspect ratio + Text position frame
    options_frame = tk.Frame(frame)
    options_frame.pack(fill=tk.X, pady=(10, 0))

    aspect_label = tk.Label(options_frame, text="Tỉ lệ khung hình:", font=("Segoe UI", 11))
    aspect_label.pack(side=tk.LEFT, padx=(0, 5))
    aspect_ratio_var = tk.StringVar(value="16:9")
    aspect_combo = ttk.Combobox(options_frame, textvariable=aspect_ratio_var, values=["16:9", "9:16", "3:4"], width=10, state="readonly")
    aspect_combo.pack(side=tk.LEFT, padx=(0, 20))

    text_pos_label = tk.Label(options_frame, text="Vị trí text:", font=("Segoe UI", 11))
    text_pos_label.pack(side=tk.LEFT, padx=(0, 5))
    text_position_var = tk.StringVar(value="middle")
    text_pos_combo = ttk.Combobox(options_frame, textvariable=text_position_var, values=["top", "middle", "bottom"], width=10, state="readonly")
    text_pos_combo.pack(side=tk.LEFT, padx=(0, 20))

    split_mode_label = tk.Label(options_frame, text="Phân đoạn:", font=("Segoe UI", 11))
    split_mode_label.pack(side=tk.LEFT, padx=(0, 5))
    split_mode_var = tk.StringVar(value="auto")
    split_mode_combo = ttk.Combobox(options_frame, textvariable=split_mode_var, values=["auto", "paragraph", "chars"], width=12, state="readonly")
    split_mode_combo.pack(side=tk.LEFT, padx=(0, 20))

    def update_max_chars_state(*args):
        if split_mode_var.get() == "paragraph":
            max_chars_entry.config(state="disabled")
        else:
            max_chars_entry.config(state="normal")

    split_mode_var.trace_add("write", update_max_chars_state)
    update_max_chars_state()

    # Color + Background frame
    style_frame = tk.Frame(frame)
    style_frame.pack(fill=tk.X, pady=(10, 0))

    color_label = tk.Label(style_frame, text="Màu text:", font=("Segoe UI", 11))
    color_label.pack(side=tk.LEFT, padx=(0, 5))
    text_color_var = tk.StringVar(value="white")
    color_button = tk.Button(style_frame, text="Chọn màu", width=12, bg="white", fg="black", 
                             command=lambda: choose_text_color(text_color_var, color_button))
    color_button.pack(side=tk.LEFT, padx=(0, 20))

    bg_label = tk.Label(style_frame, text="Background:", font=("Segoe UI", 11), width=28, anchor="w")
    bg_label.pack(side=tk.LEFT, padx=(0, 5))
    background_path_var = tk.StringVar()
    bg_button = tk.Button(style_frame, text="Chọn hình", width=12,
                         command=lambda: select_background_image(background_path_var, bg_label))
    bg_button.pack(side=tk.LEFT)

    button_frame = tk.Frame(root)
    button_frame.pack(fill=tk.X, padx=12, pady=(10, 0))

    open_button = tk.Button(button_frame, text="Mở file script", width=14, command=lambda: open_text_file(text_widget))
    open_button.pack(side=tk.LEFT)

    create_button = tk.Button(button_frame, text="Tạo video", width=14, command=lambda: generate_video(text_widget, output_var, status_label, create_button, max_chars_var, gender_var, rate_var, aspect_ratio_var, text_position_var, split_mode_var, text_color_var, background_path_var))
    create_button.pack(side=tk.RIGHT)

    status_label = tk.Label(root, text="Sẵn sàng.", anchor="w", font=("Segoe UI", 10))
    status_label.pack(fill=tk.X, padx=12, pady=(10, 12))

    root.mainloop()


if __name__ == "__main__":
    build_ui()
