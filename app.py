"""Завуч сабаққа қатысу бағдарламасы (Streamlit).

5 қойынды, әрқайсысында GitHub-тағы бір HTML бет веб-бет ретінде ашылады.
Іске қосу:  streamlit run app.py
"""
from pathlib import Path
from urllib.parse import quote, unquote

import requests
import streamlit as st
import streamlit.components.v1 as components

REPO = "aidarpavl/Poseshenie-zavuch"
BRANCH = "main"
BASE_DIR = Path(__file__).resolve().parent  # app.py репозиторийдің түбірінде тұрса, GitHub қолжетімсіз болса да жұмыс істейді

# (қойынды атауы, бет тақырыбы, GitHub сілтемесі)
PAGES = [
    (
        "1 · Сабақты бақылау",
        "Орта білім беру ұйымы педагогінің сабағын (оқу сабағын, іс-шарасын) бақылау парағы",
        "https://github.com/aidarpavl/Poseshenie-zavuch/blob/main/1%20zavuch_poseshenie.html",
    ),
    (
        "2 · Қосымша білім: сабақ",
        "Қосымша білім беру педагогінің сабағын (іс-шарасын) бақылау парағы",
        "https://github.com/aidarpavl/Poseshenie-zavuch/blob/main/2%20%D2%9A%D0%BE%D1%81%D1%8B%D0%BC%D1%88%D0%B0%20%D0%B1%D1%96%D0%BB%D1%96%D0%BC%20%D0%B1%D0%B5%D1%80%D1%83%20%D0%B1%D0%B0%D2%9B%D1%8B%D0%BB%D0%B0%D1%83%20%D0%BF%D0%B0%D1%80%D0%B0%D2%93%D1%8B.html",
    ),
    (
        "3 · Орта білім: профиль",
        "Орта білім беру ұйымы педагогінің кәсіби цифрлық профилін бағалау парағы",
        "https://github.com/aidarpavl/Poseshenie-zavuch/blob/main/3%20%D2%9A%D0%BE%D1%81%D1%8B%D0%BC%D1%88%D0%B0%20%D0%B1%D1%96%D0%BB%D1%96%D0%BC%20%D0%B1%D0%B5%D1%80%D1%83%20%D0%B1%D0%B0%D2%9B%D1%8B%D0%BB%D0%B0%D1%83%20%D0%BF%D0%B0%D1%80%D0%B0%D2%93%D1%8B%20(1).html",
    ),
    (
        "4 · Қосымша білім: профиль",
        "Қосымша білім беру педагогының кәсіби цифрлық профилін бағалау парағы",
        "https://github.com/aidarpavl/Poseshenie-zavuch/blob/main/4%20bagalau_cifrlyk_profil%20(2).html",
    ),
    (
        "5 · Жас мұғалімдер",
        "Жас мұғалімдердің бір-бірінің сабағын бағалау парағы",
        "https://github.com/aidarpavl/Poseshenie-zavuch/blob/main/5%20molodoy%20spec%20pocesh.html",
    ),
]


def repo_path(blob_url: str) -> str:
    """https://github.com/<repo>/blob/<branch>/<path> -> <path> (декодталған)."""
    marker = f"/blob/{BRANCH}/"
    return unquote(blob_url.split(marker, 1)[1])


def raw_url(blob_url: str) -> str:
    return f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/{quote(repo_path(blob_url))}"


@st.cache_data(ttl=300, show_spinner=False)
def load_html(blob_url: str) -> tuple[str, str]:
    """HTML мәтінін және қайдан алынғанын қайтарады: ('github'|'local', html)."""
    headers = {}
    token = st.secrets.get("GITHUB_TOKEN", None) if hasattr(st, "secrets") else None
    try:
        if token:  # жабық репозиторий үшін (қосымша)
            api = f"https://api.github.com/repos/{REPO}/contents/{quote(repo_path(blob_url))}?ref={BRANCH}"
            headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.raw+json"}
            r = requests.get(api, headers=headers, timeout=15)
        else:
            r = requests.get(raw_url(blob_url), timeout=15)
        r.raise_for_status()
        r.encoding = "utf-8"
        return "github", r.text
    except Exception as exc:  # желі/рұқсат қатесі болса, жергілікті көшірмені қолданамыз
        local = BASE_DIR / repo_path(blob_url)
        if local.is_file():
            return "local", local.read_text(encoding="utf-8")
        raise RuntimeError(f"GitHub-тан жүктеу мүмкін болмады ({exc}); жергілікті файл да жоқ: {local.name}") from exc


st.set_page_config(page_title="Сабаққа қатысу — завуч", page_icon="📋", layout="wide")

with st.sidebar:
    st.header("Баптаулар")
    height = st.slider("Бет биіктігі (px)", 700, 3500, 1900, 100)
    if st.button("GitHub-тан жаңарту"):
        st.cache_data.clear()
        st.rerun()
    st.caption(f"Дереккөз: github.com/{REPO} ({BRANCH})")

st.title("Завучтың сабаққа қатысу парақтары")

tabs = st.tabs([p[0] for p in PAGES])
for tab, (_label, title, url) in zip(tabs, PAGES):
    with tab:
        st.subheader(title)
        try:
            source, html = load_html(url)
        except Exception as exc:
            st.error(str(exc))
            st.link_button("GitHub-та ашу", url)
            continue
        if source == "local":
            st.caption("GitHub қолжетімсіз, репозиторийдегі жергілікті көшірме көрсетілді.")
        components.html(html, height=height, scrolling=True)
        st.link_button("GitHub-тағы файл", url)
