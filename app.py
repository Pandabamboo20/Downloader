from flask import Flask, render_template, request
import yt_dlp

app = Flask(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

def analizar(url):
    ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "http_headers": HEADERS
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        return ydl.extract_info(url, download=False)

@app.route("/", methods=["GET", "POST"])
def index():
    data = None

    if request.method == "POST":
        url = request.form["url"]

        info = analizar(url)

        data = {
            "plataforma": info.get("extractor_key"),
            "titulo": info.get("title"),
            "formatos": [
                {
                    "id": f["format_id"],
                    "res": f"{f.get('height', 'var')}p",
                    "fps": f.get("fps"),
                    "ext": f.get("ext"),
                    "audio": f.get("acodec") != "none"
                }
                for f in info.get("formats", [])
                if f.get("vcodec") != "none"
            ],
            "url": url
        }

    return render_template("index.html", data=data)

@app.route("/download", methods=["POST"])
def download():
    url = request.form["url"]
    formato = request.form["format"]

    ydl_opts = {
        "format": formato,
        "merge_output_format": "mp4",
        "outtmpl": "%(title)s.%(ext)s",
        "http_headers": HEADERS
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    return "Descarga finalizada. Revisa la carpeta del proyecto."

if __name__ == "__main__":
    app.run(debug=True)