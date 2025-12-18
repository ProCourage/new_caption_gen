import whisper
import ffmpeg
import os
import srt
import datetime
import subprocess

# -------------------------------
# Step 1: Extract audio from video
# -------------------------------
def extract_audio(video_path, output_audio_path):
    try:
        (
            ffmpeg
            .input(video_path)
            .output(output_audio_path, ac=1, ar=16000)
            .run(overwrite_output=True, quiet=True)
        )
        return output_audio_path
    except Exception as e:
        raise RuntimeError(f"Error extracting audio: {e}")


# -------------------------------
# Step 2: Transcribe audio
# -------------------------------
def transcribe_audio(audio_path, model):
    try:
        result = model.transcribe(audio_path)
        return result
    except Exception as e:
        raise RuntimeError(f"Error during transcription: {e}")


# -------------------------------
# Step 3: Convert transcription to SRT
# -------------------------------
def convert_to_srt(segments):
    subtitles = []

    for i, seg in enumerate(segments):
        start = datetime.timedelta(seconds=seg["start"])
        end = datetime.timedelta(seconds=seg["end"])
        text = seg["text"].strip()

        subtitles.append(
            srt.Subtitle(
                index=i + 1,
                start=start,
                end=end,
                content=text
            )
        )

    return srt.compose(subtitles)


# -------------------------------
# Step 4: Save SRT file
# -------------------------------
def save_srt(srt_text, srt_path):
    os.makedirs(os.path.dirname(srt_path), exist_ok=True)

    with open(srt_path, "w", encoding="utf-8") as f:
        f.write(srt_text)


# -------------------------------
# Step 5: Burn SRT into video
# -------------------------------
def burn_srt_to_video(video_path, srt_path, output_path):
    try:
        video_path = os.path.abspath(video_path)
        srt_path = os.path.abspath(srt_path).replace("\\", "/")
        subtitles_filter = f"subtitles={srt_path}"

        command = [
            "ffmpeg",
            "-y",
            "-i", video_path,
            "-vf", subtitles_filter,
            "-c:v", "libx264",
            "-crf", "18",
            "-preset", "fast",
            "-c:a", "copy",
            output_path
        ]

        subprocess.run(command, check=True)
        return output_path

    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"FFmpeg failed: {e}")


# -------------------------------
# Main function for Flask
# -------------------------------
def generate_subtitles(video_path, file_name, model_size="base"):
    temp_audio = f"temp_audio_{file_name}.wav"
    srt_path = f"srt_file/{file_name}.srt"
    output_video = f"captioned_vid_{file_name}.mp4"

    # Load Whisper model once
    model = whisper.load_model(model_size)

    # Pipeline
    extract_audio(video_path, temp_audio)
    result = transcribe_audio(temp_audio, model)
    srt_text = convert_to_srt(result["segments"])
    save_srt(srt_text, srt_path)
    burn_srt_to_video(video_path, srt_path, output_video)

    # Cleanup temp audio
    if os.path.exists(temp_audio):
        os.remove(temp_audio)

    return output_video, srt_path
