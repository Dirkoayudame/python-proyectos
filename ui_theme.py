import streamlit as st


def apply_theme() -> None:
    st.markdown(
        """
        <style>
          :root {
            --fx-bg-1: #0a1120;
            --fx-bg-2: #0f1a30;
            --fx-accent: #22d3ee;
            --fx-accent-2: #34d399;
            --fx-accent-soft: rgba(34, 211, 238, 0.18);
            --fx-border: color-mix(in srgb, var(--text-color) 20%, transparent);
            --fx-card: color-mix(in srgb, var(--secondary-background-color) 82%, transparent);
            --fx-shadow: 0 10px 34px rgba(2, 8, 23, 0.28);
            --fx-shadow-soft: 0 8px 20px rgba(2, 8, 23, 0.18);
          }

          body, p, div, span, label, small, h1, h2, h3, h4, h5, h6, li {
            font-family: "IBM Plex Sans", "Segoe UI", "Inter", sans-serif !important;
          }

          .material-icons,
          .material-symbols-rounded,
          .material-symbols-outlined,
          [class*="material-symbols"] {
            font-family: "Material Icons", "Material Symbols Rounded", "Material Symbols Outlined" !important;
            font-weight: normal !important;
            font-style: normal !important;
            letter-spacing: normal !important;
            text-transform: none !important;
            white-space: nowrap !important;
            direction: ltr !important;
            -webkit-font-feature-settings: "liga";
            font-feature-settings: "liga";
            -webkit-font-smoothing: antialiased;
          }

          .stApp {
            background:
              radial-gradient(1100px 620px at -10% -20%, rgba(34, 211, 238, 0.14), transparent 60%),
              radial-gradient(900px 560px at 110% -10%, rgba(52, 211, 153, 0.12), transparent 55%),
              linear-gradient(160deg, var(--background-color) 0%, color-mix(in srgb, var(--background-color) 88%, #0b1220) 100%) !important;
            background-size: 130% 130%;
            animation: fx-shift 18s ease-in-out infinite alternate;
          }

          [data-testid="stHeader"] {
            background: transparent !important;
          }

          [data-testid="stSidebar"] {
            background: color-mix(in srgb, var(--secondary-background-color) 82%, transparent) !important;
            border-right: 1px solid var(--fx-border);
            backdrop-filter: blur(10px);
          }

          [data-testid="block-container"] {
            padding-top: 1.2rem;
            padding-bottom: 2rem;
          }

          h1, h2, h3 {
            letter-spacing: 0.2px;
            font-weight: 650;
            text-wrap: balance;
          }

          .card,
          [data-testid="stMetric"] {
            border-radius: 14px !important;
            border: 1px solid var(--fx-border) !important;
            background: var(--fx-card) !important;
            box-shadow: var(--fx-shadow);
            backdrop-filter: blur(6px);
            transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
          }

          .stDataFrame,
          .stAlert,
          [data-testid="stExpander"] {
            border-radius: 14px !important;
            border: 1px solid var(--fx-border) !important;
          }

          .glass-panel {
            border-radius: 18px;
            border: 1px solid color-mix(in srgb, var(--fx-accent) 28%, var(--fx-border));
            background:
              radial-gradient(1000px 260px at -10% -70%, color-mix(in srgb, var(--fx-accent) 18%, transparent), transparent 58%),
              linear-gradient(180deg, color-mix(in srgb, var(--secondary-background-color) 84%, transparent), color-mix(in srgb, var(--secondary-background-color) 68%, transparent));
            box-shadow: var(--fx-shadow);
            backdrop-filter: blur(8px);
            padding: 16px 18px;
          }

          .neon-badge {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 999px;
            border: 1px solid color-mix(in srgb, var(--fx-accent) 48%, var(--fx-border));
            background: linear-gradient(180deg, color-mix(in srgb, var(--fx-accent) 16%, transparent), color-mix(in srgb, var(--fx-accent-2) 8%, transparent));
            box-shadow: inset 0 1px 0 color-mix(in srgb, white 12%, transparent);
          }

          .card:hover,
          [data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            border-color: color-mix(in srgb, var(--fx-accent) 50%, var(--fx-border)) !important;
            box-shadow: 0 14px 32px color-mix(in srgb, var(--fx-accent) 20%, transparent);
          }

          .stButton > button,
          .stDownloadButton > button,
          .stLinkButton > a {
            border-radius: 12px !important;
            border: 1px solid color-mix(in srgb, var(--fx-accent) 45%, var(--fx-border)) !important;
            background: linear-gradient(180deg, color-mix(in srgb, var(--fx-accent) 22%, transparent), color-mix(in srgb, var(--fx-accent-2) 10%, transparent)) !important;
            color: var(--text-color) !important;
            box-shadow: var(--fx-shadow-soft);
            transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
          }

          .stButton > button:hover,
          .stDownloadButton > button:hover,
          .stLinkButton > a:hover {
            transform: translateY(-1px);
            border-color: color-mix(in srgb, var(--fx-accent) 70%, transparent) !important;
            box-shadow: 0 8px 22px color-mix(in srgb, var(--fx-accent) 28%, transparent);
          }

          .stButton > button[kind="primary"] {
            background: linear-gradient(120deg, color-mix(in srgb, var(--fx-accent) 36%, transparent), color-mix(in srgb, var(--fx-accent-2) 26%, transparent)) !important;
          }

          .stTextInput > div > div > input,
          .stTextArea textarea,
          .stSelectbox [data-baseweb="select"] > div,
          .stMultiSelect [data-baseweb="select"] > div,
          .stDateInput > div > div,
          .stNumberInput input {
            border-radius: 12px !important;
            border: 1px solid var(--fx-border) !important;
            background: color-mix(in srgb, var(--secondary-background-color) 88%, transparent) !important;
            box-shadow: inset 0 1px 0 color-mix(in srgb, white 8%, transparent);
          }

          .stTextInput > div > div > input:focus,
          .stTextArea textarea:focus {
            border-color: color-mix(in srgb, var(--fx-accent) 65%, transparent) !important;
            box-shadow: 0 0 0 0.12rem color-mix(in srgb, var(--fx-accent) 28%, transparent) !important;
          }

          [data-testid="stCodeBlock"] pre,
          code {
            border-radius: 10px !important;
            border: 1px solid var(--fx-border) !important;
            background: color-mix(in srgb, var(--secondary-background-color) 86%, transparent) !important;
          }

          hr {
            border-color: var(--fx-border) !important;
          }

          .stTabs [data-baseweb="tab-list"] {
            gap: 6px;
            background: color-mix(in srgb, var(--secondary-background-color) 65%, transparent);
            border-radius: 12px;
            padding: 4px;
            border: 1px solid var(--fx-border);
          }

          .stTabs [data-baseweb="tab"] {
            border-radius: 10px;
            height: 40px;
            padding-inline: 14px;
          }

          .stTabs [aria-selected="true"] {
            background: linear-gradient(120deg, color-mix(in srgb, var(--fx-accent) 26%, transparent), color-mix(in srgb, var(--fx-accent-2) 18%, transparent));
            border: 1px solid color-mix(in srgb, var(--fx-accent) 52%, transparent);
          }

          @keyframes fx-shift {
            0% {
              background-position: 0% 0%;
            }
            100% {
              background-position: 100% 100%;
            }
          }
        </style>
        """,
        unsafe_allow_html=True,
    )
