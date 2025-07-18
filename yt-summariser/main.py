import os
import streamlit as st
import google.generativeai as genai
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, VideoUnavailable
from dotenv import load_dotenv

# ✅ Load environment variables
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# ✅ Configure Gemini
genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-1.5-flash")

# ✅ Functions
def get_transcript(video_id):
    try:
        transcript = YouTubeTranscriptApi.get_transcript(video_id)
        return " ".join([t["text"] for t in transcript])
    except VideoUnavailable:
        return "❌ Error: Video is unavailable."
    except TranscriptsDisabled:
        return "❌ Error: Transcripts are disabled for this video."
    except Exception as e:
        return f"❌ Error fetching transcript: {e}"

def summarize_with_gemini(text):
    if len(text) > 10000:
        text = text[:10000]  # Trim to Gemini's input limit
    prompt = f"Summarize this YouTube video transcript:\n\n{text}"
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"❌ Error during summarization: {e}"

# ✅ Streamlit UI
st.set_page_config(page_title="YouTube Video Summarizer", layout="centered")
st.title("📺 YouTube Video Summarizer with Gemini")

video_url = st.text_input("Enter YouTube Video URL ")

if st.button("Summarize"):
    if "watch?v=" in video_url:
        video_id = video_url.split("watch?v=")[-1][:11]
        with st.spinner("Fetching transcript..."):
            transcript = get_transcript(video_id)

        if transcript.startswith("❌"):
            st.error(transcript)
        else:
            st.success("Transcript fetched successfully!")
            with st.spinner("Summarizing with Gemini..."):
                summary = summarize_with_gemini(transcript)
                st.markdown("### 📝 Summary")
                st.write(summary)
    else:
        st.warning("Please enter a valid YouTube video URL.")
