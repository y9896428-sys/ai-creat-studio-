import json
import os
from typing import Any

import replicate
import streamlit as st


# ---------------------------------------------------------
# إعداد الصفحة
# ---------------------------------------------------------
st.set_page_config(
    page_title="AI Creative Studio",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ---------------------------------------------------------
# مفاتيح الاتصال
# ---------------------------------------------------------
def get_secret(name: str, default: str = "") -> str:
    try:
        value = st.secrets.get(name, default)
    except Exception:
        value = os.getenv(name, default)
    return str(value).strip() if value is not None else default


API_TOKEN = get_secret("REPLICATE_API_TOKEN")
IMAGE_MODEL = get_secret("REPLICATE_IMAGE_MODEL")
VIDEO_MODEL = get_secret("REPLICATE_VIDEO_MODEL")

IMAGE_INPUTS_JSON = get_secret(
    "IMAGE_INPUTS_JSON",
    '{"prompt": "{{PROMPT}}"}',
)
VIDEO_INPUTS_JSON = get_secret(
    "VIDEO_INPUTS_JSON",
    '{"prompt": "{{PROMPT}}"}',
)

client = replicate.Client(api_token=API_TOKEN) if API_TOKEN else None


# ---------------------------------------------------------
# التصميم
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        --bg: #090711;
        --panel: #151122;
        --panel-2: #1d1730;
        --line: #49366c;
        --muted: #aaa2bb;
        --text: #f8f6ff;
        --accent: #a78bfa;
    }

    html, body,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: radial-gradient(
            ellipse at 15% 0%,
            #21143b 0%,
            #090711 48%
        ) !important;
        color: var(--text) !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    [data-testid="stSidebar"] {
        display: none;
    }

    .block-container {
        max-width: 1180px;
        padding: 1.4rem 1.2rem 3rem;
    }

    h1, h2, h3, p, label, span, div {
        color: var(--text);
    }

    .brand {
        font-size: clamp(1.65rem, 4vw, 2.5rem);
        font-weight: 850;
        letter-spacing: -.7px;
        margin: .2rem 0 .25rem;
    }

    .brand span {
        color: var(--accent);
    }

    .tagline {
        color: var(--muted) !important;
        margin-bottom: 1.1rem;
    }

    .hero {
        border: 1px solid #49366c;
        border-radius: 22px;
        padding: 1.35rem;
        background: linear-gradient(
            120deg,
            rgba(124,58,237,.23),
            rgba(29,23,48,.88)
        );
        margin: .8rem 0 1.3rem;
    }

    .hero-kicker {
        color: #c4b5fd !important;
        font-size: .82rem;
        font-weight: 700;
    }

    .hero-title {
        font-size: clamp(1.25rem, 3vw, 1.8rem);
        font-weight: 800;
        margin: .35rem 0;
    }

    .hero-copy {
        color: #c5bdd4 !important;
        margin: 0;
    }

    .section-title {
        font-size: 1.25rem;
        font-weight: 750;
        margin: .5rem 0 .25rem;
    }

    .muted {
        color: var(--muted) !important;
    }

    div[data-testid="stButton"] button,
    div[data-testid="stFormSubmitButton"] button {
        border-radius: 13px !important;
        min-height: 2.85rem;
        border: 1px solid var(--line) !important;
        background: var(--panel-2) !important;
        color: var(--text) !important;
        font-weight: 650;
    }

    div[data-testid="stFormSubmitButton"] button[kind="primary"],
    div[data-testid="stButton"] button[kind="primary"] {
        background: linear-gradient(100deg, #7c3aed, #a78bfa) !important;
        color: white !important;
        border: 0 !important;
    }

    div[data-baseweb="select"] > div,
    div[data-testid="stTextArea"] textarea,
    div[data-testid="stTextInput"] input {
        background: #100d19 !important;
        color: var(--text) !important;
        border: 1px solid #493b61 !important;
        border-radius: 12px !important;
    }

    div[data-testid="stTextArea"] textarea::placeholder,
    div[data-testid="stTextInput"] input::placeholder {
        color: #837b91 !important;
    }

    div[data-testid="stImage"] img,
    div[data-testid="stVideo"] video {
        border-radius: 15px;
        border: 1px solid #382b4e;
    }

    .empty {
        border: 1px dashed #514166;
        border-radius: 18px;
        padding: 2.2rem 1rem;
        text-align: center;
        background: rgba(21,17,34,.7);
    }

    .empty-symbol {
        font-size: 2.1rem;
        color: #c4b5fd;
    }

    .empty-title {
        font-weight: 750;
        margin: .45rem 0;
    }

    .small-note {
        color: #aaa2bb !important;
        font-size: .82rem;
    }

    div[data-testid="stTabs"] button {
        font-weight: 650;
    }

    @media (max-width: 640px) {
        .block-container {
            padding: .8rem .75rem 2rem;
        }

        .hero {
            padding: 1rem;
            border-radius: 17px;
        }

        div[data-testid="stHorizontalBlock"] {
            gap: .45rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# الدوال المساعدة
# ---------------------------------------------------------
def build_inputs(
    raw_json: str,
    prompt: str,
    extra: dict[str, str] | None = None,
) -> dict[str, Any]:
    try:
        inputs = json.loads(raw_json or "{}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"إعدادات الموديل غير صحيحة: {exc}") from exc

    if not isinstance(inputs, dict):
        raise ValueError("إعدادات الموديل يجب أن تكون JSON object.")

    extra = extra or {}

    def replace(value: Any) -> Any:
        if isinstance(value, str):
            replacements = {
                "{{PROMPT}}": prompt,
                "{{DURATION}}": str(extra.get("duration", "")),
                "{{ASPECT_RATIO}}": str(extra.get("aspect_ratio", "")),
                "{{RESOLUTION}}": str(extra.get("resolution", "")),
            }
            for placeholder, replacement in replacements.items():
                value = value.replace(placeholder, replacement)
            return value

        if isinstance(value, list):
            return [replace(item) for item in value]

        if isinstance(value, dict):
            return {
                key: replace(item)
                for key, item in value.items()
            }

        return value

    inputs = replace(inputs)
    inputs.setdefault("prompt", prompt)
    return inputs


def collect_urls(result: Any) -> list[str]:
    urls: list[str] = []

    def visit(value: Any) -> None:
        if isinstance(value, str):
            if value.startswith(("https://", "http://")):
                urls.append(value)
            return

        if isinstance(value, (list, tuple)):
            for item in value:
                visit(item)
            return

        if isinstance(value, dict):
            for item in value.values():
                visit(item)
            return

        url = getattr(value, "url", None)

        if callable(url):
            try:
                url = url()
            except Exception:
                url = None

        if url:
            urls.append(str(url))

    visit(result)
    return list(dict.fromkeys(urls))


def run_generation(model: str, inputs: dict[str, Any]) -> Any:
    if not API_TOKEN or client is None:
        raise RuntimeError(
            "إعداد الاتصال غير مكتمل. "
            "أضيفي REPLICATE_API_TOKEN في Streamlit Secrets."
        )

    if not model:
        raise RuntimeError(
            "لم يتم إعداد الموديل. أضيفي معرّف الموديل "
            "في Streamlit Secrets."
        )

    return client.run(model, input=inputs)


# ---------------------------------------------------------
# حالة التطبيق
# ---------------------------------------------------------
if "gallery_items" not in st.session_state:
    st.session_state.gallery_items = []

if "language" not in st.session_state:
    st.session_state.language = "العربية"

if "story_outline" not in st.session_state:
    st.session_state.story_outline = None


# ---------------------------------------------------------
# الرأس واختيار اللغة
# ---------------------------------------------------------
head_a, head_b = st.columns([4, 1])

with head_a:
    st.markmark = None
    st.markdown(
        '<div class="brand">✦ AI <span>CREATIVE</span> STUDIO</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="tagline">Your ideas, brought to life.</div>',
        unsafe_allow_html=True,
    )

with head_b:
    language_options = ["العربية", "English"]
    language_index = (
        0
        if st.session_state.language == "العربية"
        else 1
    )

    lang_choice = st.selectbox(
        "Language",
        language_options,
        index=language_index,
        label_visibility="collapsed",
    )
    st.session_state.language = lang_choice

ar = lang_choice == "العربية"

T = {
    "kicker": "مساحة إبداعك تبدأ من هنا" if ar else "YOUR CREATIVE SPACE STARTS HERE",
    "hero": "حوّلي أفكارك إلى محتوى بصري" if ar else "Turn your ideas into visual content",
    "hero_copy": (
        "أنشئي صورة أو فيديو، ونظّمي أفكار قصصك في مكان واحد."
        if ar
        else "Create an image or video, and organize your story ideas in one place."
    ),
    "create": "إنشاء محتوى" if ar else "Create",
    "gallery": "معرض أعمالي" if ar else "My Gallery",
    "stories": "مخطط القصص" if ar else "Story Planner",
    "image": "صورة" if ar else "Image",
    "video": "فيديو" if ar else "Video",
    "prompt_img": (
        "اكتبي وصف الصورة التي تريدين إنشاءها"
        if ar
        else "Describe the image you want to create"
    ),
    "prompt_vid": (
        "اكتبي وصف الفيديو والحركة المطلوبة"
        if ar
        else "Describe the video and its motion"
    ),
    "style": "النمط الفني" if ar else "Visual style",
    "ratio": "الأبعاد" if ar else "Aspect ratio",
    "quality": "الجودة" if ar else "Quality",
    "duration": "المدة" if ar else "Duration",
    "resolution": "الدقة" if ar else "Resolution",
    "generate_img": "✨ إنشاء الصورة" if ar else "✨ Generate image",
    "generate_vid": "🎬 إنشاء الفيديو" if ar else "🎬 Generate video",
    "empty": "إبداعاتك هتظهر هنا" if ar else "Your creations will appear here",
    "empty_copy": (
        "ابدئي بإنشاء صورة أو فيديو لعرض نتائجك هنا."
        if ar
        else "Create an image or video and your results will appear here."
    ),
    "filter": "عرض" if ar else "Show",
    "all": "الكل" if ar else "All",
    "newest": "الأحدث" if ar else "Newest",
    "oldest": "الأقدم" if ar else "Oldest",
    "refresh": "↻ تحديث" if ar else "↻ Refresh",
    "clear": "مسح المعرض" if ar else "Clear gallery",
    "story_idea": "فكرة القصة" if ar else "Story idea",
    "genre": "نوع القصة" if ar else "Genre",
    "characters": "الشخصيات الرئيسية" if ar else "Main characters",
    "story_length": "عدد المشاهد المقترح" if ar else "Suggested scene count",
    "build_outline": "إنشاء مخطط المشاهد" if ar else "Build scene outline",
    "outline_note": (
        "هذا مخطط مبدئي لتنظيم الفكرة."
        if ar
        else "This is a planning outline for organizing your idea."
    ),
    "scene": "المشهد" if ar else "Scene",
    "need_prompt": (
        "اكتبي الوصف أولًا."
        if ar
        else "Please enter a description first."
    ),
    "footer": "AI Creative Studio · Powered by Replicate",
}

st.markdown(
    f"""
    <div class="hero">
        <div class="hero-kicker">{T["kicker"]}</div>
        <div class="hero-title">{T["hero"]}</div>
        <p class="hero-copy">{T["hero_copy"]}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_create, tab_gallery, tab_story = st.tabs(
    [T["create"], T["gallery"], T["stories"]]
)


# ---------------------------------------------------------
# الإنشاء
# ---------------------------------------------------------
with tab_create:
    mode = st.radio(
        T["create"],
        [T["image"], T["video"]],
        horizontal=True,
        label_visibility="collapsed",
    )

    if mode == T["image"]:
        with st.form("image_generation_form"):
            prompt = st.text_area(
                T["prompt_img"],
                placeholder=(
                    "مثال: مدينة مستقبلية وقت الغروب، إضاءة سينمائية..."
                    if ar
                    else "Example: a futuristic city at sunset, cinematic lighting..."
                ),
                height=125,
            )

            c1, c2, c3 = st.columns(3)

            with c1:
                style = st.selectbox(
                    T["style"],
                    [
                        "Cinematic",
                        "Photorealistic",
                        "3D",
                        "Anime",
                        "Cartoon",
                        "Artistic",
                    ],
                )

            with c2:
                aspect = st.selectbox(
                    T["ratio"],
                    ["1:1", "16:9", "9:16", "4:5", "3:2"],
                )

            with c3:
                quality = st.selectbox(
                    T["quality"],
                    ["Standard", "High", "Ultra"],
                )

            submitted = st.form_submit_button(
                T["generate_img"],
                type="primary",
                use_container_width=True,
            )

        if submitted:
            if not prompt.strip():
                st.warning(T["need_prompt"])
            else:
                final_prompt = (
                    f"{prompt.strip()}. "
                    f"Visual style: {style}. "
                    f"Aspect ratio requested: {aspect}. "
                    f"Quality preference: {quality}."
                )

                try:
                    inputs = build_inputs(
                        IMAGE_INPUTS_JSON,
                        final_prompt,
                    )

                    with st.spinner(
                        "جاري إنشاء الصورة..."
                        if ar
                        else "Generating image..."
                    ):
                        result = run_generation(IMAGE_MODEL, inputs)

                    urls = collect_urls(result)

                    if not urls:
                        st.warning(
                            "لم يرجع الموديل رابط صورة واضحًا."
                            if ar
                            else "The model did not return a clear image URL."
                        )
                        st.write(str(result))
                    else:
                        for url in urls:
                            st.session_state.gallery_items.insert(
                                0,
                                {
                                    "type": "image",
                                    "url": url,
                                    "prompt": prompt.strip(),
                                },
                            )

                        st.success(
                            "تم إنشاء الصورة بنجاح."
                            if ar
                            else "Image created successfully."
                        )
                        st.image(urls[0], use_container_width=True)
                        st.markdown(
                            f"[فتح الصورة / Open image]({urls[0]})"
                        )

                except Exception as exc:
                    st.error(f"تعذر إنشاء الصورة: {exc}")

    elif mode == T["video"]:
        with st.form("video_generation_form"):
            prompt = st.text_area(
                T["prompt_vid"],
                placeholder=(
                    "مثال: فتاة تمشي في شارع ممطر، حركة كاميرا بطيئة..."
                    if ar
                    else "Example: a person walking on a rainy street, slow camera movement..."
                ),
                height=125,
            )

            c1, c2, c3 = st.columns(3)

            with c1:
                aspect = st.selectbox(
                    T["ratio"],
                    ["16:9", "9:16", "1:1"],
                )

            with c2:
                duration = st.selectbox(
                    T["duration"],
                    ["5s", "8s", "10s"],
                )

            with c3:
                resolution = st.selectbox(
                    T["resolution"],
                    ["720p", "1080p"],
                )

            submitted = st.form_submit_button(
                T["generate_vid"],
                type="primary",
                use_container_width=True,
            )

        if submitted:
            if not prompt.strip():
                st.warning(T["need_prompt"])
            else:
                final_prompt = (
                    f"{prompt.strip()}. "
                    f"Requested duration: {duration}. "
                    f"Aspect ratio: {aspect}. "
                    f"Requested resolution: {resolution}."
                )

                extra = {
                    "duration": duration.removesuffix("s"),
                    "aspect_ratio": aspect,
                    "resolution": resolution,
                }

                try:
                    inputs = build_inputs(
                        VIDEO_INPUTS_JSON,
                        final_prompt,
                        extra,
                    )

                    with st.spinner(
                        "جاري إنشاء الفيديو، قد يستغرق بعض الوقت..."
                        if ar
                        else "Generating video... this may take a while."
                    ):
                        result = run_generation(VIDEO_MODEL, inputs)

                    urls = collect_urls(result)

                    if not urls:
                        st.warning(
                            "لم يرجع الموديل رابط فيديو واضحًا."
                            if ar
                            else "The model did not return a clear video URL."
                        )
                        st.write(str(result))
                    else:
                        for url in urls:
                            st.session_state.gallery_items.insert(
                                0,
                                {
                                    "type": "video",
                                    "url": url,
                                    "prompt": prompt.strip(),
                                },
                            )

                        st.success(
                            "تم إنشاء الفيديو بنجاح."
                            if ar
                            else "Video created successfully."
                        )
                        st.video(urls[0])
                        st.markdown(
                            f"[فتح الفيديو / Open video]({urls[0]})"
                        )

                except Exception as exc:
                    st.error(f"تعذر إنشاء الفيديو: {exc}")


# ---------------------------------------------------------
# معرض الأعمال
# ---------------------------------------------------------
with tab_gallery:
    filter_col, sort_col, action_col = st.columns([2, 2, 1.2])

    with filter_col:
        gallery_filter = st.selectbox(
            T["filter"],
            [T["all"], T["image"], T["video"]],
            label_visibility="collapsed",
        )

    with sort_col:
        sort_order = st.selectbox(
            "ترتيب" if ar else "Sort",
            [T["newest"], T["oldest"]],
            label_visibility="collapsed",
        )

    with action_col:
        if st.button(
            T["refresh"],
            use_container_width=True,
        ):
            st.rerun()

    items = list(st.session_state.gallery_items)

    if sort_order == T["oldest"]:
        items.reverse()

    if gallery_filter == T["image"]:
        items = [
            item
            for item in items
            if item["type"] == "image"
        ]
    elif gallery_filter == T["video"]:
        items = [
            item
            for item in items
            if item["type"] == "video"
        ]

    if items:
        if st.button(T["clear"], type="secondary"):
            st.session_state.gallery_items = []
            st.rerun()

        cols_per_row = 2 if len(items) < 3 else 3

        for start in range(0, len(items), cols_per_row):
            row_items = items[start:start + cols_per_row]
            columns = st.columns(cols_per_row)

            for column, item in zip(columns, row_items):
                with column:
                    st.caption(item["type"].upper())

                    if item["type"] == "image":
                        st.image(
                            item["url"],
                            use_container_width=True,
                        )
                    else:
                        st.video(item["url"])

                    st.caption(item.get("prompt", "")[:110])
                    st.markdown(
                        f"[فتح / Open]({item['url']})"
                    )
    else:
        st.markdown(
            f"""
            <div class="empty">
                <div class="empty-symbol">✦</div>
                <div class="empty-title">{T["empty"]}</div>
                <p class="muted">{T["empty_copy"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.caption(
        "ملاحظة: المعرض الحالي يحتفظ بالنتائج خلال جلسة التطبيق فقط."
        if ar
        else "Note: this gallery keeps results for the active app session only."
    )


# ---------------------------------------------------------
# مخطط القصص
# ---------------------------------------------------------
with tab_story:
    st.markdown(
        f'<div class="section-title">{T["stories"]}</div>',
        unsafe_allow_html=True,
    )
    st.caption(T["outline_note"])

    with st.form("story_planner_form"):
        idea = st.text_area(
            T["story_idea"],
            height=110,
            placeholder=(
                "اكتبي الفكرة الأساسية للقصة..."
                if ar
                else "Write the core idea of your story..."
            ),
        )

        left, right = st.columns(2)

        with left:
            genre = st.selectbox(
                T["genre"],
                (
                    ["مغامرة", "خيال علمي", "دراما", "كوميديا", "غموض"]
                    if ar
                    else ["Adventure", "Sci-fi", "Drama", "Comedy", "Mystery"]
                ),
            )

        with right:
            scene_count = st.selectbox(
                T["story_length"],
                [3, 5, 8, 10],
                index=1,
            )

        characters = st.text_input(
            T["characters"],
            placeholder=(
                "مثال: ليلى، آدم..."
                if ar
                else "Example: Layla, Adam..."
            ),
        )

        make_outline = st.form_submit_button(
            T["build_outline"],
            type="primary",
            use_container_width=True,
        )

    if make_outline:
        if not idea.strip():
            st.warning(T["need_prompt"])
        else:
            st.session_state.story_outline = {
                "idea": idea.strip(),
                "genre": genre,
                "characters": characters.strip(),
                "count": scene_count,
            }

    outline = st.session_state.story_outline

    if outline:
        st.markdown("---")
        st.markdown(
            f"**{T['story_idea']}:** {outline['idea']}"
        )
        st.caption(
            f"{T['genre']}: {outline['genre']} · "
            f"{T['characters']}: {outline['characters'] or '—'}"
        )

        for i in range(outline["count"]):
            st.markdown(f"**{T['scene']} {i + 1}**")

            if i == 0:
                scene_text = (
                    "تقديم العالم والشخصيات وبداية المشكلة."
                    if ar
                    else "Introduce the world, characters, and the central problem."
                )
            elif i == outline["count"] - 1:
                scene_text = (
                    "النهاية وحل الصراع."
                    if ar
                    else "Resolve the central conflict and conclude the story."
                )
            else:
                scene_text = (
                    "تطور الأحداث وظهور تحدٍ جديد."
                    if ar
                    else "Develop the events and introduce a new challenge."
                )

            st.info(scene_text)


# ---------------------------------------------------------
# التذييل
# ---------------------------------------------------------
st.markdown(
    f"""
    <p class="small-note"
       style="text-align:center;margin-top:2rem;">
        {T["footer"]}
    </p>
    """,
    unsafe_allow_html=True,
) 