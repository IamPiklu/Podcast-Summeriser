# 🎙️ Podcast Summarizer

[![Python](https://img.shields.io/badge/Python-3.x-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20Framework-green.svg)](https://flask.palletsprojects.com/)
[![Gemini AI](https://img.shields.io/badge/Gemini%20AI-Powered-orange.svg)](https://ai.google.dev/)

> A powerful web application that extracts transcripts from YouTube videos and transforms them into concise, structured summaries using Google's Gemini AI model.

---

## ✨ Overview

This application allows users to:
1. 🔗 Input a YouTube video URL (typically containing podcast content)
2. 📝 Extract the transcript/subtitles from the video
3. 🤖 Generate a comprehensive summary using Google's Gemini AI model
4. 📊 View the summary in well-formatted HTML

---

## 🚀 Features

- **🎬 YouTube Transcript Extraction**: Automatically downloads and processes subtitle files from YouTube videos
- **🧠 AI-Powered Summarization**: Uses Google's gemini-2.0-flash model to create coherent, structured summaries
- **🎨 Clean User Interface**: Simple web interface for entering URLs and viewing results
- **📄 Markdown Support**: Summaries are generated in markdown format and rendered as HTML
- **⚠️ Error Handling**: Comprehensive error handling for all potential issues

---

## 🔧 Technical Details

### 🏗️ Architecture

- **🖥️ Frontend**: Flask web application with HTML templates
- **⚙️ Backend**: Python scripts handling transcript extraction and AI summarization
- **🤖 AI Integration**: Google Gemini API for natural language processing

### 📦 Dependencies

```
┌─────────────────────────────┬───────────────────────────────────────┐
│ Python 3.x                  │ Core programming language             │
├─────────────────────────────┼───────────────────────────────────────┤
│ Flask                       │ Web framework for the interface       │
├─────────────────────────────┼───────────────────────────────────────┤
│ yt-dlp                      │ YouTube transcript extraction tool    │
├─────────────────────────────┼───────────────────────────────────────┤
│ markdown                    │ For converting markdown to HTML       │
├─────────────────────────────┼───────────────────────────────────────┤
│ Google Generative AI (genai)│ AI model integration                  │
└─────────────────────────────┴───────────────────────────────────────┘
```

---

## 📥 Installation

1️⃣ **Clone the repository:**
   ```bash
   git clone [repository URL]
   cd "Podcast Summeriser"
   ```

2️⃣ **Install required dependencies:**
   ```bash
   pip install flask google-generativeai yt-dlp markdown
   ```

3️⃣ **Set up the Gemini API key as an environment variable:**
   ```bash
   # On Windows
   set GEMINI_API_KEY=your_api_key_here
   
   # On macOS/Linux
   export GEMINI_API_KEY=your_api_key_here
   ```

---

## 🎮 Usage

1️⃣ **Start the Flask application:**
   ```bash
   python app.py
   ```

2️⃣ **Open a web browser and navigate to:**
   ```
   http://127.0.0.1:5000/
   ```

3️⃣ **Enter a YouTube URL containing the podcast or video you want to summarize**

4️⃣ **Click the "Summarize" button**

5️⃣ **View the generated summary in the results page**

---

## ⚙️ How It Works

### 📝 Transcript Extraction

```mermaid
graph TD
    A[YouTube URL Input] --> B[Download Subtitles]
    B --> C[Process VTT Format]
    C --> D[Clean & Format Text]
    D --> E[Structured Transcript]
```

The application uses yt-dlp to:
1. Connect to the provided YouTube URL
2. Download the English subtitles/captions (in VTT format)
3. Process the subtitle file to extract clean text
4. Format the text into proper sentences and paragraphs

### 🧠 AI Summarization

```mermaid
graph TD
    A[Cleaned Transcript] --> B[Send to Gemini API]
    B --> C[AI Processing]
    C --> D[Generate Structured Summary]
    D --> E[Return Markdown Format]
```

The cleaned transcript is then:
1. Sent to Google's Gemini 2.0 Pro model
2. Processed with a prompt instructing the model to create a structured summary with key points, themes, and insights
3. Returned in markdown format for easy rendering and display

---

## 📁 Folder Structure

```
Podcast Summeriser/
├── frontend/
│   ├── app.py           # Main Flask application
│   ├── static/          # CSS, JavaScript, and other static files
│   └── templates/       # HTML templates
│       ├── index.html   # Form for URL input
│       └── result.html  # Page to display summary
```

---

## ❓ Troubleshooting

If you encounter issues:

| Problem | Solution |
|---------|----------|
| **No transcript found** | Ensure the YouTube video has captions available |
| **API errors** | Check that your Gemini API key is correctly set as an environment variable |
| **Installation issues** | Make sure all dependencies are properly installed |
| **VTT parsing errors** | Try with different videos as some caption formats might vary |

---

## 🔮 Future Improvements

- 🌐 Support for multiple languages
- 📑 Option to save summaries to PDF
- 📚 Batch processing of multiple videos
- 🎛️ Custom prompting for different summary styles
- 🔄 Integration with podcast platforms beyond YouTube

---

## 📜 License

[Specify license information here]

---

## 👨‍💻 Credits

Developed with ❤️ by [IamPiklu](https://github.com/IamPiklu)

---

<div align="center">
  <sub>Remember to ⭐ this repository if you found it useful!</sub>
</div>
