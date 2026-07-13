import io
import math
from pathlib import Path

import streamlit as st
from PIL import Image
from streamlit_image_select import image_select


# --------------------------------------------------
# Paths
# --------------------------------------------------
BASE_DIR = Path(__file__).parent
PATTERN_FOLDER = BASE_DIR / "patterns"
ASSETS_FOLDER = BASE_DIR / "assets"
LOGO_PATH = ASSETS_FOLDER / "logo.png"


# --------------------------------------------------
# Page setup
# --------------------------------------------------
page_icon = "✨"

if LOGO_PATH.exists():
    try:
        page_icon = Image.open(LOGO_PATH)
    except Exception:
        page_icon = "✨"

st.set_page_config(
    page_title="Patternly | Original Pattern Studio",
    page_icon=page_icon,
    layout="wide",
    initial_sidebar_state="collapsed",
)


# --------------------------------------------------
# Pattern metadata
# --------------------------------------------------
PATTERN_METADATA = {
    "ribbon_hearts.png": {
        "name": "Ribbon Hearts",
        "background": "#F7DCE8",
        "category": "Cute",
        "description": "A sweet pastel pattern with ribbons, hearts and sparkles.",
    },
    "sunny_florals.png": {
        "name": "Sunny Florals",
        "background": "#F7EFB3",
        "category": "Vintage",
        "description": "A cheerful floral pattern with warm stripes, bows and hearts.",
    },
}


# --------------------------------------------------
# Canvas presets
# --------------------------------------------------
CANVAS_PRESETS = {
    "Square": (1200, 1200),
    "Phone Wallpaper": (1080, 1920),
    "Desktop Wallpaper": (1920, 1080),
    "Tablet Wallpaper": (1600, 2560),
    "A4 Portrait": (2480, 3508),
    "A4 Landscape": (3508, 2480),
    "Large Print": (3000, 3000),
    "Social Media Post": (1080, 1350),
}


# --------------------------------------------------
# Helpers
# --------------------------------------------------
def safe_file_name(text: str) -> str:
    return text.lower().replace(" ", "_").replace("-", "_")


def title_from_filename(filename: str) -> str:
    return Path(filename).stem.replace("_", " ").replace("-", " ").title()


def load_patterns() -> dict:
    patterns = {}

    if not PATTERN_FOLDER.exists():
        return patterns

    image_files = sorted(
        list(PATTERN_FOLDER.glob("*.png"))
        + list(PATTERN_FOLDER.glob("*.jpg"))
        + list(PATTERN_FOLDER.glob("*.jpeg"))
        + list(PATTERN_FOLDER.glob("*.webp"))
    )

    for file_path in image_files:
        metadata = PATTERN_METADATA.get(
            file_path.name,
            {
                "name": title_from_filename(file_path.name),
                "background": "#FFFFFF",
                "category": "Original",
                "description": "An original Patternly design.",
            },
        )

        try:
            image = Image.open(file_path).convert("RGBA")
        except Exception:
            continue

        patterns[metadata["name"]] = {
            "image": image,
            "background": metadata["background"],
            "category": metadata["category"],
            "description": metadata["description"],
        }

    return patterns


def create_custom_pattern(
    pattern_image: Image.Image,
    canvas_size: tuple[int, int],
    background_color: str,
    pattern_scale: int,
    rotation: int,
) -> Image.Image:
    canvas_width, canvas_height = canvas_size

    original_width, original_height = pattern_image.size

    new_width = max(80, int(original_width * pattern_scale / 100))
    new_height = max(80, int(original_height * pattern_scale / 100))

    tile = pattern_image.resize(
        (new_width, new_height),
        Image.Resampling.LANCZOS,
    ).convert("RGBA")

    diagonal = int(
        math.ceil(
            math.sqrt(canvas_width**2 + canvas_height**2)
        )
    )

    work_width = diagonal + tile.width * 2
    work_height = diagonal + tile.height * 2

    work_canvas = Image.new(
        "RGB",
        (work_width, work_height),
        background_color,
    )

    for y in range(-tile.height, work_height + tile.height, tile.height):
        for x in range(-tile.width, work_width + tile.width, tile.width):
            work_canvas.paste(tile, (x, y), tile)

    if rotation:
        work_canvas = work_canvas.rotate(
            rotation,
            resample=Image.Resampling.BICUBIC,
            expand=False,
            fillcolor=background_color,
        )

    left = (work_width - canvas_width) // 2
    top = (work_height - canvas_height) // 2
    right = left + canvas_width
    bottom = top + canvas_height

    return work_canvas.crop((left, top, right, bottom))


def create_tile_download(
    pattern_image: Image.Image,
    background_color: str,
    pattern_scale: int,
    rotation: int,
) -> Image.Image:
    return create_custom_pattern(
        pattern_image=pattern_image,
        canvas_size=(1200, 1200),
        background_color=background_color,
        pattern_scale=pattern_scale,
        rotation=rotation,
    )


def image_to_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


# --------------------------------------------------
# Load patterns
# --------------------------------------------------
PATTERNS = load_patterns()


# --------------------------------------------------
# Session state
# --------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "home"

if "pattern_choice" not in st.session_state:
    st.session_state.pattern_choice = (
        list(PATTERNS.keys())[0] if PATTERNS else ""
    )

if "pattern_scale" not in st.session_state:
    st.session_state.pattern_scale = 100

if "pattern_rotation" not in st.session_state:
    st.session_state.pattern_rotation = 0

if "canvas_choice" not in st.session_state:
    st.session_state.canvas_choice = "Square"

if "category_filter" not in st.session_state:
    st.session_state.category_filter = "All"


# --------------------------------------------------
# Navigation
# --------------------------------------------------
def open_studio() -> None:
    st.session_state.page = "studio"


def go_home() -> None:
    st.session_state.page = "home"


def reset_customization() -> None:
    st.session_state.pattern_scale = 100
    st.session_state.pattern_rotation = 0
    st.session_state.canvas_choice = "Square"


# --------------------------------------------------
# Styling
# --------------------------------------------------
st.markdown(
    """
    <style>
        .stApp {
            background: radial-gradient(
                circle at top left,
                #fff0f4 0%,
                #fffaf8 38%,
                #f7f4ff 100%
            );
        }

        .block-container {
            max-width: 1240px;
            padding-top: 1.5rem;
            padding-bottom: 3rem;
        }

        header[data-testid="stHeader"] {
            background: transparent;
        }

        div.stButton > button,
        div.stDownloadButton > button {
            min-height: 48px;
            border-radius: 14px;
            font-weight: 700;
        }

        div[data-testid="stImage"] img {
            border-radius: 20px;
        }

        .hero-title {
            text-align: center;
            font-size: 68px;
            font-weight: 850;
            letter-spacing: -2px;
            margin: 8px 0 18px;
        }

        .hero-subtitle {
            max-width: 760px;
            margin: 0 auto 28px;
            text-align: center;
            font-size: 20px;
            line-height: 1.65;
            color: #67616a;
        }

        .eyebrow {
            text-align: center;
            font-weight: 700;
            margin-top: 30px;
        }

        .section-title {
            text-align: center;
            font-size: 36px;
            font-weight: 800;
            margin-top: 68px;
            margin-bottom: 8px;
        }

        .section-copy {
            text-align: center;
            color: #746e77;
            margin-bottom: 30px;
        }

        .footer {
            text-align: center;
            color: #827b85;
            padding: 45px 0 10px;
        }

        @media (max-width: 700px) {
            .hero-title {
                font-size: 50px;
            }

            .hero-subtitle {
                font-size: 17px;
            }

            .section-title {
                font-size: 30px;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# Home page
# --------------------------------------------------
if st.session_state.page == "home":
    if LOGO_PATH.exists():
        logo_left, logo_center, logo_right = st.columns([1.3, 1.9, 1.3])

        with logo_center:
            st.image(str(LOGO_PATH), use_container_width=True)

    st.markdown(
        '<p class="eyebrow">Free original patterns for everyday creativity</p>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="hero-title">Patternly</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="hero-subtitle">
            Discover original patterns, personalize the layout and download
            your finished design for wallpapers, printing, crafts and anything
            else you imagine.
        </div>
        """,
        unsafe_allow_html=True,
    )

    left, center, right = st.columns([2, 1.3, 2])

    with center:
        st.button(
            "Open Pattern Studio ✨",
            type="primary",
            use_container_width=True,
            on_click=open_studio,
        )

    st.markdown(
        '<div class="section-title">Create without limits</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-copy">Choose a design, customize the layout and make it your own.</div>',
        unsafe_allow_html=True,
    )

    feature_columns = st.columns(3, gap="large")

    feature_items = [
        (
            "🎨 Customize",
            "Adjust the pattern size, rotation and canvas format while keeping the original artwork intact.",
        ),
        (
            "👀 Preview",
            "Watch your design update instantly before choosing the final format for your project.",
        ),
        (
            "⬇️ Download",
            "Export a full canvas or a reusable pattern tile as a high-quality PNG.",
        ),
    ]

    for column, (title, description) in zip(feature_columns, feature_items):
        with column:
            with st.container(border=True):
                st.subheader(title)
                st.write(description)

    st.divider()
    st.subheader("Made for creative freedom")
    st.write(
        "Patternly designs are made to be downloaded and enjoyed across "
        "personal wallpapers, décor, printing and craft projects."
    )

    st.markdown(
        '<div class="footer">Patternly · Designed and developed by Afeedah Rahman</div>',
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# Pattern Studio
# --------------------------------------------------
else:
    st.button("← Back to Home", on_click=go_home)

    st.title("Pattern Studio")
    st.write(
        "Pick a design, adjust the layout and download it for any project."
    )

    if not PATTERNS:
        st.error(
            "No patterns were found. Add PNG or JPG files to the patterns folder and refresh."
        )
        st.stop()

    st.divider()
    st.subheader("Choose a pattern")

    categories = ["All"] + sorted(
        {pattern["category"] for pattern in PATTERNS.values()}
    )

    st.selectbox(
        "Filter by category",
        categories,
        key="category_filter",
    )

    visible_patterns = [
        name
        for name, data in PATTERNS.items()
        if st.session_state.category_filter == "All"
        or data["category"] == st.session_state.category_filter
    ]

    if not visible_patterns:
        st.warning("No patterns are available in this category.")
        st.stop()

    gallery_images = []
    gallery_captions = []

    for pattern_name in visible_patterns:
        pattern_data = PATTERNS[pattern_name]

        gallery_preview = create_custom_pattern(
            pattern_image=pattern_data["image"],
            canvas_size=(420, 420),
            background_color=pattern_data["background"],
            pattern_scale=100,
            rotation=0,
        )

        gallery_images.append(gallery_preview)
        gallery_captions.append(pattern_name)

    current_pattern = st.session_state.pattern_choice

    if current_pattern not in visible_patterns:
        current_pattern = visible_patterns[0]

    default_index = visible_patterns.index(current_pattern)

    selected_index = image_select(
        label="",
        images=gallery_images,
        captions=gallery_captions,
        index=default_index,
        return_value="index",
        use_container_width=False,
    )

    if selected_index is not None:
        st.session_state.pattern_choice = visible_patterns[selected_index]

    selected_pattern_name = st.session_state.pattern_choice
    selected_pattern_data = PATTERNS[selected_pattern_name]
    selected_pattern = selected_pattern_data["image"]
    background_color = selected_pattern_data["background"]

    st.divider()

    control_column, preview_column = st.columns([1, 2], gap="large")

    with control_column:
        st.subheader("Customize")
        st.write(f"**Current pattern:** {selected_pattern_name}")
        st.caption(selected_pattern_data["description"])

        st.slider(
            "Pattern size",
            min_value=25,
            max_value=200,
            step=5,
            key="pattern_scale",
        )

        st.slider(
            "Rotation",
            min_value=0,
            max_value=360,
            step=5,
            key="pattern_rotation",
        )

        st.selectbox(
            "Canvas format",
            list(CANVAS_PRESETS.keys()),
            key="canvas_choice",
        )

        canvas_size = CANVAS_PRESETS[st.session_state.canvas_choice]

        st.caption(
            f"Export size: {canvas_size[0]} × {canvas_size[1]} pixels"
        )

        st.button(
            "Reset Customization",
            use_container_width=True,
            on_click=reset_customization,
        )

    canvas_size = CANVAS_PRESETS[st.session_state.canvas_choice]

    customized_pattern = create_custom_pattern(
        pattern_image=selected_pattern,
        canvas_size=canvas_size,
        background_color=background_color,
        pattern_scale=st.session_state.pattern_scale,
        rotation=st.session_state.pattern_rotation,
    )

    tile_download = create_tile_download(
        pattern_image=selected_pattern,
        background_color=background_color,
        pattern_scale=st.session_state.pattern_scale,
        rotation=st.session_state.pattern_rotation,
    )

    with preview_column:
        st.subheader("Live Preview")

        preview_image = customized_pattern.copy()
        preview_image.thumbnail((900, 720), Image.Resampling.LANCZOS)

        st.image(preview_image, use_container_width=True)

        full_name = (
            f"{safe_file_name(selected_pattern_name)}_"
            f"{safe_file_name(st.session_state.canvas_choice)}_patternly.png"
        )

        tile_name = (
            f"{safe_file_name(selected_pattern_name)}_"
            "pattern_tile_patternly.png"
        )

        download_columns = st.columns(2)

        with download_columns[0]:
            st.download_button(
                "Download Full Canvas",
                data=image_to_bytes(customized_pattern),
                file_name=full_name,
                mime="image/png",
                type="primary",
                use_container_width=True,
            )

        with download_columns[1]:
            st.download_button(
                "Download Pattern Tile",
                data=image_to_bytes(tile_download),
                file_name=tile_name,
                mime="image/png",
                use_container_width=True,
            )

    st.divider()
    st.subheader("Usage & License")

    st.write(
        """
        Patternly patterns are free for personal use.

        You may use them for:
        - Personal wallpapers
        - Crafts and DIY projects
        - School projects
        - Personal printed items

        You may not:
        - Resell the original pattern files
        - Redistribute the files as your own
        - Claim the original artwork as your creation

        All original patterns are designed by Afeedah Rahman.
        """
    )

    st.markdown(
        '<div class="section-title">Make it yours</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-copy">
            Your download is not limited to one product.
            Use it wherever your creativity takes you.
        </div>
        """,
        unsafe_allow_html=True,
    )

    inspiration_items = [
        ("📱", "Digital Wallpapers", "Phones, tablets and computers"),
        ("🧵", "Fabric Projects", "Clothing, quilts and textiles"),
        ("🎁", "Gift Wrap", "Personalized wrapping paper"),
        ("📓", "Stationery", "Notebooks, planners and cards"),
        ("🏠", "Home Décor", "Wallpaper, bedding and prints"),
        ("☕", "Custom Products", "Mugs, bags, cases and accessories"),
        ("✂️", "Craft Projects", "Stickers, scrapbooks and gifts"),
        ("🖼️", "Creative Prints", "Posters and decorative artwork"),
    ]

    first_row = st.columns(4, gap="medium")

    for column, (icon, title, description) in zip(
        first_row,
        inspiration_items[:4],
    ):
        with column:
            with st.container(border=True):
                st.subheader(f"{icon} {title}")
                st.caption(description)

    second_row = st.columns(4, gap="medium")

    for column, (icon, title, description) in zip(
        second_row,
        inspiration_items[4:],
    ):
        with column:
            with st.container(border=True):
                st.subheader(f"{icon} {title}")
                st.caption(description)

    st.markdown(
        '<div class="footer">Patternly · Designed and developed by Afeedah Rahman</div>',
        unsafe_allow_html=True,
    )