import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, flash
from werkzeug.utils import secure_filename

from video_tool import build_video

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
GENERATED_FOLDER = os.path.join(BASE_DIR, "generated")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

app = Flask(__name__)
app.secret_key = "change_this_to_a_secure_random_value"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["GENERATED_FOLDER"] = GENERATED_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(GENERATED_FOLDER, exist_ok=True)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    script_text = request.form.get("script_text", "").strip()
    if not script_text:
        flash("Vui lòng nhập nội dung script tiếng Anh.", "error")
        return redirect(url_for("index"))

    try:
        max_chars = int(request.form.get("max_chars", "80"))
    except ValueError:
        max_chars = 80

    gender = request.form.get("gender", "female")
    rate = request.form.get("rate", "150")
    aspect_ratio = request.form.get("aspect_ratio", "16:9")
    split_mode = request.form.get("split_mode", "auto")
    text_position = request.form.get("text_position", "middle")
    text_color = request.form.get("text_color", "#FFFFFF")

    try:
        rate = int(rate)
    except ValueError:
        rate = 150

    background_path = None
    background_file = request.files.get("background_image")
    if background_file and background_file.filename:
        if allowed_file(background_file.filename):
            filename = secure_filename(background_file.filename)
            background_path = os.path.join(app.config["UPLOAD_FOLDER"], f"{uuid.uuid4().hex}_{filename}")
            background_file.save(background_path)
        else:
            flash("Chỉ chấp nhận file ảnh PNG/JPG/JPEG cho background.", "error")
            return redirect(url_for("index"))

    output_filename = f"english_video_{uuid.uuid4().hex}.mp4"
    output_path = os.path.join(app.config["GENERATED_FOLDER"], output_filename)

    try:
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
    except Exception as exc:
        flash(f"Lỗi tạo video: {exc}", "error")
        return redirect(url_for("index"))
    finally:
        if background_path and os.path.exists(background_path):
            try:
                os.remove(background_path)
            except Exception:
                pass

    download_url = url_for("download_video", filename=output_filename)
    return render_template("result.html", download_url=download_url, filename=output_filename)


@app.route("/downloads/<path:filename>")
def download_video(filename):
    return send_from_directory(app.config["GENERATED_FOLDER"], filename, as_attachment=True)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    app.run(host="0.0.0.0", port=port, debug=debug)
