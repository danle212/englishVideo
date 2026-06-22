import argparse
import os
import random
import sys
import tempfile
import textwrap
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont
try:
    from moviepy.audio.io.AudioFileClip import AudioFileClip
    from moviepy.video.VideoClip import ImageClip
    # try several possible locations for concatenate_videoclips to support different moviepy versions
    try:
        from moviepy.video.compositing.concatenate import concatenate_videoclips
    except Exception:
        try:
            from moviepy.editor import concatenate_videoclips
        except Exception:
            concatenate_videoclips = None
except ImportError:
    raise ImportError("moviepy không thể import. Hãy chắc bạn đã cài đúng phiên bản bằng 'python -m pip install -r requirements.txt'.")

if 'concatenate_videoclips' in globals() and concatenate_videoclips is None:
    print("warning: concatenate_videoclips not found — sẽ dùng ffmpeg fallback khi chạy")
import subprocess
import pyttsx3
import platform
import gc
import imageio_ffmpeg
try:
    import win32com.client
    from win32com.client import constants as _win32_constants
except Exception:
    win32com = None
    _win32_constants = None

FPS = 24
FONT_SIZE = 54
MAX_LINE_WIDTH = 32

INTRO_TEXT = "Welcome to One Minute English! Spend just one minute a day listening to English, and watch your confidence grow"
OUTRO_TEXT = "Thank you for listening."


def get_video_size(aspect_ratio="16:9"):
    """Return (width, height) based on aspect ratio."""
    if aspect_ratio == "9:16":
        return (1080, 1920)  # Vertical - Instagram Reels
    elif aspect_ratio == "3:4":
        return (1080, 1440)  # Vertical - Instagram
    else:  # "16:9"
        return (1280, 720)   # Horizontal - standard


PALETTES = [
    ((30, 30, 60), (80, 20, 120)),
    ((10, 80, 70), (140, 190, 190)),
    ((90, 20, 20), (210, 120, 120)),
    ((50, 60, 90), (190, 180, 240)),
    ((20, 90, 120), (180, 220, 240)),
]

BACKGROUND_DIR = os.path.join(os.path.dirname(__file__), "backgrounds")


def choose_palette():
    return random.choice(PALETTES)


def get_background_image(video_size=(1280, 720), custom_image_path=None):
    # Load custom image if provided
    if custom_image_path and os.path.exists(custom_image_path):
        try:
            with Image.open(custom_image_path) as img:
                return img.convert("RGB").resize(video_size, Image.LANCZOS)
        except Exception:
            pass
    
    # Try to load from backgrounds folder
    if os.path.isdir(BACKGROUND_DIR):
        files = [f for f in os.listdir(BACKGROUND_DIR) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
        if files:
            path = os.path.join(BACKGROUND_DIR, random.choice(files))
            try:
                with Image.open(path) as img:
                    return img.convert("RGB").resize(video_size, Image.LANCZOS)
            except Exception:
                pass
    
    # Fall back to gradient
    image = Image.new("RGB", video_size)
    palette = choose_palette()
    draw_gradient(image, palette[0], palette[1])
    return image


def draw_gradient(image, start_color, end_color):
    width, height = image.size
    for y in range(height):
        ratio = y / float(height - 1)
        r = int(start_color[0] * (1 - ratio) + end_color[0] * ratio)
        g = int(start_color[1] * (1 - ratio) + end_color[1] * ratio)
        b = int(start_color[2] * (1 - ratio) + end_color[2] * ratio)
        image.paste((r, g, b), [0, y, width, y + 1])


def get_font(size=FONT_SIZE):
    font_paths = [
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/Calibri.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def get_text_size(draw, text, font):
    try:
        bbox = draw.textbbox((0, 0), text, font=font)
        return bbox[2] - bbox[0], bbox[3] - bbox[1]
    except AttributeError:
        return font.getsize(text)


def wrap_text(text, font, max_width, draw):
    words = text.replace("\n", " \n ").split()
    lines = []
    current = ""

    for word in words:
        if word == "\n":
            lines.append(current.rstrip())
            current = ""
            continue

        test_line = f"{current} {word}".strip()
        width, _ = get_text_size(draw, test_line, font)
        if width <= max_width:
            current = test_line
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)
    return lines


def build_text_image(text, video_size=(1280, 720), text_position="middle", text_color="white", background_image_path=None):
    image = get_background_image(video_size, custom_image_path=background_image_path)

    draw = ImageDraw.Draw(image)
    font = get_font(FONT_SIZE)
    max_text_width = video_size[0] - 160
    lines = wrap_text(text, font, max_text_width, draw)

    line_height = get_text_size(draw, "Ay", font)[1] + 18
    total_height = line_height * len(lines)
    
    # Calculate y_text based on position
    if text_position == "top":
        y_text = video_size[1] // 6  # Upper third
    elif text_position == "bottom":
        y_text = int(video_size[1] * 2 / 3) - total_height // 2  # Lower third
    else:  # middle
        y_text = (video_size[1] - total_height) // 2

    for line in lines:
        width, _ = get_text_size(draw, line, font)
        x_text = (video_size[0] - width) // 2
        # Draw outline for readability
        outline_color = "black"
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                if dx == 0 and dy == 0:
                    continue
                draw.text((x_text + dx, y_text + dy), line, font=font, fill=outline_color)
        draw.text((x_text, y_text), line, font=font, fill=text_color)
        y_text += line_height

    return image


def get_available_voices():
    """Return list of available voice IDs for pyttsx3."""
    try:
        engine = pyttsx3.init()
        voices = engine.getProperty("voices")
        voice_info = []
        for v in voices:
            voice_info.append((v.id, v.name))
        try:
            engine.stop()
        except Exception:
            pass
        return voice_info
    except Exception:
        return []


def synthesize_speech(text, audio_path, gender="female", age="adult", rate=150):
    # gender: "male", "female"
    # age: "child", "adult"
    # rate: 50-300
    
    # On Windows, prefer SAPI file stream which tends to release file handles reliably.
    if platform.system() == "Windows" and win32com is not None and _win32_constants is not None:
        try:
            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            stream = win32com.client.Dispatch("SAPI.SpFileStream")
            stream.Open(audio_path, _win32_constants.SSFMCreateForWrite)
            print("synthesize_speech: using SAPI (win32com)")
            speaker.Rate = rate - 150  # SAPI uses -10 to 10
            speaker.AudioOutputStream = stream
            speaker.Speak(text)
            stream.Close()
            del stream
            del speaker
            gc.collect()
            return
        except Exception:
            pass

    print("synthesize_speech: using pyttsx3 fallback")
    engine = pyttsx3.init()
    engine.setProperty("rate", rate)
    
    # Try to set voice based on gender
    voices = engine.getProperty("voices")
    for voice in voices:
        if gender.lower() == "male" and "male" in voice.name.lower():
            engine.setProperty("voice", voice.id)
            break
        elif gender.lower() == "female" and "female" in voice.name.lower():
            engine.setProperty("voice", voice.id)
            break
    
    engine.save_to_file(text, audio_path)
    engine.runAndWait()
    try:
        engine.stop()
    except Exception:
        pass
    try:
        del engine
    except Exception:
        pass
    gc.collect()


def wait_for_file_available(path, timeout=10.0):
    deadline = time.time() + timeout
    while True:
        try:
            with open(path, "rb"):
                return
        except OSError:
            if time.time() >= deadline:
                raise
            time.sleep(0.1)


def ffmpeg_concatenate(input_paths, output_path, fps=24):
    # Use ffmpeg concat when moviepy concatenate is unavailable.
    if not input_paths:
        raise ValueError("No input files for ffmpeg concatenation")
    list_file = os.path.join(os.path.dirname(output_path), "ffmpeg_concat_list.txt")
    with open(list_file, "w", encoding="utf-8") as f:
        for path in input_paths:
            safe_path = path.replace("'", "'\\''")
            f.write("file '{}\n".format(safe_path))
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        list_file,
        "-c:v",
        "libx264",
        "-c:a",
        "aac",
        "-r",
        str(fps),
        output_path,
    ]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError:
        ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
        if ffmpeg_bin and os.path.exists(ffmpeg_bin):
            cmd[0] = ffmpeg_bin
            subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        else:
            raise RuntimeError("ffmpeg không tìm thấy. Hãy cài ffmpeg hoặc đảm bảo thư viện imageio-ffmpeg có thể cung cấp ffmpeg.")
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"ffmpeg concat failed:\n{exc.stderr.decode(errors='ignore')}")
    finally:
        try:
            os.remove(list_file)
        except Exception:
            pass


def split_text_into_paragraphs(text):
    import re
    paragraphs = [p.strip() for p in re.split(r'\n\s*\n+', text.strip()) if p.strip()]
    return paragraphs


def split_text_into_chunks(text, max_chars=120, split_mode="auto"):
    import re
    if split_mode == "paragraph":
        return split_text_into_paragraphs(text)

    if split_mode == "auto":
        paragraphs = split_text_into_paragraphs(text)
        if len(paragraphs) > 1:
            chunks = []
            for paragraph in paragraphs:
                if len(paragraph) <= max_chars:
                    chunks.append(paragraph)
                else:
                    chunks.extend(split_text_into_chunks(paragraph, max_chars=max_chars, split_mode="chars"))
            return chunks

    # First split by sentence endings
    sentences = re.split(r'(?<=[\.\?!])\s+', text.strip())
    chunks = []
    current = ""
    for s in sentences:
        if not s:
            continue
        if len(current) + 1 + len(s) <= max_chars:
            current = (current + " " + s).strip()
        else:
            if current:
                chunks.append(current)
            if len(s) <= max_chars:
                current = s
            else:
                # split long sentence by words
                words = s.split()
                part = ""
                for w in words:
                    if len(part) + 1 + len(w) <= max_chars:
                        part = (part + " " + w).strip()
                    else:
                        if part:
                            chunks.append(part)
                        part = w
                if part:
                    current = part
                else:
                    current = ""
    if current:
        chunks.append(current)
    return chunks


def build_video(text, output_path, max_chars=80, gender="female", rate=150, aspect_ratio="16:9", split_mode="auto", text_position="middle", text_color="white", background_image_path=None):
    video_size = get_video_size(aspect_ratio)
    with tempfile.TemporaryDirectory() as tmpdir:
        main_chunks = split_text_into_chunks(text, max_chars=max_chars, split_mode=split_mode)
        chunks = [("intro", INTRO_TEXT)]
        chunks += [("body", chunk) for chunk in main_chunks]
        chunks.append(("outro", OUTRO_TEXT))

        clips = []
        audio_clips = []
        for idx, (chunk_type, chunk) in enumerate(chunks):
            audio_path = os.path.join(tmpdir, f"speech_{idx}.wav")
            synthesize_speech(chunk, audio_path, gender=gender, age="adult", rate=rate)
            wait_for_file_available(audio_path)

            aclip = AudioFileClip(audio_path)
            audio_clips.append(aclip)
            duration = aclip.duration

            image = build_text_image(chunk, video_size, text_position=text_position, text_color=text_color, background_image_path=background_image_path)
            iclip = ImageClip(np.array(image)).with_duration(duration).with_fps(FPS)
            iclip = iclip.with_audio(aclip)
            clips.append(iclip)

        if not clips:
            raise RuntimeError("No clips generated from text")

        if concatenate_videoclips is not None:
            final = concatenate_videoclips(clips, method="compose")
            final.write_videofile(
                output_path,
                codec="libx264",
                audio_codec="aac",
                fps=FPS,
            )
            try:
                final.close()
            except Exception:
                pass
        else:
            temp_clips = []
            temp_paths = []
            try:
                for idx, clip in enumerate(clips):
                    temp_path = os.path.join(tmpdir, f"tmp_clip_{idx}.mp4")
                    clip.write_videofile(
                        temp_path,
                        codec="libx264",
                        audio_codec="aac",
                        fps=FPS,
                    )
                    temp_paths.append(temp_path)
                    temp_clips.append(clip)
                ffmpeg_concatenate(temp_paths, output_path, fps=FPS)
            finally:
                for temp_path in temp_paths:
                    try:
                        os.remove(temp_path)
                    except Exception:
                        pass

        for c in clips:
            try:
                c.close()
            except Exception:
                pass
        for a in audio_clips:
            try:
                a.close()
            except Exception:
                pass


def parse_args():
    parser = argparse.ArgumentParser(description="Tạo video học tiếng Anh đơn giản từ script và giọng đọc.")
    parser.add_argument("--text", help="Đoạn script tiếng Anh ngắn", type=str)
    parser.add_argument("--file", help="Đường dẫn file chứa script văn bản", type=str)
    parser.add_argument("--output", help="Tên file video đầu ra", default="output.mp4")
    parser.add_argument("--max-chars", help="Số ký tự tối đa mỗi slide (mặc định 80)", type=int, default=80)
    parser.add_argument("--gender", help="Giới tính giọng: male, female (mặc định female)", default="female")
    parser.add_argument("--rate", help="Tốc độ đọc: 50-300 (mặc định 150)", type=int, default=150)
    parser.add_argument("--aspect-ratio", help="Tỉ lệ khung hình: 16:9, 9:16, 3:4 (mặc định 16:9)", default="16:9")
    parser.add_argument("--split-mode", help="Chia đoạn theo: auto, paragraph (không cắt theo max chars), chars (mặc định auto)", default="auto")
    parser.add_argument("--text-position", help="Vị trí text: top, middle, bottom (mặc định middle)", default="middle")
    parser.add_argument("--text-color", help="Màu text (hex color như #FFFFFF, mặc định white)", default="white")
    parser.add_argument("--background", help="Đường dẫn hình background custom", type=str)
    return parser.parse_args()


def main():
    args = parse_args()

    if not args.text and not args.file:
        print("Vui lòng cung cấp --text hoặc --file.")
        sys.exit(1)

    if args.file:
        if not os.path.exists(args.file):
            print(f"File không tồn tại: {args.file}")
            sys.exit(1)
        with open(args.file, "r", encoding="utf-8") as f:
            script_text = f.read().strip()
    else:
        script_text = args.text.strip()

    if not script_text:
        print("Nội dung script trống.")
        sys.exit(1)

    print(f"Đang tạo video: {args.output}")
    build_video(
        script_text,
        args.output,
        max_chars=args.max_chars,
        gender=args.gender,
        rate=args.rate,
        aspect_ratio=args.aspect_ratio,
        split_mode=args.split_mode,
        text_position=args.text_position,
        text_color=args.text_color,
        background_image_path=args.background,
    )
    print("Hoàn thành!")


if __name__ == "__main__":
    main()
