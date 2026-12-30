import hashlib
import html
import json

import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-3.5-flash-lite"
EMOJIS = {
    "Happy": "😄", "Sad": "😢", "Angry": "😠", "Surprised": "😲",
    "Fearful": "😨", "Disgusted": "🤢", "Neutral": "😐",
}

st.set_page_config(
    page_title="Mood Lens", page_icon="🧠", layout="wide", initial_sidebar_state="expanded"
)

st.markdown(
    """
    <style>
    [data-testid="stHeader"] {background: transparent;}
    .block-container {max-width: 900px; padding-top: 3rem;}
    .brand {font-size: 1.5rem; font-weight: 800; color: #22d3ee; margin-bottom: 18px;}
    [data-testid="stSidebar"] button {justify-content: flex-start; border-radius: 10px;}
    .tag {color: #94a3b8; font-size: .85rem; border: 1px solid #1e293b;
          border-radius: 12px; padding: 12px; margin-top: 24px;}
    .title {font-size: 2rem; font-weight: 800; color: #0f172a;}
    .sub {color: #64748b; margin-bottom: 16px;}
    [data-testid="stFileUploaderDropzone"] {background: #ffffff; border: 2px dashed #67c7da;
        border-radius: 14px; min-height: 170px; flex-direction: column;
        justify-content: center; align-items: center; gap: 10px;}
    [data-testid="stImage"] img {border-radius: 14px;}
    .panel {background: #ffffff; border: 1px solid #dbe4ee; border-radius: 16px;
            padding: 20px; color: #0f172a; margin-bottom: 14px;}
    .result {background: #ecfeff; border-color: #a5f3fc;}
    .emotion {font-size: 2.4rem; font-weight: 800; color: #0e7490;}
    .track {background: #e2e8f0; border-radius: 6px; height: 8px; margin: 4px 0 12px;}
    .fill {background: #0891b2; height: 8px; border-radius: 6px;}
    .row {display: flex; justify-content: space-between;}
    </style>
    """,
    unsafe_allow_html=True,
)

state = st.session_state
state.setdefault("page", "Detect")
state.setdefault("history", [])

PAGES = {"Detect": "😊", "History": "🕘", "How it works": "⚙️", "About": "ℹ️"}


def go(page):
    state.page = page


with st.sidebar:
    st.markdown('<div class="brand">🧠 Mood Lens</div>', unsafe_allow_html=True)
    for name, icon in PAGES.items():
        st.button(
            f"{icon}  {name}",
            on_click=go,
            args=(name,),
            type="primary" if state.page == name else "tertiary",
            width="stretch",
        )
    st.markdown('<div class="tag">See the feeling behind the face.</div>', unsafe_allow_html=True)


def analyse(data, mime_type):
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    prompt = (
        "Look only at the facial expression in this picture. Do not identify the person. "
        'Reply in JSON with: "face" (true or false), "scores" (an object giving a '
        f"percentage for each of {', '.join(EMOJIS)}, adding up to 100) and "
        '"reason" (one short sentence).'
    )
    response = client.models.generate_content(
        model=MODEL,
        contents=[types.Part.from_bytes(data=data, mime_type=mime_type), prompt],
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return json.loads(response.text)


def bar(label, value):
    return (
        f'<div class="row"><span>{label}</span><span>{value}%</span></div>'
        f'<div class="track"><div class="fill" style="width:{value}%"></div></div>'
    )


def heading(title, subtitle):
    st.markdown(
        f'<div class="title">{title}</div><div class="sub">{subtitle}</div>',
        unsafe_allow_html=True,
    )


if state.page == "Detect":
    heading("Emotion Detection", "Upload a face image to predict the emotion.")
    upload_tab, camera_tab = st.tabs(["📁 Upload", "📷 Camera"])
    with upload_tab:
        uploaded = st.file_uploader(
            "Upload a face image", type=["jpg", "jpeg", "png"], label_visibility="collapsed"
        )
    with camera_tab:
        taken = None
        if st.toggle("Turn on camera"):
            taken = st.camera_input("Take a photo", label_visibility="collapsed")
    photo = taken or uploaded

    if photo:
        data = photo.getvalue()
        key = hashlib.sha256(data).hexdigest()
        try:
            if state.get("key") != key:
                with st.spinner("Reading the expression..."):
                    state.result = analyse(data, photo.type)
                    state.key = key
                    state.new = True
            result = state.result
            left, right = st.columns(2, gap="medium")
            left.image(data, width="stretch")
            if not result["face"]:
                right.warning("No face found. Try a clear, front-facing photo.")
            else:
                scores = {
                    name: max(0, min(100, int(result["scores"].get(name, 0)))) for name in EMOJIS
                }
                ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
                top, confidence = ranked[0]
                if state.pop("new", False):
                    state.history.insert(0, (data, top, confidence))
                right.markdown(
                    f'<div class="panel result">Predicted emotion:'
                    f'<div class="emotion">{top} {EMOJIS[top]}</div>'
                    f'{bar("Confidence", confidence)}'
                    f'{html.escape(str(result["reason"]))}</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    '<div class="panel"><b>Emotion scale</b><br><br>'
                    + "".join(bar(f"{EMOJIS[name]} {name}", value) for name, value in ranked)
                    + "</div>",
                    unsafe_allow_html=True,
                )
        except Exception as error:
            st.error(f"Something went wrong: {error}")

elif state.page == "History":
    heading("History", "Photos checked since you opened this page.")
    if not state.history:
        st.info("Nothing here yet.")
    else:
        for image, emotion, confidence in state.history:
            left, right = st.columns([1, 3])
            left.image(image, width="stretch")
            right.markdown(f"### {emotion} {EMOJIS[emotion]}\nConfidence: {confidence}%")
        st.button("Clear history", on_click=state.history.clear)

elif state.page == "How it works":
    heading("How it works", "From photo to emotion in three steps.")
    st.markdown(
        "1. Upload a photo or take one with your camera.\n"
        "2. Google Gemini, a pretrained model, reads the facial expression.\n"
        "3. You see the main emotion, a confidence score and the full scale."
    )

else:
    heading("About", "About Mood Lens.")
    st.markdown(
        "Mood Lens predicts emotion from facial expressions.\n\n"
        "Photos are sent to Google for analysis. Scores are the model's estimates "
        "and may not reflect how a person really feels."
    )
