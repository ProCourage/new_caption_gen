from flask import Flask, render_template, request, redirect, url_for, flash, send_file
import os
from werkzeug.utils import secure_filename
from srt_extrctor import generate_subtitles

app = Flask(__name__)
app.secret_key = "supersecretkey"
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"mp4", "mov", "mkv", "avi"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "video" not in request.files:
            flash("No file part")
            return redirect(request.url)

        file = request.files["video"]
        if file.filename == "":
            flash("No selected file")
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            video_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(video_path)

            try:
                output_video, srt_path = generate_subtitles(video_path, filename.rsplit(".", 1)[0])
                flash("✅ Subtitles generated successfully!")
                return render_template("index.html", output_video=output_video, srt_file=srt_path)
            except Exception as e:
                flash(f"❌ Error: {str(e)}")
                return redirect(request.url)
        else:
            flash("File type not allowed")
            return redirect(request.url)

    return render_template("index.html")


@app.route("/download/<path:filename>")
def download(filename):
    return send_file(filename, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
