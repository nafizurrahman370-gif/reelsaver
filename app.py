import os, re, tempfile, glob
from flask import Flask, request, send_file, jsonify, send_from_directory
import yt_dlp

app = Flask(__name__, static_folder=".")
PATTERN = re.compile(r"^https://(www\.)?instagram\.com/(p|reel|reels|tv)/[\w-]+")


@app.route("/")
def home():
    return send_from_directory(".", "index.html")


@app.route("/robots.txt")
def robots():
    return send_from_directory(".", "robots.txt")


@app.route("/sitemap.xml")
def sitemap():
    return send_from_directory(".", "sitemap.xml", mimetype="application/xml")


@app.route("/api/download")
def download():
    url = request.args.get("url", "")
    if not PATTERN.match(url):
        return jsonify(error="Invalid Instagram link"), 400

    tmp = tempfile.mkdtemp()
    opts = {"outtmpl": os.path.join(tmp, "%(id)s.%(ext)s"), "format": "mp4/best", "quiet": True}
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        files = glob.glob(os.path.join(tmp, "*"))
        if not files:
            return jsonify(error="Video not found or not public"), 404
        return send_file(files[0], as_attachment=True, download_name="video.mp4")
    except Exception:
        return jsonify(error="Could not fetch this video (private or blocked)"), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
