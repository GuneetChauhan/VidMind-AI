import yt_dlp
from pydub import AudioSegment
import os
from dotenv import load_dotenv

load_dotenv()

DOWNLOAD_DIR = os.getenv("DOWNLOAD_DIR", "downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

COOKIE_FILE = os.getenv("COOKIE_FILE_PATH", "cookies/youtube_cookies.txt")


def _cookie_opts() -> dict:
    """Return cookiesfile option only when the file exists and has real cookies."""
    if os.path.exists(COOKIE_FILE):
        with open(COOKIE_FILE, "r", encoding="utf-8") as f:
            content = f.read()
        # A non-empty cookie file will have lines beyond the 3-line Netscape header
        lines = [l for l in content.splitlines() if l.strip() and not l.startswith("#")]
        if lines:
            print(f"[cookies] Using cookie file: {COOKIE_FILE}")
            return {"cookiesfile": COOKIE_FILE}
    print("[cookies] No valid cookie file found — proceeding without cookies.")
    return {}


def download_youtube_audio(url: str) -> str:
    output_template = os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": "192",
            }
        ],
        "quiet": True,
        **_cookie_opts(),
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        # yt-dlp stores the final filename after post-processing in info['requested_downloads']
        try:
            filename = info["requested_downloads"][0]["filepath"]
        except (KeyError, IndexError, TypeError):
            # Fallback: swap the extension of the prepared filename
            raw = ydl.prepare_filename(info)
            filename = os.path.splitext(raw)[0] + ".wav"
    return filename


def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to wav format using pydub."""
    output_path = os.path.splitext(input_path)[0] + " _convert.wav"
    audio = AudioSegment.from_file(input_path)
    audio = audio.set_channels(1).set_frame_rate(16000) #16khz
    audio.export(output_path,format="wav")
    return output_path

def chunk_audio(wav_path : str, chunk_minutes : int = 10 )-> list:
    audio = AudioSegment.from_wav(wav_path)
    chunk_ms = chunk_minutes * 60 * 1000

    chunks=[]

    for i, start in enumerate(range(0,len(audio), chunk_ms)):
        chunk = audio[start:start + chunk_ms]
        chunk_path = f"{wav_path}_chunk_{i}.wav"
        chunk.export(chunk_path, format="wav")

        chunks.append(chunk_path)

    return chunks

def process_input(source :str) -> list:
    if source.startswith("http://") or source.startswith("https://"):
        print("detected youtube url. downloading audio....")
        wav_path = download_youtube_audio(source)
    else:
        print("detected local file. converting to wav....")
        wav_path = convert_to_wav(source)

    print("chunking audio into 10 minutes segments...")
    chunks = chunk_audio(wav_path)
    print(f"Audio ready - {len(chunks)} chunk(s) created.")
    return chunks
