import os
import time
import json
import subprocess
import re
import markdown
from flask import Flask, render_template, request, Markup
from google import genai

# Add fallback transcript library imports
try:
    from youtube_transcript_api import YouTubeTranscriptApi
except Exception:
    YouTubeTranscriptApi = None

# Add pytube fallback import
try:
    from pytube import YouTube as PytubeYouTube
except Exception:
    PytubeYouTube = None

app = Flask(__name__)

def get_youtube_transcript(url, output_path=None, custom_filename="transcript.txt"):
    """
    Gets the transcript from a YouTube video using yt-dlp without downloading the video.
    
    Args:
        url (str): The URL of the YouTube video
        output_path (str, optional): The directory where the text file will be saved.
                                    If not provided, saves in the current directory.
        custom_filename (str, optional): Custom filename for the output text file (without extension).
                                        Default is "transcript.txt".
    
    Returns:
        tuple: (transcript_path, error_message) - transcript_path is None if there was an error
    """
    # Set default output path if not provided
    if output_path is None:
        output_path = os.getcwd()
    
    # Remove file extension if provided
    custom_filename = os.path.splitext(custom_filename)[0]
    
    transcript_filename = custom_filename + '.txt'
    transcript_filepath = os.path.join(output_path, transcript_filename)

    try:
        print(f"Attempting to get transcript from: {url}")

        # Extract video id helper
        def _extract_video_id(u):
            m = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11})(?:[&?\/]|$)", u)
            if m:
                return m.group(1)
            # try common short youtu.be links or last path segment
            part = u.rstrip('/').split('/')[-1]
            return part if len(part) == 11 else None

        video_id = _extract_video_id(url)

        # 1) Primary: try youtube-transcript-api (if installed)
        if YouTubeTranscriptApi is not None and video_id:
            try:
                transcript_text = None

                # Common API: get_transcript
                if hasattr(YouTubeTranscriptApi, "get_transcript"):
                    try:
                        segments = YouTubeTranscriptApi.get_transcript(video_id, languages=['en'])
                        parts = [seg.get('text', '').strip() for seg in segments if seg.get('text')]
                        if parts:
                            transcript_text = "\n".join(parts)
                    except Exception as e:
                        print("youtube_transcript_api.get_transcript failed:", str(e))

                # Alternate API flow: list_transcripts -> find -> fetch
                if transcript_text is None and hasattr(YouTubeTranscriptApi, "list_transcripts"):
                    try:
                        transcripts_obj = YouTubeTranscriptApi.list_transcripts(video_id)
                        found = None
                        try:
                            found = transcripts_obj.find_transcript(['en'])
                        except Exception:
                            # try generated or manually created helpers if available
                            for method_name in ("find_generated_transcript", "find_manually_created_transcript", "find_transcript"):
                                if hasattr(transcripts_obj, method_name):
                                    try:
                                        cand = getattr(transcripts_obj, method_name)(['en'])
                                        if cand:
                                            found = cand
                                            break
                                    except Exception:
                                        continue
                        if found:
                            fetched = found.fetch()
                            parts = [seg.get('text', '').strip() for seg in fetched if seg.get('text')]
                            if parts:
                                transcript_text = "\n".join(parts)
                    except Exception as e:
                        print("youtube_transcript_api.list_transcripts flow failed:", str(e))

                if transcript_text:
                    with open(transcript_filepath, 'w', encoding='utf-8') as file:
                        file.write(transcript_text)
                    print(f"Transcript (youtube_transcript_api) saved to: {transcript_filepath}")
                    return transcript_filepath, None
                else:
                    print("youtube_transcript_api present but returned no English transcript segments.")
            except Exception as e:
                print("youtube_transcript_api unexpected error:", str(e))

        # 1.5) New fallback: try pytube captions (auto or manual) before using yt-dlp
        if PytubeYouTube is not None and video_id:
            try:
                print("Attempting pytube captions for:", video_id)
                yt_obj = PytubeYouTube(url)
                caption_obj = None

                # Try direct language code keys first
                if hasattr(yt_obj, "captions") and yt_obj.captions:
                    # captions is a CaptionQuery; try common codes
                    for code in ("en", "a.en", "en-US", "en-GB"):
                        try:
                            caption_obj = yt_obj.captions.get(code)
                            if caption_obj:
                                break
                        except Exception:
                            continue
                    # fallback: iterate and find any code containing 'en'
                    if caption_obj is None:
                        for c in yt_obj.captions:
                            code = getattr(c, "code", str(c)).lower()
                            if "en" in code:
                                caption_obj = c
                                break

                if caption_obj:
                    # Try to get SRT; if not available, fallback to XML and strip tags
                    try:
                        srt_text = caption_obj.generate_srt_captions()
                    except Exception:
                        srt_text = getattr(caption_obj, "xml_captions", None) or ""
                        # strip XML tags to get plain text if needed
                        srt_text = re.sub(r"<[^>]+>", "", srt_text)

                    # Clean SRT/XML lines to text
                    lines = [ln.strip() for ln in srt_text.splitlines() if ln.strip()]
                    # Remove numeric indices and timestamp-like lines
                    clean_lines = [ln for ln in lines if not re.match(r'^\d+$', ln) and not re.match(r'^\d{2}:\d{2}:\d{2}', ln)]
                    transcript_text = "\n".join(clean_lines)

                    if transcript_text:
                        with open(transcript_filepath, 'w', encoding='utf-8') as file:
                            file.write(transcript_text)
                        print(f"Transcript (pytube) saved to: {transcript_filepath}")
                        return transcript_filepath, None
                    else:
                        print("pytube returned captions object but produced no text.")
                else:
                    print("pytube: no captions found for this video.")
            except Exception as e_pytube:
                print("pytube captions fetch failed:", str(e_pytube))
        else:
            # note when pytube not available
            if PytubeYouTube is None:
                print("pytube not installed; skipping pytube fallback.")

        # 2) Fallback: try yt-dlp (use both write-subs and write-auto-sub)
        temp_subs_file = os.path.join(output_path, "temp_subs")
        # include both --write-subs and --write-auto-sub to cover cases
        command = [
            "yt-dlp",
            "--skip-download",
            "--no-warnings",
            "--write-subs",
            "--write-auto-sub",
            "--sub-format", "vtt",
            "--sub-langs", "en",
            "--output", temp_subs_file,
            url
        ]

        process = subprocess.run(command, capture_output=True, text=True)
        if process.returncode != 0:
            yt_error = process.stderr or process.stdout or "yt-dlp failed with unknown error"
            print("yt-dlp error:", yt_error)
            # Provide actionable hints
            install_hint = "Ensure yt-dlp is up to date (yt-dlp -U). If the video requires account/cookie access, provide cookies with --cookies."
            combined_error = f"yt-dlp failed: {yt_error}\nHint: {install_hint}"
            return None, combined_error
        else:
            # Find subtitle file - it will have .vtt extension
            subtitle_file = None
            for file in os.listdir(output_path):
                if file.startswith(os.path.basename(temp_subs_file)) and file.endswith(".vtt"):
                    subtitle_file = os.path.join(output_path, file)
                    break

            if not subtitle_file:
                return None, "yt-dlp finished but no .vtt subtitles were found. The video may not have captions."

            # Parse VTT file and extract text (existing logic)
            with open(subtitle_file, 'r', encoding='utf-8') as vtt_file:
                lines = vtt_file.readlines()

            transcript_lines = []
            sentence_buffer = ""
            for i, line in enumerate(lines):
                if (i < 3 or "-->" in line or line.strip() == "" or line.strip().isdigit()):
                    continue
                clean_line = line.strip()
                clean_line = ' '.join([part.split('>')[-1] for part in clean_line.split('<') if '>' in part])
                clean_line = re.sub(r'\s+', ' ', clean_line).strip()
                if clean_line:
                    if sentence_buffer:
                        sentence_buffer += " " + clean_line
                    else:
                        sentence_buffer = clean_line
                    if clean_line[-1] in ['.', '!', '?', ':"', '"']:
                        transcript_lines.append(sentence_buffer)
                        sentence_buffer = ""
            if sentence_buffer:
                transcript_lines.append(sentence_buffer)

            transcript_text = "\n".join(transcript_lines)
            with open(transcript_filepath, 'w', encoding='utf-8') as file:
                file.write(transcript_text)

            if os.path.exists(subtitle_file):
                os.remove(subtitle_file)

            print(f"Transcript (yt-dlp) saved to: {transcript_filepath}")
            return transcript_filepath, None

    except Exception as e:
        error_message = f"Failed to get transcript with error: {str(e)}\n"
        error_message += "Possible causes: no captions available, video restricted or yt-dlp needs cookies/upgrade.\n"
        error_message += "Install youtube-transcript-api for a faster fallback: pip install youtube-transcript-api"
        return None, error_message

def read_text_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        return content, None
    except FileNotFoundError:
        return None, f"Error: File not found at {file_path}"
    except Exception as e:
        return None, f"Error reading file: {str(e)}"

def summarize_transcript(transcript_content, api_key, output_language="auto", model="gemini-2.0-flash"):
    try:

        base_prompt = "Summarize the following podcast transcript. Include the key points, main themes, and any important insights or quotes. Format the summary with clear headings, bullet points for key takeaways, and include a brief introduction and conclusion"
 
        if output_language == "auto":
            language_instruction = "Output the summary in the same language as the podcast content."
        else:
            language_instruction = f"Output the summary in {output_language} language."
            
        prompt = f"{base_prompt}. {language_instruction}:\n\n{transcript_content}"

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model, contents=prompt
        )
        
        return response.text, None
    except Exception as e:
        return None, f"Error summarizing transcript: {str(e)}"

@app.route('/', methods=['GET', 'POST'])
def index():
    """Main route for the application"""

    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key:
        return render_template('index.html', error="GEMINI_API_KEY not found in environment variables.")

    username = "IamPiklu" 
    current_time = time.strftime("%Y-%m-%d %H:%M:%S")
    
    if request.method == 'POST':

        youtube_url = request.form.get('youtube_url', '').strip()
        output_language = request.form.get('output_language', 'auto')
        
        # Validate inputs
        if not youtube_url:
            return render_template('index.html', 
                                  error="Please enter a YouTube URL.", 
                                  current_time=current_time, 
                                  username=username)

        timestamp = int(time.time())
        transcript_filename = f"transcript_{timestamp}.txt"
        

        transcript_path, error = get_youtube_transcript(youtube_url, custom_filename=transcript_filename)
        if error:
            return render_template('index.html', 
                                  error=error, 
                                  current_time=current_time, 
                                  username=username)
        
        # Read transcript
        transcript_content, error = read_text_file(transcript_path)
        if error:
            return render_template('index.html', 
                                  error=error, 
                                  current_time=current_time, 
                                  username=username)
        
        # Summarize transcript with the selected language
        summary_markdown, error = summarize_transcript(transcript_content, api_key, output_language)
        if error:
            return render_template('index.html', 
                                  error=error, 
                                  current_time=current_time, 
                                  username=username)
            
        # Convert markdown to HTML for rendering
        summary_html = Markup(markdown.markdown(summary_markdown))
        
        # Clean up the transcript file
        if os.path.exists(transcript_path):
            os.remove(transcript_path)
        
        return render_template('result.html', 
                              summary_html=summary_html, 
                              summary_markdown=summary_markdown,
                              youtube_url=youtube_url,
                              current_time=current_time,
                              username=username)
    
    # GET request - show the form
    return render_template('index.html', 
                          current_time=current_time, 
                          username=username)

if __name__ == '__main__':
    app.run(debug=True)