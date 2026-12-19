
import os
import warnings
import html

import altair as alt
import joblib
import pandas as pd
import streamlit as st
from datetime import date, timedelta
warnings.filterwarnings("ignore", message="X does not have valid feature names")

# ------------------------------------------------------------------
# Page configuration
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Return Abuse Detection",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------
# Design tokens
# ------------------------------------------------------------------
INK = "#12263A"
SLATE = "#5B6B7B"
MIST = "#F3F6F9"
LINE = "#DDE5EC"
TEAL = "#0F8B8D"
OK, WARN, DANGER, AMBER = "#1E8E5A", "#C98A0B", "#C0392B", "#D9730D"

CLASS_STYLE = {
    0: {
        "color": OK,
        "bg": "#E8F5EE",
        "icon": "✅",
        "title": "Legitimate return",
        "description": "This return appears to be genuine and follows normal customer return behaviour.",
    },
    1: {
        "color": WARN,
        "bg": "#FBF3DF",
        "icon": "⚠️",
        "title": "Policy abuser",
        "description": "This return shows patterns that may indicate repeated misuse of the return policy.",
    },
    2: {
        "color": DANGER,
        "bg": "#FBE9E7",
        "icon": "🚨",
        "title": "Fraudulent return",
        "description": "This return shows suspicious patterns that may indicate potential return fraud.",
    },
    3: {
        "color": AMBER,
        "bg": "#FCEEDD",
        "icon": "👗",
        "title": "Wardrobing",
        "description": "This return may involve using an item temporarily and returning it afterwards.",
    },
}

# ------------------------------------------------------------------
# Custom CSS
# ------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"], .stApp {{
        font-family: 'DM Sans', sans-serif;
    }}

    .stApp {{
        background: radial-gradient(circle at 85% 2%, rgba(15,139,141,.08), transparent 25rem), {MIST};
        color: {INK};
    }}

    .block-container {{
        max-width: 1320px;
        padding-top: 2.1rem;
        padding-bottom: 3rem;
    }}

    #MainMenu, footer {{
        visibility: hidden;
    }}

    /* Sidebar */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #10283D 0%, #173B50 100%);
        border-right: 1px solid rgba(255,255,255,.08);
    }}

    [data-testid="stSidebar"] * {{
        color: #EAF2F7 !important;
    }}

    [data-testid="stSidebar"] hr {{
        border-color: rgba(255,255,255,.14);
    }}

    [data-testid="stSidebar"] [role="radiogroup"] {{
        gap: .45rem;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label {{
        width: 100%;
        padding: .72rem .9rem;
        border-radius: 11px;
        border: 1px solid transparent;
        cursor: pointer;
        transition: .18s ease;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {{
        display: none;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label p {{
        font-size: .96rem;
        font-weight: 500;
        margin: 0;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {{
        background: rgba(255,255,255,.08);
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
        background: rgba(37,184,178,.17);
        border-color: rgba(100,225,219,.34);
        box-shadow: inset 3px 0 0 #4DD2CC;
    }}

    .brand {{
        display: flex;
        align-items: center;
        gap: .8rem;
        margin: .35rem 0 .4rem;
    }}

    .brand-mark {{
        width: 44px;
        height: 44px;
        border-radius: 13px;
        background: linear-gradient(135deg, #18A6A3, #0B777B);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.35rem;
        box-shadow: 0 8px 20px rgba(0,0,0,.18);
    }}

    .brand-name {{
        font-size: 1.18rem;
        font-weight: 800;
        line-height: 1.15;
    }}

    .brand-sub {{
        font-size: .76rem;
        opacity: .72;
        margin-top: .2rem;
    }}

    .side-card {{
        background: rgba(255,255,255,.075);
        border: 1px solid rgba(255,255,255,.11);
        border-radius: 12px;
        padding: .9rem 1rem;
        font-size: .86rem;
        line-height: 1.55;
    }}

    .side-card span {{
        display: block;
        color: #8FE0DB !important;
        font-size: .72rem;
        letter-spacing: .09em;
        text-transform: uppercase;
        margin-bottom: .25rem;
    }}

    /* Hero and headings */
    .hero {{
        position: relative;
        overflow: hidden;
        background: linear-gradient(115deg, #10283D 0%, #17475A 70%, #126F73 100%);
        color: #fff;
        border-radius: 20px;
        padding: 2.5rem 2.6rem;
        margin: .15rem 0 1.55rem;
        box-shadow: 0 14px 35px rgba(18,38,58,.13);
    }}

    .hero:after {{
        content: "";
        position: absolute;
        width: 270px;
        height: 270px;
        border: 1px solid rgba(255,255,255,.12);
        border-radius: 50%;
        right: -75px;
        top: -105px;
        box-shadow: 0 0 0 28px rgba(255,255,255,.035), 0 0 0 58px rgba(255,255,255,.025);
    }}

    .hero-kicker {{
        color: #79DAD5;
        font-size: .76rem;
        font-weight: 700;
        letter-spacing: .13em;
        text-transform: uppercase;
        margin-bottom: .8rem;
    }}

    .hero h1 {{
        color: #fff;
        font-size: clamp(1.8rem, 3vw, 2.55rem);
        font-weight: 800;
        letter-spacing: -.035em;
        line-height: 1.15;
        max-width: 720px;
        margin: 0 0 .7rem;
    }}

    .hero p {{
        color: #D0E0E8;
        font-size: 1rem;
        margin: 0;
        max-width: 650px;
        line-height: 1.7;
    }}

    .page-title {{
        color: {INK};
        font-weight: 800;
        font-size: 1.9rem;
        letter-spacing: -.035em;
        margin-bottom: .15rem;
    }}

    .page-sub {{
        color: {SLATE};
        margin-bottom: 1.35rem;
        font-size: .98rem;
    }}

    /* Cards and metrics */
    .panel, .stat {{
        background: rgba(255,255,255,.96);
        border: 1px solid {LINE};
        border-radius: 16px;
        box-shadow: 0 5px 18px rgba(18,38,58,.035);
    }}

    .panel {{
        padding: 1.35rem 1.5rem;
        margin-bottom: 1rem;
        height: 100%;
    }}

    .panel h4 {{
        color: {INK};
        margin: 0 0 .65rem;
        font-size: 1.04rem;
        font-weight: 700;
    }}

    .panel p, .panel li {{
        color: {SLATE};
        line-height: 1.7;
        font-size: .93rem;
    }}

    .panel ul {{
        padding-left: 1.15rem;
        margin-bottom: .25rem;
    }}

    .stat {{
        padding: 1.15rem 1.25rem;
        min-height: 112px;
        position: relative;
        overflow: hidden;
    }}

    .stat:before {{
        content: "";
        position: absolute;
        width: 5px;
        left: 0;
        top: 18px;
        bottom: 18px;
        border-radius: 0 5px 5px 0;
        background: {TEAL};
    }}

    .stat .v {{
        color: {INK};
        font-size: 1.85rem;
        font-weight: 800;
        letter-spacing: -.04em;
        line-height: 1.2;
    }}

    .stat .l {{
        color: {SLATE};
        font-size: .84rem;
        margin-top: .35rem;
    }}

    .section-label {{
        color: {INK};
        font-weight: 700;
        font-size: 1rem;
        padding: .2rem 0 .55rem;
        margin: .5rem 0 .8rem;
        border-bottom: 1px solid {LINE};
    }}

    /* Form controls */
    [data-testid="stForm"] {{
        background: #fff;
        border: 1px solid {LINE};
        border-radius: 18px;
        padding: 1.25rem 1.4rem .9rem;
        box-shadow: 0 8px 25px rgba(18,38,58,.045);
    }}

    [data-testid="stNumberInput"] label,
    [data-testid="stSelectbox"] label,
    [data-testid="stDateInput"] label {{
        color: #344B5D;
        font-size: .88rem;
        font-weight: 600;
    }}

    [data-testid="stNumberInput"] input,
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
    [data-testid="stDateInput"] input {{
        border-radius: 10px;
    }}

    [data-testid="stNumberInput"] input:focus,
    [data-testid="stDateInput"] input:focus {{
        border-color: {TEAL};
        box-shadow: 0 0 0 1px {TEAL};
    }}

    [data-testid="stFormSubmitButton"] button,
    div.stButton > button {{
        background: linear-gradient(110deg, {TEAL}, #087477);
        color: #fff;
        border: 0;
        border-radius: 11px;
        padding: .72rem 1.15rem;
        font-weight: 700;
        min-height: 2.8rem;
        box-shadow: 0 5px 13px rgba(15,139,141,.18);
        transition: .15s ease;
    }}

    [data-testid="stFormSubmitButton"] button p,
    div.stButton > button p {{
        color: #fff !important;
    }}

    [data-testid="stFormSubmitButton"] button:hover,
    div.stButton > button:hover {{
        background: #086F72 !important;
        color: #fff !important;
        transform: translateY(-1px);
        box-shadow: 0 8px 17px rgba(15,139,141,.24);
    }}

    [data-testid="stFormSubmitButton"] button:focus-visible,
    div.stButton > button:focus-visible {{
        outline: 3px solid #8ADBD8;
        outline-offset: 2px;
    }}

    /* Prediction result */
    .result {{
        border-radius: 16px;
        padding: 1.8rem 1.55rem;
        border: 1px solid rgba(18,38,58,.07);
        border-left: 6px solid;
        margin: .35rem 0 1rem;
        box-shadow: 0 7px 20px rgba(18,38,58,.045);
        text-align: center;
    }}

    .result .t {{
        font-size: 1.55rem;
        font-weight: 800;
        letter-spacing: -.025em;
        margin: 0;
    }}

    /* Native Streamlit widgets */
    [data-testid="stMetric"] {{
        background: #fff;
        border: 1px solid {LINE};
        border-radius: 13px;
        padding: .85rem 1rem;
    }}

    [data-testid="stMetricLabel"] p {{
        color: {SLATE};
        font-weight: 600;
    }}

    [data-testid="stMetricValue"] {{
        color: {INK};
        font-weight: 800;
    }}

    [data-testid="stExpander"] details {{
        background: #fff;
        border: 1px solid {LINE};
        border-radius: 12px;
    }}

    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary span,
    [data-testid="stExpander"] summary svg {{
        color: {INK} !important;
        fill: {INK} !important;
    }}

    [data-testid="stDataFrame"] {{
        border: 1px solid {LINE};
        border-radius: 12px;
        overflow: hidden;
    }}

    [data-testid="stAlert"] {{
        border-radius: 12px;
    }}

    .stCaption {{
        color: {SLATE};
    }}

    /* Modern prediction dialog */
    [data-testid="stDialog"] {{
        border-radius: 22px !important;
        border: 1px solid #DDE5EC !important;
        box-shadow: 0 25px 80px rgba(10,35,55,.22) !important;
    }}

    [data-testid="stDialog"] > div {{
        border-radius: 22px !important;
        padding: 1.35rem !important;
    }}

    .prediction-modal {{
        text-align: center;
        padding: 1rem .5rem 1.1rem;
        animation: popupFade .4s ease-out;
    }}

    .prediction-icon {{
        width: 82px;
        height: 82px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 2.5rem;
        margin: 0 auto 1.2rem;
        box-shadow: 0 8px 25px rgba(18,38,58,.09);
    }}

    .prediction-heading {{
        color: #12263A;
        font-size: 1.45rem;
        font-weight: 800;
        letter-spacing: -.5px;
        margin-bottom: 1.25rem;
    }}

    .prediction-label {{
        color: #82909D;
        font-size: .68rem;
        font-weight: 800;
        letter-spacing: 2px;
        margin-bottom: .7rem;
    }}

    .prediction-result {{
        display: block;
        padding: .9rem 1rem;
        border-radius: 13px;
        font-size: 1.12rem;
        font-weight: 800;
        width: 100%;
        box-sizing: border-box;
    }}

    .prediction-description {{
        color: #667788;
        font-size: .9rem;
        line-height: 1.65;
        margin: 1rem .1rem .6rem;
        padding: 0 .3rem;
    }}

    .prediction-indicator {{
        width: 38px;
        height: 4px;
        border-radius: 10px;
        margin: 1.2rem auto .1rem;
    }}

    .prediction-note {{
        color: #82909D;
        font-size: .73rem;
        line-height: 1.5;
        text-align: center;
        margin-top: .5rem;
    }}

    @keyframes popupFade {{
        from {{
            opacity: 0;
            transform: translateY(12px) scale(.98);
        }}
        to {{
            opacity: 1;
            transform: translateY(0) scale(1);
        }}
    }}

    @media (max-width: 768px) {{
        .block-container {{
            padding: 1rem 1rem 2rem;
        }}

        .hero {{
            padding: 1.7rem 1.4rem;
            border-radius: 15px;
        }}

        .hero h1 {{
            font-size: 1.8rem;
        }}

        .panel {{
            padding: 1.1rem;
        }}

        [data-testid="stForm"] {{
            padding: .9rem;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------
def page_header(title: str, subtitle: str = "") -> None:
    st.markdown(
        f"<div class='page-title'>{title}</div>",
        unsafe_allow_html=True,
    )

    if subtitle:
        st.markdown(
            f"<div class='page-sub'>{subtitle}</div>",
            unsafe_allow_html=True,
        )


def stat_card(value: str, label: str) -> None:
    st.markdown(
        f"""
        <div class='stat'>
            <div class='v'>{value}</div>
            <div class='l'>{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def yes_no(label: str, help_text: str | None = None) -> int:
    return 1 if st.selectbox(
        label,
        ["No", "Yes"],
        help=help_text
    ) == "Yes" else 0


# ------------------------------------------------------------------
# Modern prediction popup dialog
# ------------------------------------------------------------------
@st.dialog("Return Assessment", width="small")
def show_prediction_dialog(prediction):

    style = CLASS_STYLE.get(prediction)

    if style is None:
        st.error(f"Unexpected prediction class: {prediction}")
        return

    title = html.escape(style["title"])
    description = html.escape(style["description"])

    # Build the HTML as one string to avoid indentation issues.
    popup_html = (
        '<div class="prediction-modal">'
        f'<div class="prediction-icon" style="background:{style["bg"]}; color:{style["color"]};">'
        f'{style["icon"]}</div>'
        '<div class="prediction-heading">Assessment complete</div>'
        '<div class="prediction-label">PREDICTED CATEGORY</div>'
        f'<div class="prediction-result" style="color:{style["color"]}; background:{style["bg"]}; border:1px solid {style["color"]}30;">'
        f'{title}</div>'
        f'<div class="prediction-description">{description}</div>'
        f'<div class="prediction-indicator" style="background:{style["color"]};"></div>'
        '<div class="prediction-note">This is a model-generated assessment, not proof of misconduct.</div>'
        '</div>'
    )

    st.markdown(
        popup_html,
        unsafe_allow_html=True,
    )

    if st.button("Done", key="close_prediction", width="stretch"):
        st.rerun()


# ------------------------------------------------------------------
# Load model package
# ------------------------------------------------------------------
@st.cache_resource
def load_model():
    return joblib.load("return_abuse_model.pkl")


try:
    model_package = load_model()

except FileNotFoundError:
    st.error(
        "Model file `return_abuse_model.pkl` was not found. "
        "Place it in the same folder as app.py and rerun."
    )
    st.stop()


model = model_package["model"]
encoder = model_package["encoder"]
categorical_cols = model_package["categorical_cols"]
numerical_cols = model_package["numerical_cols"]
binary_cols = model_package["binary_cols"]
label_map = model_package["label_map"]


# ------------------------------------------------------------------
# Sidebar
# ------------------------------------------------------------------
with st.sidebar:

    st.markdown(
        """
        <div class="brand">
            <div class="brand-mark">🛒</div>
            <div>
                <div class="brand-name">ReturnGuard</div>
                <div class="brand-sub">Return abuse detection</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    page = st.radio(
        "Navigate",
        [
            "🏠 Home",
            "🔍 Prediction",
            "📊 Model Performance",
            "📈 Feature Importance",
            "ℹ️ About",
        ],
        label_visibility="collapsed",
    )

    st.divider()

    st.markdown(
        """
        <div class="side-card">
            <span>Selected model</span>
            <b>Random Forest</b><br>
            97.18% accuracy · 4 return classes
        </div>
        """,
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------------
# HOME
# ------------------------------------------------------------------
if page == "🏠 Home":

    st.markdown(
        """
        <div class="hero">
            <h1>Catch return abuse before the refund goes out</h1>
            <p>
                Enter a return request and get a prediction of whether it is
                legitimate, a policy abuse, fraud, or wardrobing.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        stat_card("60,000", "Records in dataset")

    with c2:
        stat_card("25", "Input features")

    with c3:
        stat_card("4", "Return types detected")

    with c4:
        stat_card("97.18%", "Model accuracy")

    st.write("")

    left, right = st.columns(2)

    with left:
        st.markdown(
            """
            <div class="panel">
                <h4>What the model detects</h4>
                <ul>
                    <li><b>Legitimate:</b> a genuine return</li>
                    <li><b>Policy abuser:</b> frequent or borderline returns that exploit policy</li>
                    <li><b>Fraudulent return:</b> deliberate deception for a refund</li>
                    <li><b>Wardrobing:</b> buying, using, then returning an item</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        st.markdown(
            """
            <div class="panel">
                <h4>Models compared</h4>
                <ul>
                    <li>K-Nearest Neighbours</li>
                    <li>Gaussian and Bernoulli Naive Bayes</li>
                    <li>Decision Tree</li>
                    <li><b>Random Forest (selected)</b></li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ------------------------------------------------------------------
# PREDICTION
# ------------------------------------------------------------------
elif page == "🔍 Prediction":

    page_header(
        "Check a return",
        "Review the customer and order information to estimate the return risk."
    )

    st.caption(
        "Complete the fields below. The model will compare the request "
        "against learned return patterns."
    )

    with st.form("prediction_form"):

        col1, col2 = st.columns(2, gap="large")

        # Customer information
        with col1:

            st.markdown(
                "<div class='section-label'>👤 Customer</div>",
                unsafe_allow_html=True,
            )

            age = st.number_input(
                "Age",
                min_value=18,
                max_value=100,
                value=30,
            )

            account_age_days = st.number_input(
                "Account age (days)",
                min_value=1,
                value=365,
            )

            customer_segment = st.selectbox(
                "Customer segment",
                ["New", "Silver", "Bronze", "Gold", "Platinum"],
            )

            country = st.selectbox(
                "Country",
                ["US", "FR", "CA", "IN", "DE", "GB", "AU", "BR"],
            )

            platform = st.selectbox(
                "Platform",
                ["Web Browser", "Tablet App", "Mobile App"],
            )

            device_type = st.selectbox(
                "Device type",
                ["iPhone", "MacBook", "iPad", "Windows PC", "Android"],
            )

            payment_method = st.selectbox(
                "Payment method",
                [
                    "Crypto",
                    "PayPal",
                    "Debit Card",
                    "Buy Now Pay Later",
                    "Credit Card",
                    "Gift Card",
                ],
            )

            total_orders = st.number_input(
                "Total orders (lifetime)",
                min_value=1,
                value=10,
            )

            total_returns = st.number_input(
                "Total returns (lifetime)",
                min_value=0,
                value=1,
            )

            customer_support_contacts = st.number_input(
                "Customer support contacts",
                min_value=0,
                value=0,
            )

            previous_dispute_count = st.number_input(
                "Previous disputes",
                min_value=0,
                value=0,
            )

        # Order information
        with col2:

            st.markdown(
                "<div class='section-label'>📦 Order</div>",
                unsafe_allow_html=True,
            )

            product_category = st.selectbox(
                "Product category",
                [
                    "Toys",
                    "Books",
                    "Clothing",
                    "Home & Kitchen",
                    "Electronics",
                    "Shoes",
                    "Beauty",
                    "Furniture",
                    "Sports",
                    "Tools",
                    "Jewelry",
                    "Grocery",
                ],
            )

            return_reason = st.selectbox(
                "Return reason",
                [
                    "Defective/Broken",
                    "Wrong Item Sent",
                    "Item Not Received",
                    "Too Small",
                    "Found Better Price",
                    "Quality Issue",
                    "Too Large",
                    "Not As Described",
                    "Gift Duplicate",
                    "Changed Mind",
                    "Arrived Late",
                    "Accidental Order",
                ],
            )

            shipping_carrier = st.selectbox(
                "Shipping carrier",
                ["OnTrac", "FedEx", "USPS", "UPS", "DHL"],
            )

            avg_order_value = st.number_input(
                "Average order value ($)",
                min_value=0.0,
                value=100.0,
            )

            refund_amount = st.number_input(
                "Refund amount requested ($)",
                min_value=0.0,
                value=100.0,
            )

            # order_date = st.date_input("Order date")
            order_date = st.date_input(
                            "Order date",
                            min_value=date(2000, 1, 1),
                            max_value=date.today() - timedelta(days=1),
                            value=date.today() - timedelta(days=1)
                            )

            st.markdown(
                "<div class='section-label'>⚠️ Fraud indicators</div>",
                unsafe_allow_html=True,
            )

            f1, f2 = st.columns(2)

            with f1:

                is_high_value_item = yes_no("High-value item")
                discount_used = yes_no("Discount used")
                photo_evidence_provided = yes_no("Photo evidence provided")

            with f2:

                address_change_before_delivery = yes_no(
                    "Address changed before delivery"
                )

                multiple_accounts_flag = yes_no(
                    "Multiple accounts flag"
                )

                refund_to_different_account = yes_no(
                    "Refund to different account"
                )

        predict_btn = st.form_submit_button(
            "Run prediction",
            width="stretch",
        )


    @st.dialog("Invalid Input")
    def show_validation_popup():
        st.error("Total returns cannot be greater than total orders.")
        st.write("Please correct the values before proceeding.")

    if predict_btn:
        if total_returns > total_orders:
            show_validation_popup()
            st.stop()

        input_data = pd.DataFrame({

            "age": [age],
            "account_age_days": [account_age_days],
            "avg_order_value_usd": [avg_order_value],
            "refund_amount_requested_usd": [refund_amount],
            "total_orders_lifetime": [total_orders],
            "total_returns_lifetime": [total_returns],
            "customer_support_contacts": [customer_support_contacts],
            "previous_dispute_count": [previous_dispute_count],
            "order_year": [order_date.year],
            "order_month": [order_date.month],
            "order_day": [order_date.day],
            "is_high_value_item": [is_high_value_item],
            "discount_used": [discount_used],
            "photo_evidence_provided": [photo_evidence_provided],
            "address_change_before_delivery": [
                address_change_before_delivery
            ],
            "multiple_accounts_flag": [multiple_accounts_flag],
            "refund_to_different_account": [
                refund_to_different_account
            ],
            "customer_segment": [customer_segment],
            "country": [country],
            "platform": [platform],
            "device_type": [device_type],
            "payment_method": [payment_method],
            "product_category": [product_category],
            "return_reason": [return_reason],
            "shipping_carrier": [shipping_carrier],

        })

        try:

            # Numerical features: use raw values (NO SCALING)
            numeric_data = input_data[numerical_cols].copy()

            # Categorical features: apply saved OneHotEncoder
            encoded_data = encoder.transform(
                input_data[categorical_cols]
            )

            encoded_array = (
                encoded_data.toarray()
                if hasattr(encoded_data, "toarray")
                else encoded_data
            )

            encoded_df = pd.DataFrame(
                encoded_array,
                columns=[
                    str(i)
                    for i in range(encoded_array.shape[1])
                ],
            )

            # Binary features: keep unchanged
            binary_data = input_data[binary_cols].reset_index(
                drop=True
            )

            # Combine features in training order
            final_data = pd.concat(
                [
                    numeric_data.reset_index(drop=True),
                    binary_data,
                    encoded_df,
                ],
                axis=1,
            )

            # Ensure exact feature order
            if "feature_columns" in model_package:

                final_data = final_data.reindex(
                    columns=model_package["feature_columns"]
                )

            # Validate feature count
            if final_data.shape[1] != model.n_features_in_:

                raise ValueError(
                    f"Expected {model.n_features_in_} features, "
                    f"but received {final_data.shape[1]}."
                )

            # Make prediction
            prediction = int(model.predict(final_data)[0])

        except Exception as exc:

            st.error(
                f"The prediction could not be completed: {exc}"
            )

            st.stop()

        # Display predicted class in modern popup
        show_prediction_dialog(prediction)


# ------------------------------------------------------------------
# MODEL PERFORMANCE
# ------------------------------------------------------------------
elif page == "📊 Model Performance":

    page_header(
        "Model performance",
        "Results on the held-out test set."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        stat_card("97.18%", "Accuracy")

    with c2:
        stat_card("0.93", "Macro F1 score")

    with c3:
        stat_card("0.97", "Weighted F1 score")

    st.write("")

    report_df = pd.DataFrame({

        "Class": [
            "Legitimate",
            "Policy Abuser",
            "Fraudulent Return",
            "Wardrobing",
        ],

        "Precision": [1.00, 0.89, 0.96, 0.87],

        "Recall": [1.00, 0.96, 0.90, 0.84],

        "F1 Score": [1.00, 0.92, 0.93, 0.85],
    })

    left, right = st.columns([1, 1], gap="large")

    with left:

        st.markdown(
            "<div class='section-label'>Classification report</div>",
            unsafe_allow_html=True,
        )

        st.dataframe(
            report_df,
            width="stretch",
            hide_index=True,
            column_config={
                col: st.column_config.ProgressColumn(
                    col,
                    format="%.2f",
                    min_value=0.0,
                    max_value=1.0,
                )
                for col in ["Precision", "Recall", "F1 Score"]
            },
        )

        st.caption(
            "Wardrobing has the lowest recall (0.80), "
            "so some wardrobing cases are still classed as other types."
        )

    with right:

        st.markdown(
            "<div class='section-label'>F1 score by class</div>",
            unsafe_allow_html=True,
        )

        chart = (
            alt.Chart(report_df)
            .mark_bar(
                color=TEAL,
                cornerRadiusEnd=4,
            )
            .encode(
                x=alt.X(
                    "F1 Score:Q",
                    scale=alt.Scale(domain=[0, 1]),
                ),
                y=alt.Y(
                    "Class:N",
                    sort=None,
                    title=None,
                ),
                tooltip=["Class", "F1 Score"],
            )
            .properties(height=220)
        )

        st.altair_chart(
            chart,
            width="stretch",
            theme=None,
        )

    st.markdown(
        "<div class='section-label'>Confusion matrix</div>",
        unsafe_allow_html=True,
    )

    if os.path.exists("confusion_matrix.png"):

        img_col, _ = st.columns([3, 4])

        with img_col:
            st.image(
                "confusion_matrix.png",
                width="stretch",
            )

    else:

        st.info(
            "`confusion_matrix.png` was not found in the app folder."
        )


# ------------------------------------------------------------------
# FEATURE IMPORTANCE
# ------------------------------------------------------------------
elif page == "📈 Feature Importance":

    page_header(
        "Feature importance",
        "The 15 inputs that influence the Random Forest most."
    )

    if os.path.exists("feature_importance.csv"):

        feature_df = pd.read_csv("feature_importance.csv")

        # Get meaningful One-Hot Encoded feature names
        encoded_feature_names = encoder.get_feature_names_out(
            categorical_cols
        )

        # Reconstruct the complete feature names
        actual_feature_names = (
            numerical_cols
            + binary_cols
            + encoded_feature_names.tolist()
        )

        # Replace automatically generated numeric column names
        feature_mapping = {
            str(i): name
            for i, name in enumerate(encoded_feature_names)
        }

        feature_df["Feature"] = feature_df["Feature"].apply(
            lambda name: feature_mapping.get(
                str(name),
                str(name),
            )
        )

        # Select top 15 features
        top = feature_df.sort_values(
            by="Importance",
            ascending=False,
        ).head(15)

        value_col = "Importance"

        chart = (
            alt.Chart(top)
            .mark_bar(
                color=TEAL,
                cornerRadiusEnd=4,
            )
            .encode(
                x=alt.X(
                    f"{value_col}:Q",
                    title="Importance",
                ),
                y=alt.Y(
                    "Feature:N",
                    sort="-x",
                    title=None,
                ),
                tooltip=["Feature", value_col],
            )
            .properties(height=440)
        )

        st.altair_chart(
            chart,
            width="stretch",
            theme=None,
        )

        with st.expander("View data table"):

            st.dataframe(
                top,
                width="stretch",
                hide_index=True,
            )

    else:

        st.info(
            "`feature_importance.csv` was not found in the app folder."
        )



# ------------------------------------------------------------------
# ABOUT
# ------------------------------------------------------------------
elif page == "ℹ️ About":
    page_header("About this project")

    left, right = st.columns(2, gap="large")
    with left:
        st.markdown(
            """
            <div class="panel">
            <h4>E-commerce return abuse detection</h4>
            <p>A multi-class classifier that flags legitimate returns, policy abuse,
            fraudulent returns and wardrobing from customer and order data.</p>
            <p><b>Dataset:</b> 60,000 records, 25 features<br>
            <b>Selected model:</b> Random Forest<br>
            <b>Accuracy:</b> 97.18%</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            """
            <div class="panel">
            <h4>Built with</h4>
            <ul>
                <li>Python</li>
                <li>Scikit-learn</li>
                <li>Streamlit</li>
            </ul>
            <p>Models evaluated: KNN, Gaussian Naive Bayes, Bernoulli Naive Bayes,
            Decision Tree and Random Forest.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
#---------------------------------------------
   