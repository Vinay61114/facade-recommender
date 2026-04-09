import streamlit as st
import anthropic
import base64
from PIL import Image
import io
import json

st.set_page_config(
    page_title="Window Covering Advisor",
    page_icon="🪟",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Serif+Display&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .main { background-color: #f8f7f4; }
    .block-container { padding: 2rem 3rem 3rem 3rem; max-width: 1100px; }

    h1 { font-family: 'DM Serif Display', serif; font-size: 2.4rem; color: #1a1a1a; font-weight: 400; }
    h2 { font-family: 'DM Sans', sans-serif; font-size: 1.1rem; font-weight: 500; color: #1a1a1a; }
    h3 { font-family: 'DM Sans', sans-serif; font-weight: 500; color: #1a1a1a; }

    .stButton > button {
        background: #1a1a1a;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.65rem 2rem;
        font-family: 'DM Sans', sans-serif;
        font-size: 0.95rem;
        font-weight: 500;
        width: 100%;
        transition: background 0.2s;
    }
    .stButton > button:hover { background: #333; border: none; color: white; }

    .facade-card {
        background: white;
        border-radius: 14px;
        padding: 1.4rem 1.6rem;
        margin-bottom: 1rem;
        border: 1px solid #ebebeb;
    }
    .facade-card.primary { border: 2px solid #185FA5; }

    .tag {
        display: inline-block;
        font-size: 0.7rem;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 20px;
        margin-right: 6px;
        margin-bottom: 4px;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }
    .tag-blue { background: #E6F1FB; color: #0C447C; }
    .tag-green { background: #E1F5EE; color: #085041; }
    .tag-amber { background: #FAEEDA; color: #633806; }
    .tag-gray { background: #F1EFE8; color: #444441; }

    .score-bar-bg {
        background: #f0ede8;
        border-radius: 99px;
        height: 6px;
        margin-top: 6px;
        margin-bottom: 12px;
    }
    .score-bar-fill {
        height: 6px;
        border-radius: 99px;
    }

    .facade-summary {
        background: #f0ede8;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 1.5rem;
        font-size: 0.9rem;
        color: #444;
        line-height: 1.6;
    }

    .section-header {
        font-size: 0.72rem;
        font-weight: 600;
        color: #888;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin: 1.5rem 0 0.75rem 0;
    }

    .stRadio > div { gap: 0.4rem; }
    .stRadio label { font-size: 0.92rem; }
    .stMultiSelect > div { font-size: 0.92rem; }

    div[data-testid="stImage"] img {
        border-radius: 12px;
        border: 1px solid #ebebeb;
    }

    .step-badge {
        background: #1a1a1a;
        color: white;
        width: 26px;
        height: 26px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 8px;
    }

    .pro-tip {
        background: #e8f4e8;
        border-left: 3px solid #0F6E56;
        border-radius: 0 10px 10px 0;
        padding: 0.9rem 1.1rem;
        font-size: 0.88rem;
        color: #1a1a1a;
        margin-top: 1rem;
        line-height: 1.6;
    }
</style>
""", unsafe_allow_html=True)


def encode_image(image_file):
    img = Image.open(image_file)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return base64.standard_b64encode(buf.getvalue()).decode("utf-8")


def analyze_facade(image_b64, primary_concern, setting, light_pref):
    client = anthropic.Anthropic(api_key=st.secrets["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"])

    concern_map = {
        "Solar heat gain / glare reduction": "solar heat gain and glare reduction",
        "Privacy while keeping natural light": "privacy while retaining natural light",
        "Aesthetic / interior design upgrade": "aesthetic and interior design improvement",
        "Energy efficiency / insulation": "energy efficiency and insulation",
        "All of the above": "all concerns equally: solar control, privacy, aesthetics, and insulation"
    }
    light_map = {
        "Maximize light — keep it bright": "maximize natural light",
        "Diffuse light — soft and even": "diffuse and soften natural light",
        "Minimize light — full blackout option": "minimize light with blackout capability",
        "Flexible — adjustable throughout the day": "flexible, adjustable light control"
    }
    setting_map = {
        "Commercial office space": "commercial office",
        "Retail / showroom": "retail or showroom",
        "Industrial / warehouse": "industrial or warehouse",
        "Residential": "residential"
    }

    prompt = f"""You are an expert window treatment and facade consultant. Analyze this building image to identify the window/facade type, then provide tailored window covering recommendations.

User preferences:
- Primary concern: {concern_map.get(primary_concern, primary_concern)}
- Setting: {setting_map.get(setting, setting)}
- Light preference: {light_map.get(light_pref, light_pref)}

Respond ONLY with a valid JSON object (no markdown, no backticks):
{{
  "facade_type": "detected facade type in 4-6 words",
  "facade_summary": "2-sentence description of the building facade and what that means for window treatment selection",
  "recommendations": [
    {{
      "rank": 1,
      "name": "Product/treatment name",
      "badge": "best overall|best for insulation|premium aesthetic|budget-friendly|smart building ready",
      "description": "2-sentence explanation of why this fits their specific needs",
      "ratings": {{
        "glare_heat": 4,
        "privacy": 3,
        "light_diffusion": 5,
        "insulation": 3
      }},
      "tags": ["tag1", "tag2", "tag3"],
      "pro_note": "One specific product brand or model recommendation with a practical install tip"
    }}
  ],
  "pro_tip": "One expert installation or specification tip specific to this facade type and setting",
  "overall_note": "One sentence summarizing the ideal approach for this specific building"
}}

Ratings are 1-5. Include 4-5 recommendations total, ranked best to good. Tags should be short (3-5 words each). Tailor everything to the detected facade type and user's preferences."""

    response = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=2000,
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/jpeg",
                        "data": image_b64
                    }
                },
                {"type": "text", "text": prompt}
            ]
        }]
    )

    text = response.content[0].text.strip()
    text = text.replace("```json", "").replace("```", "").strip()
    return json.loads(text)


def render_rating_bar(label, score, color="#185FA5"):
    filled = score
    empty = 5 - score
    pips = f'<span style="color:{color}; font-size:1rem;">{"●" * filled}{"○" * empty}</span>'
    st.markdown(f"""
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:4px;">
        <span style="font-size:0.82rem; color:#666; width:130px; flex-shrink:0;">{label}</span>
        {pips}
    </div>
    """, unsafe_allow_html=True)


def render_recommendation(rec, is_top=False):
    badge_colors = {
        "best overall": ("tag-blue", "★ Best Overall"),
        "best for insulation": ("tag-green", "✦ Best for Insulation"),
        "premium aesthetic": ("tag-amber", "◆ Premium Aesthetic"),
        "budget-friendly": ("tag-amber", "$ Budget-Friendly"),
        "smart building ready": ("tag-green", "⚡ Smart Building Ready"),
    }
    badge_key = rec.get("badge", "").lower()
    badge_class, badge_text = badge_colors.get(badge_key, ("tag-gray", rec.get("badge", "")))

    card_class = "facade-card primary" if is_top else "facade-card"

    tags_html = ""
    for tag in rec.get("tags", []):
        tags_html += f'<span class="tag tag-gray">{tag}</span>'

    st.markdown(f"""
    <div class="{card_class}">
        <span class="tag {badge_class}">{badge_text}</span>
        <h3 style="margin: 8px 0 6px; font-size:1.05rem;">{rec["name"]}</h3>
        <p style="font-size:0.88rem; color:#555; line-height:1.6; margin-bottom:10px;">{rec["description"]}</p>
    </div>
    """, unsafe_allow_html=True)

    with st.container():
        col1, col2 = st.columns([1, 1])
        with col1:
            ratings = rec.get("ratings", {})
            color = "#185FA5" if is_top else "#0F6E56"
            render_rating_bar("Glare / heat control", ratings.get("glare_heat", 3), color)
            render_rating_bar("Privacy", ratings.get("privacy", 3), color)
            render_rating_bar("Light diffusion", ratings.get("light_diffusion", 3), color)
            render_rating_bar("Insulation", ratings.get("insulation", 3), color)
        with col2:
            st.markdown(f"""
            <div style="padding: 0.5rem 0;">
                {tags_html}
            </div>
            <p style="font-size:0.82rem; color:#555; line-height:1.6; margin-top:8px; font-style:italic;">
                {rec.get("pro_note", "")}
            </p>
            """, unsafe_allow_html=True)

    st.markdown("<hr style='border:none; border-top:1px solid #f0ede8; margin: 0.5rem 0 1rem 0;'>", unsafe_allow_html=True)


st.markdown("<h1>Window Covering Advisor 🪟</h1>", unsafe_allow_html=True)
st.markdown("<p style='color:#666; font-size:1rem; margin-top:-0.5rem; margin-bottom:2rem;'>Upload a building photo and tell us your needs — get AI-powered window treatment recommendations tailored to your facade.</p>", unsafe_allow_html=True)

col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    st.markdown('<div class="section-header">① Upload building image</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Upload a roadside or exterior photo",
        type=["jpg", "jpeg", "png", "webp"],
        label_visibility="collapsed"
    )
    if uploaded_file:
        st.image(uploaded_file, use_container_width=True)

    st.markdown('<div class="section-header" style="margin-top:1.5rem;">② Your preferences</div>', unsafe_allow_html=True)

    primary_concern = st.radio(
        "Primary concern",
        options=[
            "Solar heat gain / glare reduction",
            "Privacy while keeping natural light",
            "Aesthetic / interior design upgrade",
            "Energy efficiency / insulation",
            "All of the above"
        ],
        index=4
    )

    setting = st.radio(
        "Building setting",
        options=[
            "Commercial office space",
            "Retail / showroom",
            "Industrial / warehouse",
            "Residential"
        ],
        index=0
    )

    light_pref = st.radio(
        "Light preference",
        options=[
            "Maximize light — keep it bright",
            "Diffuse light — soft and even",
            "Minimize light — full blackout option",
            "Flexible — adjustable throughout the day"
        ],
        index=1
    )

    st.markdown("<div style='margin-top:1.5rem;'>", unsafe_allow_html=True)
    analyze_clicked = st.button("Get recommendations →", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with col_right:
    st.markdown('<div class="section-header">③ Recommendations</div>', unsafe_allow_html=True)

    if analyze_clicked:
        if not uploaded_file:
            st.warning("Please upload a building image first.")
        else:
            with st.spinner("Analyzing facade and generating recommendations..."):
                try:
                    image_b64 = encode_image(uploaded_file)
                    result = analyze_facade(image_b64, primary_concern, setting, light_pref)

                    st.markdown(f"""
                    <div class="facade-summary">
                        <strong>Detected: {result.get("facade_type", "Unknown facade type")}</strong><br>
                        {result.get("facade_summary", "")}
                    </div>
                    """, unsafe_allow_html=True)

                    recs = result.get("recommendations", [])
                    for i, rec in enumerate(recs):
                        render_recommendation(rec, is_top=(i == 0))

                    if result.get("pro_tip"):
                        st.markdown(f"""
                        <div class="pro-tip">
                            <strong>Pro tip:</strong> {result["pro_tip"]}
                        </div>
                        """, unsafe_allow_html=True)

                except json.JSONDecodeError as e:
                    st.error(f"Failed to parse AI response. Please try again. ({e})")
                except Exception as e:
                    st.error(f"Analysis failed: {e}")
    else:
        st.markdown("""
        <div style="background:white; border-radius:14px; border:1px dashed #ddd; padding:3rem 2rem; text-align:center; color:#aaa;">
            <div style="font-size:3rem; margin-bottom:1rem;">🪟</div>
            <p style="font-size:0.95rem; margin:0;">Upload an image and set your preferences,<br>then click <strong>Get recommendations</strong>.</p>
        </div>
        """, unsafe_allow_html=True)
