import os
import io
import base64
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
import pypdfium2 as pdfium
from PIL import Image

# -------------------- Setup --------------------
load_dotenv()

OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.chatanywhere.org/v1")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Fail early if no key
if not OPENAI_API_KEY:
    st.error("OPENAI_API_KEY missing. Put it in a .env file.")
    st.stop()

client = OpenAI(base_url=OPENAI_BASE_URL, api_key=OPENAI_API_KEY)

st.set_page_config(page_title="Handwritten Math → Text", page_icon="📝")
st.title("📝 Handwritten Math → Clean, Editable Text")

# -------------------- Helpers --------------------
def pil_to_base64_png(im: Image.Image) -> str:
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")

def pdf_bytes_to_png_b64_list(pdf_bytes: bytes, dpi: int = 220) -> list[str]:
    """
    Render every page of a PDF to PNG and return a list of base64 strings.
    Uses pypdfium2 (pure pip, no system deps).
    """
    doc = pdfium.PdfDocument(io.BytesIO(pdf_bytes))
    images_b64 = []
    # Scale: 72 dpi is PDF default, so scale = dpi/72
    scale = dpi / 72.0
    for i in range(len(doc)):
        page = doc[i]
        bitmap = page.render(scale=scale).to_pil()
        images_b64.append(pil_to_base64_png(bitmap))
    return images_b64

def call_vision_on_images_b64(images_b64: list[str], user_prompt: str) -> str:
    """
    Send one or multiple images to the vision model with the correct JSON format.
    """
    # Build content: first a text instruction, then each image_url part
    content = [{"type": "text", "text": user_prompt}]
    for b64 in images_b64:
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:image/png;base64,{b64}"}
        })

    resp = client.chat.completions.create(
        model="gpt-4o-mini",  # vision-capable; change if you prefer
        messages=[{"role": "user", "content": content}],
        temperature=0
    )
    return resp.choices[0].message.content

DEFAULT_PROMPT = (
    "Extract all handwritten mathematical questions, steps, and final answers from the page. "
    "Return clean, editable text only what is written in the given image or pdf. Use LaTeX for formulas where helpful, but avoid unnecessary formatting. "
    "Keep the order and label questions (e.g., Q11(b))."
)

# -------------------- UI --------------------
uploaded = st.file_uploader(
    "Upload a scanned handwritten PDF or an image",
    type=["pdf", "png", "jpg", "jpeg", "webp"]
)

prompt = st.text_area("Instruction (optional)", value=DEFAULT_PROMPT, height=120)

if uploaded:
    # Show preview for images
    if uploaded.type.startswith("image/"):
        st.image(uploaded, caption="Preview", use_container_width=True)

    if st.button("Extract Text", type="primary"):
        with st.spinner("Sending to vision model…"):
            try:
                raw = uploaded.read()
                images_b64: list[str] = []

                if uploaded.type == "application/pdf":
                    # Render every page of the PDF to images
                    images_b64 = pdf_bytes_to_png_b64_list(raw, dpi=220)
                    if not images_b64:
                        st.error("Could not render PDF pages.")
                        st.stop()
                else:
                    # Single image → base64
                    # Normalize to PNG for consistency
                    img = Image.open(io.BytesIO(raw)).convert("RGB")
                    images_b64 = [pil_to_base64_png(img)]

                output_text = call_vision_on_images_b64(images_b64, prompt)

                st.subheader("✅ Extracted Text (Editable)")
                st.text_area("Result", output_text, height=400)

                # Download button
                st.download_button(
                    "Download as .txt",
                    data=output_text.encode("utf-8"),
                    file_name="extracted_text.txt",
                    mime="text/plain",
                )

            except Exception as e:
                st.error(f"{type(e).__name__}: {e}")
