import io
from pathlib import Path
import numpy as np
import streamlit as st
from codec import Encoder, Decoder
from models import ImageFile, TextMessage, FileMessage
from reports import ReportManager
try:
    from secure import RandomLSB, Cipher  # Level 3
except ModuleNotFoundError:
    RandomLSB = Cipher = None

log = ReportManager().log

def security():
    pw = st.text_input("Password (optional)", type="password") if Cipher else ""
    return (RandomLSB(pw), Cipher(pw)) if pw else (None, None)

def hide():
    st.subheader("Paigham chhupao")
    left, right = st.columns(2)
    with left:
        up = st.file_uploader("Cover tasveer", ["png", "bmp", "jpg", "jpeg"])
        mode = st.radio("Kya chhupana hai?", ["Text", "File"], horizontal=True)
        if mode == "Text":
            text = st.text_area("Paigham")
            msg = TextMessage(text) if text else None
        else:
            f = st.file_uploader("Secret file")
            msg = FileMessage(f.name, f.getvalue()) if f else None
        strategy, cipher = security()
    if not up:
        right.info("Pehle tasveer upload karo.")
        return
    image = ImageFile(up)
    used = len(msg.pack(cipher)) if msg else 0
    total = image.pixels.size // 8
    right.image(image.pixels, caption="Original")
    right.progress(min(used / total, 1.0), text=f"Capacity: {used:,} / {total:,} bytes")
    if left.button("Chhupao", type="primary", disabled=not msg):
        try:
            out = Encoder(strategy).encode(image, msg, cipher)
        except ValueError as e:
            log("hide", up.name, used, "failed")
            left.error(str(e))
            return
        buf = io.BytesIO()
        ImageFile.save(out, buf)
        name = f"stego_{Path(up.name).stem}.png"
        Path("data/output").mkdir(parents=True, exist_ok=True)
        Path("data/output", name).write_bytes(buf.getvalue())
        log("hide", up.name, used)
        diff = np.any(out != image.pixels, axis=2).astype(np.uint8) * 255
        a, b = st.columns(2)
        a.image(out, caption="Stego tasveer")
        b.image(diff, caption=f"Badle hue pixels: {int((diff > 0).sum()):,}")
        st.download_button("PNG download karo", buf.getvalue(), name, "image/png")

def reveal():
    st.subheader("Paigham nikalo")
    up = st.file_uploader("Stego tasveer", ["png", "bmp"])
    strategy, cipher = security()
    if up and st.button("Nikalo", type="primary"):
        try:
            msg = Decoder(strategy).decode(ImageFile(up), cipher)
        except ValueError as e:
            log("reveal", up.name, 0, "failed")
            st.error(str(e))
            return
        log("reveal", up.name, len(msg.to_bytes()))
        if isinstance(msg, TextMessage):
            st.code(msg.text, language=None)
        else:
            st.download_button(f"{msg.name} download karo", msg.content, Path(msg.name).name)

PAGES = {"Hide": hide, "Reveal": reveal}