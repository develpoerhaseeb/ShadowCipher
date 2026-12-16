import io
import streamlit as st
from PIL import Image
from codec import Encoder, Decoder
from models import ImageFile, TextMessage
from secure import RandomLSB, Cipher
from keys import LockCipher, KeyCipher, new_keys

def survival():
    st.subheader("Survival test")
    st.write("Dekho paigham JPEG compression (jaise social apps karti hain) ke baad bachta hai ya nahi.")
    up = st.file_uploader("Stego PNG", ["png"])
    pw = st.text_input("Password (agar lagaya tha)", type="password")
    quality = st.slider("JPEG quality", 30, 100, 90)
    if not (up and st.button("Test chalao", type="primary")): return
    buf = io.BytesIO()
    Image.open(up).convert("RGB").save(buf, "JPEG", quality=quality)
    for label, src in (("Original PNG", up), ("JPEG ke baad", buf)):
        src.seek(0)
        try:
            Decoder(RandomLSB(pw) if pw else None).decode(ImageFile(src), Cipher(pw) if pw else None)
            st.success(f"{label}: paigham zinda hai")
        except (ValueError, KeyError):
            st.error(f"{label}: paigham nahi mila")

def lock_and_key():
    st.subheader("Taala aur chaabi")
    make, send, read = st.tabs(["1. Chaabi banao", "2. Paigham bhejo", "3. Paigham dekho"])
    with make:
        if st.button("Naya taala aur chaabi banao"):
            st.session_state.keys = new_keys()
        if "keys" in st.session_state:
            public, private = st.session_state.keys
            st.download_button("Taala (dost ko bhejo)", public, "mera_taala.pem")
            st.download_button("Chaabi (sirf apne paas)", private, "meri_chaabi.pem")
    with send:
        lock = st.file_uploader("Dost ka taala", ["pem"])
        pic = st.file_uploader("Tasveer", ["png", "bmp", "jpg", "jpeg"])
        text = st.text_area("Paigham")
        if st.button("Taala laga ke chhupao", type="primary", disabled=not (lock and pic and text)):
            try:
                out = Encoder().encode(ImageFile(pic), TextMessage(text), LockCipher(lock.getvalue()))
            except (ValueError, TypeError) as e:
                st.error(f"Nahi ho saka: {e}")
            else:
                buf = io.BytesIO()
                ImageFile.save(out, buf)
                st.download_button("Locked PNG download karo", buf.getvalue(), "locked.png", "image/png")
    with read:
        key = st.file_uploader("Meri chaabi", ["pem"])
        got = st.file_uploader("Mili hui PNG", ["png", "bmp"])
        if st.button("Kholo", type="primary", disabled=not (key and got)):
            try:
                msg = Decoder().decode(ImageFile(got), KeyCipher(key.getvalue()))
                st.code(getattr(msg, "text", "Ye file hai."), language=None)
            except (ValueError, TypeError, KeyError) as e:
                st.error(f"Nahi khula: {e}")

PAGES = {"Taala aur chaabi": lock_and_key, "Survival test": survival}