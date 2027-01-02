import streamlit as st
import pandas as pd
import sqlite3
import random
import hashlib
import os
from datetime import datetime, timedelta

st.set_page_config(page_title="Telecom Billing Pro | Enterprise Call Analytics", page_icon="🌐", layout="wide")

if "lang" not in st.session_state:
    st.session_state.lang = "AR"

def change_language():
    st.session_state.lang = "AR" if "العربية" in st.session_state.lang_selector else "EN"

lang_col1, lang_col2 = st.columns([6.5, 1.3])
with lang_col1:
    st.markdown(
        f"<h3 style='color:#0d6efd; margin:0; padding-top:4px; text-align: {'right' if st.session_state.lang == 'AR' else 'left'};'>🌐 Telecom Billing Pro</h3>",
        unsafe_allow_html=True
    )
with lang_col2:
    st.selectbox(
        "🌐 Language / اللغة",
        ["العربية 🇪🇬", "English 🇺🇸"],
        index=0 if st.session_state.lang == "AR" else 1,
        key="lang_selector",
        on_change=change_language,
        label_visibility="collapsed"
    )

IS_AR = (st.session_state.lang == "AR")

T = {
    "dir": "rtl" if IS_AR else "ltr",
    "align": "right" if IS_AR else "left",
    "border_side": "border-right" if IS_AR else "border-left",
    "nav_login": "🔑 تسجيل الدخول / التسجيل" if IS_AR else "🔑 Login / Register",
    "nav_pricing": "💎 الباقات والتسعير" if IS_AR else "💎 Plans & Pricing",
    "nav_wa": "💬 واتساب" if IS_AR else "💬 WhatsApp",
    "pricing_h2": "💎 اختر الباقة المناسبة لحجم شركتك" if IS_AR else "💎 Choose the Right Plan for Your Company",
    "pricing_sub": "ابدأ بتجربة مجانية 7 أيام بدون أي التزام، أو اختر باقتك الشهرية أو السنوية." if IS_AR else "Start with a 7-day free trial with zero commitment, or choose a monthly/annual plan.",
    "reg_now_btn": "🚀 سجّل شركتك واشترك الآن" if IS_AR else "🚀 Register & Subscribe Now",
    "bot_title": "### 🤖 المساعد الذكي الفوري" if IS_AR else "### 🤖 Instant AI Assistant",
    "bot_placeholder": "مثال: ما هي الأسعار؟" if IS_AR else "e.g. What are the prices?",
    "bot_send": "إرسال 🚀" if IS_AR else "Send 🚀",
    "bot_welcome": "مرحباً بك! 🤖 أنا المساعد الذكي. اسألني أي سؤال حول الباقات أو طريقة الاستخدام." if IS_AR else "Welcome! 🤖 I'm your Smart Assistant. Ask me anything about pricing, CSV files, or features.",
    "portal_title": "🔒 منصة Telecom Billing Pro لمحاسبة مكالمات الشركات" if IS_AR else "🔒 Telecom Billing Pro — Enterprise Call Analytics",
    "portal_sub": "راقب استهلاك خطوط موظفيك بالثانية، امنع هدر الباقات، وأصدر فواتيرك بضغطة زر." if IS_AR else "Track employee call consumption per second, prevent bundle waste, and generate instant tax invoices.",
    "tab_login": "🔑 تسجيل الدخول" if IS_AR else "🔑 Login",
    "tab_reg": "🏢 تسجيل شركة جديدة" if IS_AR else "🏢 Register Company",
    "username": "اسم المستخدم (Username):" if IS_AR else "Username:",
    "password": "كلمة المرور (Password):" if IS_AR else "Password:",
    "login_btn": "دخول للنظام 🔓" if IS_AR else "Sign In 🔓",
    "comp_name": "اسم الشركة / المؤسسة:" if IS_AR else "Company / Organization Name:",
    "phone": "رقم هاتف التواصل (واتساب / اتصال):" if IS_AR else "Contact Phone (WhatsApp / Call):",
    "choose_plan": "اختر الباقة المطلوبة:" if IS_AR else "Select Subscription Plan:",
    "reg_btn": "إرسال طلب الاشتراك ✅" if IS_AR else "Submit Registration ✅",
    "welcome": "مرحباً،" if IS_AR else "Welcome,",
    "logout": "🚪 تسجيل الخروج" if IS_AR else "🚪 Logout",
    "settings": "⚙️ إعدادات التعاقد والباقة" if IS_AR else "⚙️ Billing & Bundle Settings",
    "inv_comp": "اسم الشركة في الفاتورة:" if IS_AR else "Company Name on Invoice:",
    "billing_mode": "نظام حساب الباقات في شركتك:" if IS_AR else "Bundle Calculation Mode:",
    "mode_pool": "باقة شركات موحدة (مجمّعة لكل الموظفين)" if IS_AR else "Corporate Shared Pool (All Employees)",
    "mode_ind": "باقة مستقلة لكل موظف (باقة باقة)" if IS_AR else "Individual Bundle per Employee",
    "home_net": "الشبكة الافتراضية (للخطوط غير المسجلة):" if IS_AR else "Default Home Network:",
    "bundle_pool": "رصيد الباقة الإجمالي للشركة (وحدات):" if IS_AR else "Total Company Bundle (Units):",
    "bundle_ind": "رصيد باقة الموظف الواحد (وحدات):" if IS_AR else "Bundle per Employee (Units):",
    "base_price": "سعر الباقة الأساسي (ج.م):" if IS_AR else "Base Bundle Price (EGP):",
    "multiplier": "معامل الشبكات الأخرى (وحدة/دقيقة):" if IS_AR else "Cross-Network Multiplier (Units/Min):",
    "extra_rate": "سعر الدقيقة خارج الباقة (ج.م):" if IS_AR else "Out-of-Bundle Rate (EGP/Min):",
    "tax": "ضريبة القيمة المضافة (%):" if IS_AR else "VAT Tax Rate (%):",
    "ignore_zero": "استبعاد المكالمات غير المجابة (0 ثانية)" if IS_AR else "Exclude Unanswered Calls (0 sec)",
    "dash_title": "📊 لوحة مراقبة استهلاك الموظفين" if IS_AR else "📊 Employee Call Analytics Dashboard",
    "upload_exp": "📂 اضغط هنا لرفع ملفات سجل المكالمات (CSV)" if IS_AR else "📂 Upload Call Detail Records (CSV Files)",
    "upload_lbl": "اختر ملف أو أكثر بصيغة CSV:" if IS_AR else "Choose one or more CSV files:",
    "dl_sample": "⬇️ تحميل نموذج 50 مكالمة" if IS_AR else "⬇️ Download 50-Call Sample",
    "m_sec": "إجمالي الثواني" if IS_AR else "Total Seconds",
    "m_rem": "إجمالي المتبقي بالباقات" if IS_AR else "Remaining Units",
    "m_extra": "التكلفة الإضافية" if IS_AR else "Extra Cost",
    "m_total": "الإجمالي بالضريبة" if IS_AR else "Total Incl. VAT",
    "t_summary": "📊 الملخص والأداء" if IS_AR else "📊 Summary",
    "t_details": "📋 السجل التفصيلي" if IS_AR else "📋 Detailed Logs",
    "t_invoice": "🧾 الفاتورة الرسمية" if IS_AR else "🧾 Official Invoice",
    "t_lines": "📱 دليل الخطوط" if IS_AR else "📱 Lines Directory",
    "t_archive": "🗄️ الأرشيف" if IS_AR else "🗄️ Archive",
    "t_guide": "📖 دليل الاستخدام الشامل" if IS_AR else "📖 Full User Guide",
    "t_admin": "👑 الإدارة (Admin)" if IS_AR else "👑 Admin Panel",
    "emp_perf": "👥 تقرير أداء واستهلاك كل موظف" if IS_AR else "👥 Employee Consumption Performance",
    "save_inv": "💾 اعتماد وحفظ هذه الفاتورة في أرشيفك الخاص" if IS_AR else "💾 Save Invoice to Archive",
    "support_title": "🛠️ الدعم الفني وتجديد الاشتراك" if IS_AR else "🛠️ Support & Renewal",
    "footer_rights": "© 2027 <b>Telecom Billing Pro</b> — جميع الحقوق محفوظة." if IS_AR else "© 2027 <b>Telecom Billing Pro</b> — All Rights Reserved.",
    "footer_dev": "تطوير وبرمجة: <b>م. فؤاد عباس (Fouad Abbas)</b> | لتطوير البرمجيات وحلول الأعمال" if IS_AR else "Developed by: <b>Eng. Fouad Abbas</b> | Business Software Solutions"
}

st.markdown(f"""
<style>
    [data-testid="stToolbar"] {{ visibility: hidden; }}
    footer {{ visibility: hidden; }}
    .stApp, .main, [data-testid="stSidebar"] {{ direction: {T['dir']}; text-align: {T['align']}; }}
    [data-testid="stMetric"] {{ background-color: #f8f9fa !important; border: 1px solid #e9ecef; {T['border_side']}: 5px solid #0d6efd; padding: 15px 20px; border-radius: 10px; }}
    [data-testid="stMetric"] label, [data-testid="stMetric"] div {{ color: #1a1a1a !important; }}
    .stTabs [data-baseweb="tab-list"] {{ gap: 6px; flex-wrap: wrap; }}
    .stTabs [data-baseweb="tab"] {{ background-color: #f1f3f5; color: #1a1a1a !important; border-radius: 8px 8px 0 0; padding: 10px 14px; font-weight: bold; }}
    .stTabs [aria-selected="true"] {{ background-color: #0d6efd !important; color: #ffffff !important; }}
    .saas-card {{ border: 1px solid #e0e6ed; border-radius: 16px; padding: 22px 18px; background-color: #ffffff !important; color: #1a1a1a !important; box-shadow: 0 8px 24px rgba(149, 157, 165, 0.12); text-align: center; margin-bottom: 12px; }}
    .saas-card-featured {{ border: 2px solid #0d6efd; border-radius: 16px; padding: 22px 18px; background: linear-gradient(180deg, #f0f7ff 0%, #ffffff 100%) !important; color: #1a1a1a !important; box-shadow: 0 10px 28px rgba(13, 110, 253, 0.18); text-align: center; margin-bottom: 12px; }}
    .saas-card h3, .saas-card h4, .saas-card p, .saas-card b, .saas-card span, .saas-card-featured h3, .saas-card-featured h4, .saas-card-featured p, .saas-card-featured b, .saas-card-featured span {{ color: #1a1a1a !important; }}
    .price-tag {{ font-size: 1.8em; font-weight: 800; color: #0d6efd !important; margin: 10px 0; }}
    .feature-list {{ text-align: {T['align']}; font-size: 0.92em; line-height: 1.9; margin-top: 12px; padding-top: 12px; border-top: 1px solid #edf2f7; }}
    .trial-banner {{ background: linear-gradient(90deg, #198754 0%, #20c997 100%); color: #ffffff !important; padding: 14px 20px; border-radius: 12px; text-align: center; margin-bottom: 20px; }}
    .trial-banner h4, .trial-banner p {{ color: #ffffff !important; margin: 0; }}
    [data-testid="stPopover"] {{ position: fixed !important; bottom: 25px !important; left: 25px !important; width: 58px !important; height: 58px !important; z-index: 99999 !important; }}
    [data-testid="stPopover"] > button {{ width: 58px !important; height: 58px !important; min-width: 58px !important; max-width: 58px !important; border-radius: 50% !important; background: linear-gradient(135deg, #0d6efd 0%, #0043a8 100%) !important; color: #ffffff !important; font-size: 25px !important; box-shadow: 0 6px 20px rgba(13, 110, 253, 0.45) !important; border: 2px solid #ffffff !important; padding: 0 !important; display: flex !important; align-items: center !important; justify-content: center !important; }}
    [data-testid="stPopover"] > button svg {{ display: none !important; }}
    .guide-box {{ background-color: #f8f9fa !important; color: #1a1a1a !important; border: 1px solid #dee2e6; {T['border_side']}: 5px solid #198754; padding: 18px 20px; border-radius: 10px; margin-bottom: 15px; }}
    .guide-box h4, .guide-box p, .guide-box b, .guide-box code {{ color: #1a1a1a !important; }}
    .custom-footer {{ text-align: center; margin-top: 35px; padding: 15px; border-top: 1px solid #e9ecef; color: #6c757d; font-size: 0.9em; }}
</style>
""", unsafe_allow_html=True)

conn = sqlite3.connect("telecom_billing_v4.db", check_same_thread=False)
c = conn.cursor()

c.execute('''CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password_hash TEXT, company_name TEXT, phone TEXT, plan_name TEXT, plan_days INTEGER, max_employees INTEGER DEFAULT 5, start_date TEXT, end_date TEXT, is_active INTEGER DEFAULT 0)''')
c.execute('''CREATE TABLE IF NOT EXISTS employee_lines (id INTEGER PRIMARY KEY AUTOINCREMENT, owner_username TEXT, line_number TEXT, employee_name TEXT, network TEXT)''')
c.execute('''CREATE TABLE IF NOT EXISTS invoices (id INTEGER PRIMARY KEY AUTOINCREMENT, owner_username TEXT, company_name TEXT, date TEXT, total_seconds INTEGER, extra_cost REAL, tax_amount REAL, final_total REAL)''')

def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

c.execute("INSERT OR IGNORE INTO users VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", ("admin", hash_password("Fouad@2027"), "الإدارة العامة (المطور)", "01010169726", "اشتراك دائم", 3650, 9999, "2027-01-01", "2037-01-01", 1))
conn.commit()

PLANS_INFO = {
    "Free Trial (7 Days - Up to 5 Employees) / تجربة مجانية": {"days": 7, "max_emp": 5},
    "Small Business (1,200 EGP/Mo - Up to 5 Employees) / باقة صغيرة": {"days": 30, "max_emp": 5},
    "Medium Business (2,500 EGP/Mo - Up to 15 Employees) / باقة متوسطة": {"days": 30, "max_emp": 15},
    "Enterprise Plan (5,000 EGP/Mo - Unlimited) / باقة كبرى": {"days": 30, "max_emp": 9999},
    "Annual VIP Plan (24,000 EGP/Yr - Unlimited) / باقة سنوية": {"days": 365, "max_emp": 9999}
}

def get_smart_bot_reply(question):
    q = question.lower().strip()
    if any(w in q for w in ["سعر", "باقة", "باقات", "اشتراك", "فلوس", "كام", "price", "plan", "cost", "تكلفة"]):
        return ("💎 **باقات الاشتراك المتاحة:**\n1. **التجربة المجانية (7 أيام):** `0 ج.م` (حتى 5 موظفين).\n2. **الباقة الصغيرة:** `1,200 ج.م / شهرياً`.\n3. **الباقة المتوسطة:** `2,500 ج.م / شهرياً`.\n4. **الباقة الكبرى:** `5,000 ج.م / شهرياً`.\n5. **الباقة السنوية VIP:** `24,000 ج.م / سنوياً`." if IS_AR else
                "💎 **Subscription Plans:**\n1. **Free Trial (7 Days):** `0 EGP` (up to 5 employees).\n2. **Starter:** `1,200 EGP / mo`.\n3. **Business:** `2,500 EGP / mo`.\n4. **Enterprise:** `5,000 EGP / mo`.\n5. **Annual VIP:** `24,000 EGP / yr`.")
    elif any(w in q for w in ["دفع", "تحويل", "فودافون", "انستاباي", "pay", "instapay", "تفعيل", "كاش"]):
        return ("💳 **طرق الدفع:** عبر **إنستاباي (InstaPay)** أو **فودافون كاش** على `01010169726`، وإرسال صورة التحويل على واتساب." if IS_AR else
                "💳 **Payment:** Pay via **InstaPay** or **Vodafone Cash** to `01010169726` and send the receipt on WhatsApp.")
    elif any(w in q for w in ["ملف", "csv", "رفع", "اكسيل", "excel", "سجل", "upload", "سنترال", "موبايل"]):
        return ("📂 **رفع الملفات:** صدّر سجل المكالمات بصيغة CSV من السنترال أو تطبيق الهاتف، وسمِّ كل ملف باسم الموظف وارفعه دفعة واحدة." if IS_AR else
                "📂 **CSV Upload:** Export CDR logs as CSV from your PBX or Android app, name each file after the employee, and upload them together.")
    elif any(w in q for w in ["خطوط", "دليل", "رقم", "شبكة", "شبكات", "directory", "line"]):
        return ("📱 **دليل الخطوط:** أضف أرقام خطوط شركتك وأسماء الموظفين في تبويب **📱 دليل الخطوط**، وسيتعرف النظام على شبكة كل خط تلقائياً." if IS_AR else
                "📱 **Line Directory:** Add your SIM numbers and employee names in the **Lines Directory** tab; the system auto-detects each network.")
    elif any(w in q for w in ["امان", "أمان", "خصوصية", "تسريب", "بيانات", "ارقام", "security", "privacy"]):
        return ("🔒 **الخصوصية:** تتم معالجة المكالمات لحظياً دون تخزين أرقام عملائك على السيرفر إطلاقاً." if IS_AR else
                "🔒 **Privacy:** Call logs are processed in memory and client numbers are never stored on the server.")
    else:
        return ("🤖 أهلاً بك! اسألني عن: **الباقات والأسعار**، **رفع ملفات CSV**، **دليل الخطوط**، أو **طرق الدفع والدعم**." if IS_AR else
                "🤖 Welcome! Ask me about: **Pricing**, **CSV Upload**, **Line Directory**, or **Payment & Support**.")

def render_footer():
    st.markdown(f'<div class="custom-footer"><p style="margin:0;">{T["footer_rights"]}</p><p style="margin:4px 0 0 0;">{T["footer_dev"]}</p></div>', unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.company_name = ""
    st.session_state.end_date = ""
    st.session_state.plan_name = ""
    st.session_state.max_employees = 5

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

with st.popover("🤖"):
    st.markdown(T["bot_title"])
    chat_box = st.container(height=250)
    with chat_box:
        with st.chat_message("assistant"):
            st.markdown(T["bot_welcome"])
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
    pop_q = st.text_input("Ask", key="float_bot_input", placeholder=T["bot_placeholder"], label_visibility="collapsed")
    if st.button(T["bot_send"], key="float_bot_btn", use_container_width=True, type="primary"):
        if pop_q:
            st.session_state.chat_history.append({"role": "user", "content": pop_q})
            st.session_state.chat_history.append({"role": "assistant", "content": get_smart_bot_reply(pop_q)})
            st.rerun()

if not st.session_state.logged_in:
    if "show_pricing_page" not in st.session_state:
        st.session_state.show_pricing_page = False

    nav1, nav2, nav3 = st.columns([1.5, 1.5, 1.2])
    with nav1:
        if st.button(T["nav_login"], use_container_width=True, type="secondary" if st.session_state.show_pricing_page else "primary"):
            st.session_state.show_pricing_page = False
            st.rerun()
    with nav2:
        if st.button(T["nav_pricing"], use_container_width=True, type="primary" if st.session_state.show_pricing_page else "secondary"):
            st.session_state.show_pricing_page = True
            st.rerun()
    with nav3:
        st.link_button(T["nav_wa"], "https://wa.me", use_container_width=True)

    st.divider()

    if st.session_state.show_pricing_page:
        st.markdown(f"<h2 style='text-align: center; color: #0d6efd;'>{T['pricing_h2']}</h2>", unsafe_allow_html=True)
        st.markdown(f"<p style='text-align: center; color: #6c757d; margin-bottom: 20px;'>{T['pricing_sub']}</p>", unsafe_allow_html=True)
        if IS_AR:
            st.markdown('<div class="trial-banner"><h4>🎁 تجربة مجانية لمدة 7 أيام (0 ج.م) — حتى 5 موظفين!</h4><p style="font-size: 0.92em; margin-top: 4px;">سجّل شركتك الآن وجرّب النظام بالكامل على ملفاتك الحقيقية قبل دفع أي اشتراك.</p></div>', unsafe_allow_html=True)
            c1, c2, c3, c4 = st.columns(4)
            with c1: st.markdown('<div class="saas-card"><h4>🥉 الباقة الصغيرة</h4><div class="price-tag">1,200 <small style="font-size:0.45em;">ج.م / شهر</small></div><div class="feature-list">✅ حتى <b>5 موظفين</b><br>✅ حساب بالثانية<br>✅ جميع الشبكات المصرية<br>✅ دليل ربط الخطوط<br>✅ فواتير ضريبية PDF</div></div>', unsafe_allow_html=True)
            with c2: st.markdown('<div class="saas-card-featured"><span style="background:#0d6efd; color:#fff !important; padding:3px 10px; border-radius:20px; font-size:0.78em;">⭐ الأكثر طلباً</span><h4 style="margin-top:8px;">🥈 الباقة المتوسطة</h4><div class="price-tag">2,500 <small style="font-size:0.45em;">ج.م / شهر</small></div><div class="feature-list">✅ حتى <b>15 موظف</b><br>✅ رفع ملفات متعددة<br>✅ باقات مجمعة وفردية<br>✅ تقارير أداء الموظفين<br>✅ دعم مباشر واتساب</div></div>', unsafe_allow_html=True)
            with c3: st.markdown('<div class="saas-card"><h4>🥇 الباقة الكبرى</h4><div class="price-tag">5,000 <small style="font-size:0.45em;">ج.م / شهر</small></div><div class="feature-list">✅ <b>عدد مفتوح</b><br>✅ أرشيف غير محدود<br>✅ تخصيص الشبكات<br>✅ فواتير فردية<br>✅ أولوية الدعم الفني</div></div>', unsafe_allow_html=True)
            with c4: st.markdown('<div class="saas-card" style="border-top:5px solid #ffc107;"><span style="background:#ffc107; padding:3px 10px; border-radius:20px; font-size:0.78em;">👑 وفر 60%</span><h4 style="margin-top:8px;">💎 السنوية VIP</h4><div class="price-tag">24,000 <small style="font-size:0.45em;">ج.م / سنة</small></div><div class="feature-list">✅ <b>عدد مفتوح</b> طوال العام<br>✅ جميع مزايا الكبرى<br>✅ تثبيت السعر لسنة<br>✅ تهيئة مجانية للفريق<br>✅ دعم VIP 24/7</div></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="trial-banner"><h4>🎁 Start with a 7-Day Free Trial (0 EGP) — Up to 5 Employees!</h4><p style="font-size: 0.92em; margin-top: 4px;">Register your company below and test the full system on your real call logs.</p></div>', unsafe_allow_html=True)
            c1, c2, c3, c4 = st.columns(4)
            with c1: st.markdown('<div class="saas-card"><h4>🥉 Starter</h4><div class="price-tag">1,200 <small style="font-size:0.45em;">EGP / Mo</small></div><div class="feature-list">✅ Up to <b>5 Employees</b><br>✅ Per-second billing<br>✅ All networks supported<br>✅ Line Directory<br>✅ VAT Invoices</div></div>', unsafe_allow_html=True)
            with c2: st.markdown('<div class="saas-card-featured"><span style="background:#0d6efd; color:#fff !important; padding:3px 10px; border-radius:20px; font-size:0.78em;">⭐ Popular</span><h4 style="margin-top:8px;">🥈 Business</h4><div class="price-tag">2,500 <small style="font-size:0.45em;">EGP / Mo</small></div><div class="feature-list">✅ Up to <b>15 Employees</b><br>✅ Bulk CSV upload<br>✅ Shared & Individual<br>✅ Staff analytics<br>✅ WhatsApp Support</div></div>', unsafe_allow_html=True)
            with c3: st.markdown('<div class="saas-card"><h4>🥇 Enterprise</h4><div class="price-tag">5,000 <small style="font-size:0.45em;">EGP / Mo</small></div><div class="feature-list">✅ <b>Unlimited</b> Staff<br>✅ Unlimited Archive<br>✅ Custom multipliers<br>✅ Custom invoices<br>✅ Priority Support</div></div>', unsafe_allow_html=True)
            with c4: st.markdown('<div class="saas-card" style="border-top:5px solid #ffc107;"><span style="background:#ffc107; padding:3px 10px; border-radius:20px; font-size:0.78em;">👑 Save 60%</span><h4 style="margin-top:8px;">💎 Annual VIP</h4><div class="price-tag">24,000 <small style="font-size:0.45em;">EGP / Yr</small></div><div class="feature-list">✅ <b>Unlimited</b> Staff<br>✅ All Enterprise features<br>✅ 12-month price lock<br>✅ Free team setup<br>✅ 24/7 VIP Support</div></div>', unsafe_allow_html=True)
        st.write("")
        b1, b2, b3 = st.columns([1.5, 1, 1.5])
        with b2:
            if st.button(T["reg_now_btn"], use_container_width=True, type="primary"):
                st.session_state.show_pricing_page = False
                st.rerun()
    else:
        st.markdown(f"<h2 style='text-align: center; color: #0d6efd;'>{T['portal_title']}</h2>", unsafe_allow_html=True)
        st.markdown(f"<p style='text-align: center; color: #6c757d; margin-bottom: 20px;'>{T['portal_sub']}</p>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1, 1.6, 1])
        with col2:
            auth_tabs = st.tabs([T["tab_login"], T["tab_reg"]])
            with auth_tabs[0]:
                with st.form("login_form"):
                    user_input = st.text_input(T["username"])
                    pass_input = st.text_input(T["password"], type="password")
                    if st.form_submit_button(T["login_btn"], use_container_width=True, type="primary"):
                        c.execute("SELECT password_hash, company_name, is_active, end_date, plan_name, max_employees FROM users WHERE username = ?", (user_input.strip(),))
                        record = c.fetchone()
                        if record and record[0] == hash_password(pass_input):
                            is_active, end_date_str = record[2], record[3]
                            if is_active == 1 and end_date_str and user_input.strip() != "admin":
                                if datetime.now().date() > datetime.strptime(end_date_str, "%Y-%m-%d").date():
                                    c.execute("UPDATE users SET is_active = 0 WHERE username = ?", (user_input.strip(),))
                                    conn.commit()
                                    is_active = 0
                            if is_active == 1:
                                st.session_state.logged_in = True
                                st.session_state.username = user_input.strip()
                                st.session_state.company_name = record[1]
                                st.session_state.end_date = end_date_str
                                st.session_state.plan_name = record[4]
                                st.session_state.max_employees = record[5] if record[5] else 5
                                st.rerun()
                            else:
                                st.warning("⏳ Account pending activation or expired." if not IS_AR else "⏳ الحساب بانتظار التفعيل أو انتهت مدته.")
                        else:
                            st.error("❌ Invalid credentials." if not IS_AR else "❌ اسم المستخدم أو كلمة المرور غير صحيحة.")
            with auth_tabs[1]:
                with st.form("register_form"):
                    reg_comp = st.text_input(T["comp_name"])
                    reg_phone = st.text_input(T["phone"])
                    reg_plan = st.selectbox(T["choose_plan"], list(PLANS_INFO.keys()))
                    reg_user = st.text_input(T["username"])
                    reg_pass = st.text_input(T["password"], type="password")
                    if st.form_submit_button(T["reg_btn"], use_container_width=True):
                        if reg_comp and reg_phone and reg_user and reg_pass:
                            try:
                                p_data = PLANS_INFO[reg_plan]
                                c.execute("INSERT INTO users (username, password_hash, company_name, phone, plan_name, plan_days, max_employees, is_active) VALUES (?, ?, ?, ?, ?, ?, ?, 0)",
                                          (reg_user.strip(), hash_password(reg_pass), reg_comp.strip(), reg_phone.strip(), reg_plan, p_data["days"], p_data["max_emp"]))
                                conn.commit()
                                st.success("🎉 Registered! We will contact you shortly." if not IS_AR else "🎉 تم تسجيل الطلب بنجاح! سنتواصل معك لتفعيل الحساب.")
                            except sqlite3.IntegrityError:
                                st.error("⚠️ Username already exists." if not IS_AR else "⚠️ اسم المستخدم مستخدم بالفعل.")
                        else:
                            st.warning("Please fill all fields." if not IS_AR else "يرجى ملء جميع الحقول.")
    render_footer()
    st.stop()

st.sidebar.success(f"{T['welcome']} {st.session_state.company_name}")
if st.session_state.username != "admin" and st.session_state.end_date:
    days_left = (datetime.strptime(st.session_state.end_date, "%Y-%m-%d").date() - datetime.now().date()).days
    st.sidebar.info(f"📅 {st.session_state.plan_name}\n\n⏳ {days_left} Days Left ({st.session_state.end_date})")

with st.sidebar.expander("🔑 Change Password / تغيير كلمة المرور"):
    new_own_pass = st.text_input("New Password:", type="password", key="own_pass_input")
    if st.button("Save / حفظ", use_container_width=True) and new_own_pass:
        c.execute("UPDATE users SET password_hash = ? WHERE username = ?", (hash_password(new_own_pass), st.session_state.username))
        conn.commit()
        st.success("Updated!")

if st.sidebar.button(T["logout"], use_container_width=True):
    st.session_state.logged_in = False
    st.rerun()

st.sidebar.divider()
st.sidebar.header(T["settings"])
company_name = st.sidebar.text_input(T["inv_comp"], value=st.session_state.company_name)
billing_mode = st.sidebar.radio(T["billing_mode"], [T["mode_pool"], T["mode_ind"]])
default_home_network = st.sidebar.selectbox(T["home_net"], ["Vodafone", "Orange", "Etisalat", "WE"])
bundle_units = st.sidebar.number_input(T["bundle_pool"] if billing_mode == T["mode_pool"] else T["bundle_ind"], min_value=0, value=1000, step=100)
base_bundle_price = st.sidebar.number_input(T["base_price"], min_value=0.0, value=0.0, step=10.0)
other_net_multiplier = st.sidebar.number_input(T["multiplier"], min_value=1, value=5)
extra_rate_per_min = st.sidebar.number_input(T["extra_rate"], min_value=0.0, value=0.20, step=0.01)
tax_rate = st.sidebar.slider(T["tax"], min_value=0, max_value=30, value=14)
ignore_zero_calls = st.sidebar.checkbox(T["ignore_zero"], value=True)

st.sidebar.divider()
st.sidebar.markdown(f'<div style="text-align:center; padding:10px; background:#f1f3f5; border-radius:8px; color:#1a1a1a !important;"><p style="margin-bottom:8px; font-weight:bold; font-size:0.9em;">{T["support_title"]}</p><a href="https://wa.me" target="_blank" style="background:#25D366; color:#fff !important; padding:7px 14px; text-decoration:none; border-radius:6px; font-size:0.85em; font-weight:bold; display:inline-block;">💬 01010169726</a></div>', unsafe_allow_html=True)

bundle_unit_seconds = bundle_units * 60
extra_rate_per_sec = extra_rate_per_min / 60

def format_phone(phone_number):
    num = str(phone_number).strip().replace("+20", "0").replace("+2", "").replace(" ", "").replace(".0", "")
    return "0" + num if len(num) == 10 and num.startswith(("10", "11", "12", "15")) else num

def get_network(phone_number):
    num = format_phone(phone_number)
    if num.startswith("010"): return "Vodafone"
    elif num.startswith("011"): return "Etisalat"
    elif num.startswith("012"): return "Orange"
    elif num.startswith("015"): return "WE"
    return "Landline/Other"

def get_company_line_directory(owner_user):
    c.execute("SELECT line_number, employee_name, network FROM employee_lines WHERE owner_username = ?", (owner_user,))
    return {format_phone(r[0]): {"name": r[1], "network": r[2]} for r in c.fetchall()}

def standardize_columns(df, default_emp_name="Employee"):
    col_map = {}
    for col in df.columns:
        c_lower = str(col).strip().lower()
        if c_lower in ["الرقم", "number", "phone", "phone number", "address", "destination", "called"]: col_map[col] = "الرقم"
        elif c_lower in ["المدة_بالثانية", "duration", "duration (sec)", "seconds"]: col_map[col] = "المدة_بالثانية"
        elif c_lower in ["الموظف", "employee", "agent", "extension", "caller", "source", "from"]: col_map[col] = "الموظف"
        elif c_lower in ["name", "contact", "الاسم"]: col_map[col] = "اسم_العميل"
        elif c_lower in ["type", "call type", "النوع"]: col_map[col] = "النوع"
    df = df.rename(columns=col_map)
    if "الموظف" not in df.columns: df["الموظف"] = default_emp_name
    return df

def generate_sample_csv(num_rows=30):
    employees = ["Ahmed Ali", "Sara Mahmoud", "Karim Hassan", "Mona Tarek"] if not IS_AR else ["أحمد علي", "سارة محمود", "كريم حسن", "منى طارق"]
    prefixes = ["010", "011", "012", "015"]
    return pd.DataFrame([{"الموظف": random.choice(employees), "الرقم": random.choice(prefixes) + str(random.randint(10000000, 99999999)), "المدة_بالثانية": random.choice([25, 60, 130, 245, 390])} for _ in range(num_rows)])

def process_outgoing_billing(df, mode, line_dir):
    if "النوع" in df.columns:
        df = df[df["النوع"].astype(str).str.lower().isin(["outgoing", "2", "صادرة", "صادر"])]
    is_pooled = (mode == T["mode_pool"])
    pooled_remaining = bundle_unit_seconds
    emp_balances, total_extra_cost, results = {}, 0.0, []
    for _, row in df.iterrows():
        duration_sec = int(float(row["المدة_بالثانية"]))
        if ignore_zero_calls and duration_sec == 0: continue
        raw_emp = str(row.get("الموظف", "Employee")).strip() or "Employee"
        f_emp = format_phone(raw_emp)
        if f_emp in line_dir:
            emp, emp_home_net = line_dir[f_emp]["name"], line_dir[f_emp]["network"]
        else:
            emp = raw_emp
            det = get_network(f_emp)
            emp_home_net = det if det != "Landline/Other" else default_home_network
        client_name = str(row.get("اسم_العميل", "-")).strip() or "-"
        number = format_phone(row["الرقم"])
        target_network = get_network(number)
        multiplier = 1 if target_network == emp_home_net else other_net_multiplier
        req_sec = duration_sec * multiplier
        current_rem = pooled_remaining if is_pooled else emp_balances.setdefault(emp, bundle_unit_seconds)
        if current_rem >= req_sec:
            current_rem -= req_sec
            consumed_units, extra_sec, cost = round(req_sec / 60, 2), 0, 0.0
        else:
            extra_sec = round(duration_sec - (current_rem / multiplier), 2)
            consumed_units, current_rem = round(current_rem / 60, 2), 0
            cost = round(extra_sec * extra_rate_per_sec, 4)
            total_extra_cost += cost
        if is_pooled: pooled_remaining = current_rem
        else: emp_balances[emp] = current_rem
        results.append({"Employee": emp, "Line Network": emp_home_net, "Client": client_name, "Phone": number, "Target Network": target_network, "Duration (sec)": duration_sec, "Units Consumed": consumed_units, "Extra Sec": extra_sec, "Extra Cost (EGP)": cost, "Remaining Units": round(current_rem / 60, 2)})
    total_rem = round(pooled_remaining / 60, 1) if is_pooled else (round(sum(emp_balances.values()) / 60, 1) if emp_balances else bundle_units)
    return pd.DataFrame(results), total_extra_cost, total_rem

st.title(f"{T['dash_title']} | {st.session_state.company_name}")
with st.expander(T["upload_exp"], expanded=True):
    col_up, col_gen = st.columns([2, 1])
    with col_up: uploaded_files = st.file_uploader(T["upload_lbl"], type=["csv"], accept_multiple_files=True)
    with col_gen: st.download_button(T["dl_sample"], data=generate_sample_csv(50).to_csv(index=False).encode("utf-8-sig"), file_name="sample_calls.csv", mime="text/csv")

calls_df = pd.concat([standardize_columns(pd.read_csv(f), os.path.splitext(f.name)[0]) for f in uploaded_files], ignore_index=True) if uploaded_files else generate_sample_csv(25)
report_df, subtotal_cost, remaining_units_final = process_outgoing_billing(calls_df, billing_mode, get_company_line_directory(st.session_state.username))

detected_emp_count = report_df["Employee"].nunique() if not report_df.empty else 0
if st.session_state.username != "admin" and detected_emp_count > st.session_state.max_employees:
    st.error(f"⛔ Plan Limit Exceeded! ({detected_emp_count}/{st.session_state.max_employees})" if not IS_AR else f"⛔ تجاوز الحد المسموح في باقتك! ({detected_emp_count}/{st.session_state.max_employees})")
    render_footer()
    st.stop()

total_sec_sum = int(report_df["Duration (sec)"].sum()) if not report_df.empty else 0
total_base_all = base_bundle_price if billing_mode == T["mode_pool"] else (base_bundle_price * detected_emp_count)
tax_amount = round((total_base_all + subtotal_cost) * (tax_rate / 100), 2)
final_total = round(total_base_all + subtotal_cost + tax_amount, 2)

tab_names = [T["t_summary"], T["t_details"], T["t_invoice"], T["t_lines"], T["t_archive"], T["t_guide"]]
if st.session_state.username == "admin": tab_names.append(T["t_admin"])
tabs = st.tabs(tab_names)

with tabs[0]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(T["m_sec"], f"{total_sec_sum:,}")
    c2.metric(T["m_rem"], f"{remaining_units_final:,}")
    c3.metric(T["m_extra"], f"{round(subtotal_cost, 2)} {'ج.م' if IS_AR else 'EGP'}")
    c4.metric(T["m_total"], f"{final_total} {'ج.م' if IS_AR else 'EGP'}")
    if not report_df.empty:
        st.subheader(T["emp_perf"])
        emp_sum = report_df.groupby(["Employee", "Line Network"]).agg(
            Calls=("Phone", "count"),
            Total_Sec=("Duration (sec)", "sum"),
            Total_Min=("Duration (sec)", lambda x: round(x.sum()/60, 1)),
            Units_Used=("Units Consumed", "sum"),
            Remaining=("Remaining Units", "last"),
            Extra_Cost=("Extra Cost (EGP)", "sum")
        ).reset_index().sort_values(by="Units_Used", ascending=False)
        
        if IS_AR:
            emp_sum = emp_sum.rename(columns={
                "Employee": "الموظف",
                "Line Network": "شبكة الخط",
                "Calls": "عدد المكالمات",
                "Total_Sec": "إجمالي الثواني",
                "Total_Min": "إجمالي الدقائق",
                "Units_Used": "الوحدات المستهلكة",
                "Remaining": "المتبقي بالباقة",
                "Extra_Cost": "التكلفة الإضافية (ج.م)"
            })
        st.dataframe(emp_sum, use_container_width=True, hide_index=True)

with tabs[1]:
    if not report_df.empty:
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            all_lbl = "الكل" if IS_AR else "All"
            selected_emp_filter = st.selectbox("تصفية حسب الموظف:" if IS_AR else "Filter by Employee:", [all_lbl] + list(report_df["Employee"].unique()))
        with col_f2:
            search_query = st.text_input("🔍 ابحث برقم الهاتف أو اسم العميل:" if IS_AR else "🔍 Search Phone / Client:")
        filtered_df = report_df.copy() if selected_emp_filter == all_lbl else report_df[report_df["Employee"] == selected_emp_filter].copy()
        if search_query:
            filtered_df = filtered_df[
                filtered_df["Employee"].astype(str).str.contains(search_query, case=False) |
                filtered_df["Client"].astype(str).str.contains(search_query, case=False) |
                filtered_df["Phone"].astype(str).str.contains(search_query)
            ]
        if IS_AR:
            filtered_df = filtered_df.rename(columns={
                "Employee": "الموظف",
                "Line Network": "شبكة خط الموظف",
                "Client": "العميل المطلوب",
                "Phone": "رقم الهاتف",
                "Target Network": "شبكة العميل",
                "Duration (sec)": "المدة (ثانية)",
                "Units Consumed": "الوحدات المستهلكة",
                "Extra Sec": "ثواني خارج الباقة",
                "Extra Cost (EGP)": "التكلفة الإضافية (ج.م)",
                "Remaining Units": "المتبقي بالباقة"
            })
        st.dataframe(filtered_df, use_container_width=True, hide_index=True)

with tabs[2]:
    entire_lbl = "الشركة بالكامل (جميع الموظفين)" if IS_AR else "Entire Company (All Employees)"
    inv_scope_list = [entire_lbl] + (list(report_df["Employee"].unique()) if not report_df.empty else [])
    selected_invoice_target = st.selectbox("نطاق الفاتورة:" if IS_AR else "Invoice Scope:", inv_scope_list)
    is_entire = (selected_invoice_target == entire_lbl or report_df.empty)
    inv_df = report_df if is_entire else report_df[report_df["Employee"] == selected_invoice_target]
    inv_title = company_name if is_entire else f"{company_name} — {selected_invoice_target}"
    inv_base = (base_bundle_price if is_entire else 0.0) if billing_mode == T["mode_pool"] else ((base_bundle_price * detected_emp_count) if is_entire else base_bundle_price)
    inv_sec = int(inv_df["Duration (sec)"].sum()) if not inv_df.empty else 0
    inv_extra = round(inv_df["Extra Cost (EGP)"].sum(), 2) if not inv_df.empty else 0.0
    inv_sub = round(inv_base + inv_extra, 2)
    inv_tax = round(inv_sub * (tax_rate / 100), 2)
    inv_final = round(inv_sub + inv_tax, 2)
    inv_rem = round(inv_df["Remaining Units"].iloc[-1], 1) if not inv_df.empty else bundle_units

    if IS_AR:
        st.markdown(f"""
        <div style="border:2px solid #dee2e6; border-radius:12px; padding:25px; background:#fff !important; color:#1a1a1a !important;">
            <h3 style="color:#0d6efd !important;">فاتورة استهلاك اتصالات — {inv_title}</h3>
            <p><strong>التاريخ:</strong> {datetime.now().strftime("%Y-%m-%d")} | <strong>نظام الباقة:</strong> {billing_mode}</p>
            <hr>
            <p>إجمالي الثواني المحتسبة: <strong>{inv_sec:,} ثانية</strong></p>
            <p>المتبقي في الباقة: <strong>{inv_rem:,} وحدة</strong></p>
            <p>سعر الباقة الأساسي: <strong>{inv_base} ج.م</strong></p>
            <p>التكلفة الإضافية خارج الباقة: <strong>{inv_extra} ج.م</strong></p>
            <p>ضريبة القيمة المضافة ({tax_rate}%): <strong>{inv_tax} ج.م</strong></p>
            <h4 style="color:#0d6efd !important;">الإجمالي المستحق: {inv_final} ج.م</h4>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="border:2px solid #dee2e6; border-radius:12px; padding:25px; background:#fff !important; color:#1a1a1a !important;">
            <h3 style="color:#0d6efd !important;">Telecom Billing Invoice — {inv_title}</h3>
            <p><strong>Date:</strong> {datetime.now().strftime("%Y-%m-%d")} | <strong>Mode:</strong> {billing_mode}</p>
            <hr>
            <p>Total Seconds: <strong>{inv_sec:,} sec</strong></p>
            <p>Remaining Units: <strong>{inv_rem:,}</strong></p>
            <p>Base Bundle Cost: <strong>{inv_base} EGP</strong></p>
            <p>Extra Cost: <strong>{inv_extra} EGP</strong></p>
            <p>VAT ({tax_rate}%): <strong>{inv_tax} EGP</strong></p>
            <h4 style="color:#0d6efd !important;">Total Due: {inv_final} EGP</h4>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    if st.button(T["save_inv"], type="primary"):
        c.execute("INSERT INTO invoices (owner_username, company_name, date, total_seconds, extra_cost, tax_amount, final_total) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (st.session_state.username, inv_title, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), inv_sec, inv_sub, inv_tax, inv_final))
        conn.commit()
        st.success("تم حفظ الفاتورة بنجاح!" if IS_AR else "Saved!")

with tabs[3]:
    st.subheader(T["t_lines"])
    with st.form("add_line_form"):
        l1, l2, l3 = st.columns([2, 2, 1])
        new_line_num = l1.text_input("رقم الخط (مثال: 01012345678):" if IS_AR else "Line Number:")
        new_line_emp = l2.text_input("اسم الموظف المستلم للخط:" if IS_AR else "Employee Name:")
        st.write("")
        if l3.form_submit_button("إضافة ➕" if IS_AR else "Add ➕", use_container_width=True) and new_line_num and new_line_emp:
            f_num = format_phone(new_line_num)
            c.execute("INSERT INTO employee_lines (owner_username, line_number, employee_name, network) VALUES (?, ?, ?, ?)",
                      (st.session_state.username, f_num, new_line_emp.strip(), get_network(f_num)))
            conn.commit()
            st.rerun()

    if IS_AR:
        q_lines = "SELECT id AS 'م', line_number AS 'رقم الخط', employee_name AS 'اسم الموظف', network AS 'الشبكة' FROM employee_lines WHERE owner_username = ?"
    else:
        q_lines = "SELECT id AS 'ID', line_number AS 'Line', employee_name AS 'Employee', network AS 'Network' FROM employee_lines WHERE owner_username = ?"
    st.dataframe(pd.read_sql_query(q_lines, conn, params=(st.session_state.username,)), use_container_width=True, hide_index=True)

with tabs[4]:
    st.subheader(T["t_archive"])
    if IS_AR:
        q_arch = "SELECT id AS 'رقم الفاتورة', company_name AS 'الشركة / الموظف', date AS 'التاريخ', total_seconds AS 'الثواني', final_total AS 'الإجمالي (ج.م)' FROM invoices WHERE owner_username = ? ORDER BY id DESC"
    else:
        q_arch = "SELECT id AS 'ID', company_name AS 'Scope', date AS 'Date', total_seconds AS 'Seconds', final_total AS 'Total (EGP)' FROM invoices WHERE owner_username = ? ORDER BY id DESC"
    st.dataframe(pd.read_sql_query(q_arch, conn, params=(st.session_state.username,)), use_container_width=True, hide_index=True)

with tabs[5]:
    st.subheader(T["t_guide"])
    if IS_AR:
        st.markdown("""
        <div class="guide-box">
            <h4>1️⃣ المرحلة الأولى: تهيئة دليل خطوط الموظفين</h4>
            <p>إذا كانت خطوط شركتك مسجلة بأرقام فقط ومن شبكات مختلفة، افتح تبويب <b>📱 دليل الخطوط</b> وأضف رقم كل خط واسم الموظف المستلم له مرة واحدة؛ سيتعرف النظام على شبكة كل خط تلقائياً.</p>
        </div>
        <div class="guide-box">
            <h4>2️⃣ المرحلة الثانية: استخراج ورفع ملفات المكالمات (CSV)</h4>
            <p>صدّر سجل المكالمات من السنترال أو من تطبيق الهاتف بصيغة <b>CSV</b>، وسمِّ كل ملف باسم الموظف، ثم ارفع جميع الملفات دفعة واحدة من زر الرفع بالأعلى.</p>
        </div>
        <div class="guide-box">
            <h4>3️⃣ المرحلة الثالثة: ضبط الباقة وإصدار الفواتير</h4>
            <p>حدد رصيد الوحدات وسعر الباقة الأساسي وسعر الدقيقة الإضافية من القائمة الجانبية، ثم اطبع الفاتورة الرسمية للشركة بالكامل أو لأي موظف محدد.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="guide-box">
            <h4>1. Line Directory</h4>
            <p>Map your company SIM numbers to employees so networks are detected automatically.</p>
        </div>
        <div class="guide-box">
            <h4>2. Upload CSV Logs</h4>
            <p>Export CDR logs from your PBX or Android app as CSV and upload all files together.</p>
        </div>
        <div class="guide-box">
            <h4>3. Billing & Invoices</h4>
            <p>Set bundle units, base price, and rates from the sidebar, then generate printable VAT invoices.</p>
        </div>
        """, unsafe_allow_html=True)

if st.session_state.username == "admin":
    with tabs[6]:
        st.subheader(T["t_admin"])
        all_users = pd.read_sql_query("SELECT username AS 'Username', company_name AS 'Company', phone AS 'Phone', plan_name AS 'Plan', max_employees AS 'Max Emp', end_date AS 'Expiry', is_active AS 'Active' FROM users WHERE username != 'admin'", conn)
        st.dataframe(all_users, use_container_width=True, hide_index=True)
        if not all_users.empty:
            st.divider()
            col_act1, col_act2 = st.columns(2)
            with col_act1:
                target_user = st.selectbox("Select User:", all_users["Username"].tolist())
                c_sub1, c_sub2 = st.columns(2)
                custom_days = c_sub1.selectbox("Days:", [7, 30, 90, 365], index=1)
                custom_max_emp = c_sub2.selectbox("Max Employees:", [5, 15, 50, 9999])
            with col_act2:
                b1, b2, b3 = st.columns(3)
                if b1.button("✅ Activate", use_container_width=True, type="primary"):
                    today = datetime.now().date()
                    c.execute("UPDATE users SET is_active = 1, start_date = ?, end_date = ?, max_employees = ? WHERE username = ?", (today.strftime("%Y-%m-%d"), (today + timedelta(days=custom_days)).strftime("%Y-%m-%d"), custom_max_emp, target_user))
                    conn.commit()
                    st.rerun()
                if b2.button("⛔ Suspend", use_container_width=True):
                    c.execute("UPDATE users SET is_active = 0 WHERE username = ?", (target_user,))
                    conn.commit()
                    st.rerun()
                if b3.button("🗑️ Delete", use_container_width=True):
                    c.execute("DELETE FROM users WHERE username = ?", (target_user,))
                    c.execute("DELETE FROM invoices WHERE owner_username = ?", (target_user,))
                    c.execute("DELETE FROM employee_lines WHERE owner_username = ?", (target_user,))
                    conn.commit()
                    st.rerun()
            st.divider()
            r1, r2 = st.columns([2, 1])
            new_reset_pass = r1.text_input(f"Reset Password for ({target_user}):", type="password")
            if r2.button("Update Password 🔄", use_container_width=True) and new_reset_pass:
                c.execute("UPDATE users SET password_hash = ? WHERE username = ?", (hash_password(new_reset_pass), target_user))
                conn.commit()
                st.success("Password updated!")

render_footer()
