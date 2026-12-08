"""Завуч сабаққа қатысу бағдарламасы / Программа посещения уроков завучем (Streamlit).

5 қойынды / 5 вкладок. Тіл батырмасы (ҚАЗ / РУС) сәйкес HTML файлды ашады:
  *_kk.html — қазақша,  *_ru.html — русская версия.
Барлық 10 файл GitHub репозиторийінің түбірінде тұруы керек.
Іске қосу / Запуск:  streamlit run app.py
"""
from pathlib import Path
from urllib.parse import quote

import requests
import streamlit as st
import streamlit.components.v1 as components

REPO = "aidarpavl/Poseshenie-zavuch"
BRANCH = "main"
FOLDER = ""  # файлдар репозиторий түбірінде; ішкі папкада болса, мысалы "html/"
BASE_DIR = Path(__file__).resolve().parent  # GitHub қолжетімсіз болса, жергілікті көшірме алынады

# (файл атауының негізі, қойынды атауы {тіл}, бет тақырыбы {тіл})
PAGES = [
    ("1_zavuch_poseshenie",
     {"kk": "1 · Сабақ", "ru": "1 · Урок"},
     {"kk": "Орта білім беру ұйымы педагогінің сабағын (оқу сабағын, іс-шарасын) бақылау парағы",
      "ru": "Лист наблюдения урока (учебного занятия, мероприятия) педагога организации среднего образования"}),
    ("2_qosymsha_bilim_sabaq",
     {"kk": "2 · Қосымша білім: сабақ", "ru": "2 · Доп. образование: урок"},
     {"kk": "Қосымша білім беру педагогінің сабағын (іс-шарасын) бақылау парағы",
      "ru": "Лист наблюдения урока (мероприятия) педагога дополнительного образования"}),
    ("3_qosymsha_bilim_sabaq_kopiya",
     {"kk": "3 · Орта білім: профиль", "ru": "3 · Средн. образование: профиль"},
     {"kk": "Орта білім беру ұйымы педагогінің кәсіби цифрлық профилін бағалау парағы",
      "ru": "Оценочный лист профессионального цифрового профиля педагога организации среднего образования"}),
    ("4_cifrlyk_profil",
     {"kk": "4 · Қосымша білім: профиль", "ru": "4 · Доп. образование: профиль"},
     {"kk": "Қосымша білім беру педагогының кәсіби цифрлық профилін бағалау парағы",
      "ru": "Оценочный лист профессионального цифрового профиля педагога дополнительного образования"}),
    ("5_molodoy_spec_pocesh",
     {"kk": "5 · Жас мұғалімдер", "ru": "5 · Молодые учителя"},
     {"kk": "Жас мұғалімдердің бір-бірінің сабағын бағалау парағы",
      "ru": "Лист взаимной оценки уроков молодых учителей"}),
]

UI = {
    "kk": {"title": "Завучтың сабаққа қатысу парақтары", "settings": "Баптаулар",
           "height": "Бет биіктігі (px)", "refresh": "GitHub-тан жаңарту", "source": "Дереккөз",
           "open": "GitHub-та ашу",
           "local": "GitHub қолжетімсіз, репозиторийдегі жергілікті көшірме көрсетілді.",
           "err": "GitHub-тан жүктеу мүмкін болмады"},
    "ru": {"title": "Листы посещения уроков завучем", "settings": "Настройки",
           "height": "Высота страницы (px)", "refresh": "Обновить из GitHub", "source": "Источник",
           "open": "Открыть на GitHub",
           "local": "GitHub недоступен, показана локальная копия из репозитория.",
           "err": "Не удалось загрузить с GitHub"},
}


def repo_path(base: str, lang: str) -> str:
    return f"{FOLDER}{base}_{lang}.html"


def blob_url(base: str, lang: str) -> str:
    return f"https://github.com/{REPO}/blob/{BRANCH}/{quote(repo_path(base, lang))}"


def raw_url(path: str) -> str:
    return f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/{quote(path)}"


@st.cache_data(ttl=300, show_spinner=False)
def load_html(path: str) -> tuple[str, str]:
    """('github'|'local', html). Жабық репозиторий үшін secrets-те GITHUB_TOKEN болса, API қолданылады."""
    try:
        token = st.secrets.get("GITHUB_TOKEN", None)
    except Exception:
        token = None
    try:
        if token:
            api = f"https://api.github.com/repos/{REPO}/contents/{quote(path)}?ref={BRANCH}"
            r = requests.get(api, headers={"Authorization": f"Bearer {token}",
                                           "Accept": "application/vnd.github.raw+json"}, timeout=15)
        else:
            r = requests.get(raw_url(path), timeout=15)
        r.raise_for_status()
        r.encoding = "utf-8"
        return "github", r.text
    except Exception as exc:
        local = BASE_DIR / path
        if local.is_file():
            return "local", local.read_text(encoding="utf-8")
        raise RuntimeError(f"{exc}; {local.name}") from exc


st.set_page_config(page_title="Сабаққа қатысу — завуч", page_icon="📋", layout="wide")

if "lang" not in st.session_state:
    st.session_state["lang"] = "kk"

head_l, head_r = st.columns([5, 1])
with head_r:
    st.radio("Тіл / Язык", ["kk", "ru"], key="lang", horizontal=True,
             format_func=lambda c: "ҚАЗ" if c == "kk" else "РУС")
lang = st.session_state["lang"]
T = UI[lang]
with head_l:
    st.title(T["title"])

with st.sidebar:
    st.header(T["settings"])
    height = st.slider(T["height"], 700, 3500, 1900, 100)
    if st.button(T["refresh"]):
        st.cache_data.clear()
        st.rerun()
    st.caption(f"{T['source']}: github.com/{REPO} ({BRANCH})")

tabs = st.tabs([p[1][lang] for p in PAGES])
for tab, (base, labels, titles) in zip(tabs, PAGES):
    with tab:
        st.subheader(titles[lang])
        path = repo_path(base, lang)
        try:
            source, html = load_html(path)
        except Exception as exc:
            st.error(f"{T['err']}: {exc}")
            st.link_button(T["open"], blob_url(base, lang))
            continue
        if source == "local":
            st.caption(T["local"])
        components.html(html, height=height, scrolling=True)
