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
        "1 · Сабақ / Урок",
        "Орта білім беру ұйымы педагогінің сабағын (оқу сабағын, іс-шарасын) бақылау парағы",
        "https://github.com/aidarpavl/Poseshenie-zavuch/blob/main/1%20zavuch_poseshenie.html",
    ),
    (
        "2 · Қосымша / Доп. обр.: сабақ / урок",
        "Қосымша білім беру педагогінің сабағын (іс-шарасын) бақылау парағы",
        "https://github.com/aidarpavl/Poseshenie-zavuch/blob/main/2%20%D2%9A%D0%BE%D1%81%D1%8B%D0%BC%D1%88%D0%B0%20%D0%B1%D1%96%D0%BB%D1%96%D0%BC%20%D0%B1%D0%B5%D1%80%D1%83%20%D0%B1%D0%B0%D2%9B%D1%8B%D0%BB%D0%B0%D1%83%20%D0%BF%D0%B0%D1%80%D0%B0%D2%93%D1%8B.html",
    ),
    (
        "3 · Орта / Средн.: профиль",
        "Орта білім беру ұйымы педагогінің кәсіби цифрлық профилін бағалау парағы",
        "https://github.com/aidarpavl/Poseshenie-zavuch/blob/main/3%20%D2%9A%D0%BE%D1%81%D1%8B%D0%BC%D1%88%D0%B0%20%D0%B1%D1%96%D0%BB%D1%96%D0%BC%20%D0%B1%D0%B5%D1%80%D1%83%20%D0%B1%D0%B0%D2%9B%D1%8B%D0%BB%D0%B0%D1%83%20%D0%BF%D0%B0%D1%80%D0%B0%D2%93%D1%8B%20(1).html",
    ),
    (
        "4 · Қосымша / Доп. обр.: профиль",
        "Қосымша білім беру педагогының кәсіби цифрлық профилін бағалау парағы",
        "https://github.com/aidarpavl/Poseshenie-zavuch/blob/main/4%20bagalau_cifrlyk_profil%20(2).html",
    ),
    (
        "5 · Жас мұғалімдер / Молодые",
        "Жас мұғалімдердің бір-бірінің сабағын бағалау парағы",
        "https://github.com/aidarpavl/Poseshenie-zavuch/blob/main/5%20molodoy%20spec%20pocesh.html",
    ),
]

# Бет тақырыптарының орысша нұсқасы (PAGES-тегі ретпен)
TITLES_RU = [
    "Лист наблюдения урока (учебного занятия, мероприятия) педагога организации среднего образования",
    "Лист наблюдения урока (мероприятия) педагога дополнительного образования",
    "Оценочный лист профессионального цифрового профиля педагога организации среднего образования",
    "Оценочный лист профессионального цифрового профиля педагога дополнительного образования",
    "Лист взаимной оценки уроков молодых учителей",
]

UI = {
    "kk": {
        "title": "Завучтың сабаққа қатысу парақтары", "settings": "Баптаулар", "lang": "Тіл / Язык",
        "height": "Бет биіктігі (px)", "refresh": "GitHub-тан жаңарту", "source": "Дереккөз",
        "open": "GitHub-та ашу", "local": "GitHub қолжетімсіз, репозиторийдегі жергілікті көшірме көрсетілді.",
    },
    "ru": {
        "title": "Листы посещения уроков завучем", "settings": "Настройки", "lang": "Тіл / Язык",
        "height": "Высота страницы (px)", "refresh": "Обновить из GitHub", "source": "Источник",
        "open": "Открыть на GitHub", "local": "GitHub недоступен, показана локальная копия из репозитория.",
    },
}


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

if "lang" not in st.session_state:
    st.session_state["lang"] = "kk"

with st.sidebar:
    st.radio(UI[st.session_state["lang"]]["lang"], ["kk", "ru"], key="lang", horizontal=True,
             format_func=lambda c: "Қазақша" if c == "kk" else "Русский")
    lang = st.session_state["lang"]
    T = UI[lang]
    st.header(T["settings"])
    height = st.slider(T["height"], 700, 3500, 1900, 100)
    if st.button(T["refresh"]):
        st.cache_data.clear()
        st.rerun()
    st.caption(f"{T['source']}: github.com/{REPO} ({BRANCH})")

# Тілді беттерге жібереміз: беттер бір origin-де (localStorage ортақ), сондықтан iframe-дер қайта жүктелмейді,
# енгізілген мәтін жоғалмайды.
components.html(
    f"<script>try{{localStorage.setItem('ui_lang','{lang}')}}catch(e){{}}</script>", height=0)

st.title(T["title"])

# Беттердің өз ҚАЗ/РУС ауыстырғышы Streamlit-те жасырылады (тіл бүйір тақтасынан таңдалады).
PREFIX = "<script>window.__HIDE_LANG__=true;</script>"

tabs = st.tabs([p[0] for p in PAGES])
for i, (tab, (_label, title, url)) in enumerate(zip(tabs, PAGES)):
    with tab:
        st.subheader(title if lang == "kk" else TITLES_RU[i])
        try:
            source, html = load_html(url)
        except Exception as exc:
            st.error(str(exc))
            st.link_button(T["open"], url)
            continue
        if source == "local":
            st.caption(T["local"])
        components.html(PREFIX + html, height=height, scrolling=True)
