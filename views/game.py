"""Raaz Dhoondo: 3 tasveerein, ek mein raaz."""
import io, random, secrets
import numpy as np
import streamlit as st
from PIL import Image, ImageDraw
from codec import Encoder, Decoder
from models import ImageFile, TextMessage

SENTENCE = ["Khazana", "purani", "library", "ke", "peeche"]

class Game:
    def __init__(self):
        self.round, self.lives, self.score, self.found, self.note = 0, 3, 0, [], ""
        self.new_round()

    @property
    def over(self): return self.lives == 0 or self.round == len(SENTENCE)

    def new_round(self):
        img = Image.new("RGB", (300, 200), (40, 90, 160))
        d = ImageDraw.Draw(img)
        x, y = random.randint(40, 240), random.randint(20, 60)
        d.ellipse([x, y, x + 36, y + 36], fill=(250, 200, 80))
        d.polygon([(0, 200), (random.randint(60, 140), 70), (230, 200)], fill=(30, 60, 100))
        d.polygon([(90, 200), (random.randint(190, 260), 90), (300, 200)], fill=(20, 44, 76))
        clean = np.array(img)
        buf = io.BytesIO()
        ImageFile.save(clean, buf)
        secret = TextMessage(SENTENCE[self.round] + "\n" + secrets.token_hex(2500))
        self.answer, self.xray = random.randrange(3), False
        self.pics = [clean] * 3
        self.pics[self.answer] = Encoder().encode(ImageFile(buf), secret)

    def use_xray(self):
        self.xray, self.score = True, self.score - 50

    def guess(self, choice):
        if choice == self.answer:
            buf = io.BytesIO()
            ImageFile.save(self.pics[choice], buf)
            word = Decoder().decode(ImageFile(buf)).text.split("\n")[0]
            self.found.append(word)
            self.score += 100
            self.round += 1
            self.note = f"Sahi! Tasveer se lafz nikla: {word}"
        else:
            self.lives -= 1
            self.note = "Ghalat tasveer. Ek jaan gayi..."
        if not self.over: self.new_round()

def play():
    st.subheader("Raaz Dhoondo")
    st.write("Ek jasoos ne paigham 5 hisson mein chhupaya hai. 3 ghaltiyan, aur raaz hamesha ke liye gum.")
    if "game" not in st.session_state: st.session_state.game = Game()
    g = st.session_state.game
    a, b, c = st.columns(3)
    a.metric("Jaanein", "\u2764\ufe0f" * g.lives or "0")
    b.metric("Score", g.score)
    c.metric("Round", f"{min(g.round + 1, 5)} / 5")
    st.code(" ".join(g.found + ["\u2588\u2588\u2588\u2588\u2588"] * (5 - len(g.found))), language=None)
    if g.note: st.info(g.note)
    if g.over:
        if g.lives: st.success("Raaz khul gaya! Aap jeet gaye."); st.balloons()
        else: st.error("Mission fail. Raaz chhupa hi reh gaya.")
        st.button("Dobara khelo", on_click=lambda: st.session_state.pop("game"))
        return
    for i, col in enumerate(st.columns(3)):
        col.image(g.pics[i], caption=f"Tasveer {i + 1}", output_format="PNG")
        if g.xray: col.image((g.pics[i] & 1) * 255, caption="X-ray", output_format="PNG")
        col.button(f"Raaz {i + 1} mein hai", key=f"guess{i}", on_click=g.guess, args=(i,))
    st.button("X-ray lagao (-50 score)", on_click=g.use_xray, disabled=g.xray)

PAGES = {"Raaz Dhoondo (game)": play}