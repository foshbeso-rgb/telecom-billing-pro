import streamlit as st
import pandas as pd
import sqlite3
import random
import hashlib
import os
from datetime import datetime, timedelta

# إعداد الصفحة
st.set_page_config(page_title="Telecom Billing Pro | Enterprise Call Analytics", page_icon="🌐", layout="wide")

# --- 1. إدارة اللغة (عربي / إنجليزي) ---
if "lang" not in st.session_state:
    st.session_state.lang = "AR"

lang_col1, lang_col2 = st.columns([5.5, 1.2])
with lang_col2:
    selected_lang = st.selectbox(
        "🌐 Language / اللغة",
        ["العربية 🇪🇬", "English 🇺🇸"],
        index=0 if st.session_state.lang == "AR" else 1,
        label_visibility="collapsed"
    )
    st.session_state.lang = "AR" if "العربية" in selected_lang else "EN"

IS_AR = st.session_state.lang == "AR"

T = {
    "dir": "rtl" if IS_AR else "ltr",
    "align": "right" if IS_AR else "left",
    "border_side": "border-right" if IS_AR else "border-left",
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

# --- 2. تنسيقات CSS الاحترافية + أيقونة المساعد الذكي الدائرية العائمة ---
st.markdown(f"""
<style>
    [data-testid="stToolbar"] {{ visibility: hidden; }}
    footer {{ visibility: hidden; }}
    .stApp, .main, [data-testid="stSidebar"] {{
        direction: {T['dir']};
        text-align: {T['align']};
    }}
    [data-testid="stMetric"] {{
        background-color: #f8f9fa !important;
        border: 1px solid #e9ecef;
        {T['border_side']}: 5px solid #0d6efd;
        padding: 15px 20px;
        border-radius: 10px;
    }}
    [data-testid="stMetric"] label, [data-testid="stMetric"] div {{
        color: #1a1a1a !important;
    }}
    .stTabs [data-baseweb="tab-list"] {{ gap: 6px; flex-wrap: wrap; }}
    .stTabs [data-baseweb="tab"] {{
        background-color: #f1f3f5;
        color: #1a1a1a !important;
        border-radius: 8px 8px 0 0;
        padding: 10px 14px;
        font-weight: bold;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: #0d6efd !important;
        color: #ffffff !important;
    }}
    .saas-card {{
        border: 1px solid #e0e6ed;
        border-radius: 16px;
        padding: 22px 18px;
        background-color: #ffffff !important;
        color: #1a1a1a !important;
        box-shadow: 0 8px 24px rgba(149, 157, 165, 0.12);
        text-align: center;
        margin-bottom: 12px;
    }}
    .saas-card-featured {{
        border: 2px solid #0d6efd;
        border-radius: 16px;
        padding: 22px 18px;
        background: linear-gradient(180deg, #f0f7ff 0%, #ffffff 100%) !important;
        color: #1a1a1a !important;
        box-shadow: 0 10px 28px rgba(13, 110, 253, 0.18);
        text-align: center;
        margin-bottom: 12px;
    }}
    .saas-card h3, .saas-card h4, .saas-card p, .saas-card b, .saas-card span,
    .saas-card-featured h3, .saas-card-featured h4, .saas-card-featured p, .saas-card-featured b, .saas-card-featured span {{
        color: #1a1a1a !important;
    }}
    .price-tag {{
        font-size: 1.8em;
        font-weight: 800;
        color: #0d6efd !important;
        margin: 10px 0;
    }}
    .feature-list {{
        text-align: {T['align']};
        font-size: 0.92em;
        line-height: 1.9;
        margin-top: 12px;
        padding-top: 12px;
        border-top: 1px solid #edf2f7;
    }}
    .trial-banner {{
        background: linear-gradient(90deg, #198754 0%, #20c997 100%);
        color: #ffffff !important;
        padding: 14px 20px;
        border-radius: 12px;
        text-align: center;
        margin-bottom: 20px;
    }}
    .trial-banner h4, .trial-banner p {{
        color: #ffffff !important;
        margin: 0;
    }}
    /* تحويل زر المساعد الذكي إلى دائرة عائمة صغيرة في زاوية الشاشة */
    [data-testid="stPopover"] {{
        position: fixed !important;
        bottom: 25px !important;
        left: 25px !important;
        width: 58px !important;
        height: 58px !important;
        z-index: 99999 !important;
    }}
    [data-testid="stPopover"] > button {{
        width: 58px !important;
        height: 58px !important;
        min-width: 58px !important;
        max-width: 58px !important;
        border-radius: 50% !important;
        background: linear-gradient(135deg, #0d6efd 0%, #0043a8 100%) !important;
        color: #ffffff !important;
        font-size: 25px !important;
        box-shadow: 0 6px 20px rgba(13, 110, 253, 0.45) !important;
        border: 2px solid #ffffff !important;
        padding: 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }}
    [data-testid="stPopover"] > button svg {{
        display: none !important;
    }}
    .guide-box {{
        background-color: #f8f9fa !important;
        color: #1a1a1a !important;
        border: 1px solid #dee2e6;
        {T['border_side']}: 5px solid #198754;
        padding: 18px 20px;
        border-radius: 10px;
        margin-bottom: 15px;
    }}
    .guide-box h4, .guide-box p, .guide-box b, .guide-box code {{
        color: #1a1a1a !important;
    }}
    .custom-footer {{
        text-align: center;
        margin-top: 35px;
        padding: 15px;
        border-top: 1px solid #e9ecef;
        color: #6c757d;
        font-size: 0.9em;
    }}
</style>
""", unsafe_allow_html=True)

# --- 3. إعداد قاعدة البيانات ---
conn = sqlite3.connect("telecom_billing_v4.db", check_same_thread=False)
c = conn.cursor()

c.execute('''
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password_hash TEXT,
        company_name TEXT,
        phone TEXT,
        plan_name TEXT,
        plan_days INTEGER,
        max_employees INTEGER DEFAULT 5,
        start_date TEXT,
        end_date TEXT,
        is_active INTEGER DEFAULT 0
    )
''')

c.execute('''
    CREATE TABLE IF NOT EXISTS employee_lines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_username TEXT,
        line_number TEXT,
        employee_name TEXT,
        network TEXT
    )
''')

c.execute('''
    CREATE TABLE IF NOT EXISTS invoices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_username TEXT,
        company_name TEXT,
        date TEXT,
        total_seconds INTEGER,
        extra_cost REAL,
        tax_amount REAL,
        final_total REAL
    )
''')

def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

c.execute("""INSERT OR IGNORE INTO users 
             (username, password_hash, company_name, phone, plan_name, plan_days, max_employees, start_date, end_date, is_active) 
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
          ("admin", hash_password("Fouad@2027"), "الإدارة العامة (المطور)", "01010169726", "اشتراك دائم", 3650, 9999, "2027-01-01", "2037-01-01", 1))
conn.commit()

PLANS_INFO = {
    "Free Trial (7 Days - Up to 5 Employees) / تجربة مجانية": {"days": 7, "max_emp": 5},
    "Small Business (1,200 EGP/Mo - Up to 5 Employees) / باقة صغيرة": {"days": 30, "max_emp": 5},
    "Medium Business (2,500 EGP/Mo - Up to 15 Employees) / باقة متوسطة": {"days": 30, "max_emp": 15},
    "Enterprise Plan (5,000 EGP/Mo - Unlimited) / باقة كبرى": {"days": 30, "max_emp": 9999},
    "Annual VIP Plan (24,000 EGP/Yr - Unlimited) / باقة سنوية": {"days": 365, "max_emp": 9999}
}

# --- محرك المساعد الذكي ---
# --- محرك المساعد الذكي الموسّع (يجيب على جميع أسئلة العملاء بالتفصيل) ---
def get_smart_bot_reply(question):
    q = question.lower().strip()
    
    # 1. الأسعار والباقات
    if any(w in q for w in ["سعر", "باقة", "باقات", "اشتراك", "فلوس", "كام", "price", "plan", "cost", "تكلفة"]):
        return ("💎 **باقات الاشتراك المتاحة في Telecom Billing Pro:**\n"
                "1. **التجربة المجانية (7 أيام):** `0 ج.م` — تجربة كاملة للنظام حتى 5 موظفين.\n"
                "2. **الباقة الصغيرة:** `1,200 ج.م / شهرياً` — حتى 5 موظفين / خطوط.\n"
                "3. **الباقة المتوسطة (الأكثر طلباً):** `2,500 ج.م / شهرياً` — حتى 15 موظفاً.\n"
                "4. **الباقة الكبرى:** `5,000 ج.م / شهرياً` — عدد مفتوح من الموظفين.\n"
                "5. **الباقة السنوية VIP:** `24,000 ج.م / سنوياً` — عدد مفتوح + توفير 60%.")
                
    # 2. التجربة المجانية
    elif any(w in q for w in ["تجربة", "مجاني", "مجاناً", "جرب", "trial", "free", "اختبار"]):
        return ("🎁 **تفاصيل التجربة المجانية:**\n"
                "نمنحك **7 أيام تجربة مجانية بالكامل (0 ج.م)** تشمل جميع ميزات النظام وحتى 5 موظفين؛ كل ما عليك فعله هو الضغط على تبويب **🏢 تسجيل شركة جديدة** واختيار باقة التجربة المجانية، وسنتواصل معك لتفعيل حسابك فوراً.")

    # 3. طرق الدفع والتفعيل
    elif any(w in q for w in ["دفع", "تحويل", "فودافون", "انستاباي", "pay", "instapay", "تفعيل", "كاش", "بنك"]):
        return ("💳 **طرق الدفع وتفعيل الحساب:**\n"
                "يتم الدفع بسهولة وأمان عبر:\n"
                "• **إنستاباي (InstaPay)** أو **فودافون كاش** على الرقم: `01010169726`\n"
                "بمجرد إرسال صورة التحويل على واتساب لنفس الرقم، يتم تفعيل حسابك فوراً خلال دقائق.")

    # 4. طريقة عمل البرنامج وفائدته للشركة
    elif any(w in q for w in ["يعمل", "بيعمل", "فايدة", "فائدة", "ميزة", "مميزات", "ليه", "what", "how", "benefit", "برنامج"]):
        return ("🚀 **كيف يوفر لك برنامج Telecom Billing Pro آلاف الجنيهات شهرياً؟**\n"
                "• **حساب بالثانية وليس بالدقيقة:** يكشف لك الوقت الفعلي للمكالمات بدقة متناهية.\n"
                "• **كشف هدر الشبكات الأخرى:** يميز تلقائياً بين فودافون وأورنج واتصالات ووي ويحسب معامل الـ 5 أضعاف.\n"
                "• **استبعاد المكالمات غير المجابة (0 ثانية):** يعطيك تقارير حقيقية لإنتاجية كل موظف.\n"
                "• **فواتير ضريبية فورية:** يصدر فاتورة للشركة بالكامل أو لكل موظف منفرداً بضغطة زر.")

    # 5. طريقة استخراج ورفع الملفات (CSV)
    elif any(w in q for w in ["ملف", "csv", "رفع", "اكسيل", "excel", "سجل", "upload", "سنترال", "موبايل", "تصدير"]):
        return ("📂 **طريقة استخراج ورفع سجل المكالمات (CSV):**\n"
                "• **من السنترال (VoIP / Call Center):** ادخل على تقارير المكالمات (CDR) واضغط تصدير بصيغة **CSV**.\n"
                "• **من هواتف المندوبين (أندرويد):** استخدم أي تطبيق مجاني مثل *Call Log Backup & Restore* لتصدير السجل بصيغة **CSV**، وسمِّ كل ملف باسم الموظف (مثلاً: `أحمد.csv`).\n"
                "• يمكنك رفع ملف واحد أو 20 ملفاً دفعة واحدة من زر `Browse files`.")

    # 6. دليل الخطوط وتعدد الشبكات
    elif any(w in q for w in ["خطوط", "دليل", "رقم", "شبكة", "شبكات", "directory", "line", "فودافون", "اورنج", "وي", "اتصالات"]):
        return ("📱 **التعامل مع تعدد الشبكات والخطوط المسجلة باسم الشركة:**\n"
                "إذا كانت خطوط شركتك مسجلة بأرقام فقط ومن شبكات مختلفة، افتح تبويب **📱 دليل الخطوط** داخل حسابك وأضف رقم كل خط واسم الموظف المستلم له مرة واحدة؛ سيتعرف النظام تلقائياً على شبكة كل خط (`010`, `011`, `012`, `015`) ويطبق معامل الخصم الصحيح لكل موظف.")

    # 7. الباقة الموحدة مقابل الباقة الفردية
    elif any(w in q for w in ["موحدة", "مستقلة", "فردية", "مجمعة", "وحدات", "pool", "individual"]):
        return ("⚙️ **الفرق بين الباقة الموحدة والباقة المستقلة:**\n"
                "• **باقة شركات موحدة (Pool):** يخصم استهلاك جميع الموظفين من رصيد باقة واحد كبير مشترك.\n"
                "• **باقة مستقلة لكل موظف:** يخصص النظام لكل موظف رصيد باقة منفصل، ويحسب لكل موظف استهلاكه وتكلفة زيادته بشكل مستقل في نفس الجدول.")

    # 8. الأمان والخصوصية
    elif any(w in q for w in ["امان", "أمان", "خصوصية", "تسريب", "بيانات", "ارقام", "أرقام", "security", "privacy", "سرية"]):
        return ("🔒 **الخصوصية وحماية بيانات شركتك:**\n"
                "• النظام يعالج ملفات سجل المكالمات لحظياً في الذاكرة المؤقتة **ولا يقوم بتخزين أرقام عملائك على السيرفر إطلاقاً**.\n"
                "• بيانات وفواتير كل شركة معزولة تماماً ومحمية بتشفير `SHA-256` لكلمات المرور.")

    # 9. الفواتير والضرائب
    elif any(w in q for w in ["فاتورة", "فواتير", "ضريبة", "ضرائب", "طباعة", "pdf", "invoice", "tax", "vat"]):
        return ("🧾 **الفواتير الرسمية والضرائب:**\n"
                "من تبويب **🧾 الفاتورة الرسمية** يمكنك اختيار إصدار فاتورة **للشركة بالكامل** أو **لموظف محدد**، مع حساب ضريبة القيمة المضافة تلقائياً (14% أو أي نسبة تحددها)، ويمكنك حفظها في أرشيفك أو طباعتها (`Ctrl + P`).")

    # 10. استعادة كلمة المرور والدعم الفني
    elif any(w in q for w in ["باسورد", "كلمة", "نسيت", "password", "forgot", "دخول", "دعم", "تواصل", "مشكلة"]):
        return ("🛠️ **الدعم الفني واستعادة كلمة المرور:**\n"
                "• لتغيير كلمة المرور وأنت داخل حسابك: افتح قائمة **Change Password** من القائمة الجانبية.\n"
                "• في حال نسيان كلمة المرور أو طلب ترقية الباقة: تواصل معنا مباشرة عبر **واتساب (`01010169726`)** وسنقوم بمساعدتك فوراً.")

    # 11. الرد الافتراضي التوجيهي
    else:
        return ("🤖 أهلاً بك في المساعد الذكي لـ **Telecom Billing Pro**!\n"
                "يسعدني إجابتك عن أي سؤال حول:\n"
                "• **الباقات والأسعار والتجربة المجانية**\n"
                "• **طريقة استخراج ورفع ملفات المكالمات (CSV)**\n"
                "• **ربط خطوط الشركة وتعدد الشبكات**\n"
                "• **الفواتير الضريبية وأمان البيانات**\n\n"
                "اكتب سؤالك بكلمات بسيطة، أو تواصل معنا مباشرة عبر واتساب: `01010169726`.")

def render_footer():
    st.markdown(f"""
    <div class="custom-footer">
        <p style="margin: 0;">{T['footer_rights']}</p>
        <p style="margin: 4px 0 0 0;">{T['footer_dev']}</p>
    </div>
    """, unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.company_name = ""
    st.session_state.end_date = ""
    st.session_state.plan_name = ""
    st.session_state.max_employees = 5

if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {"role": "assistant", "content": "مرحباً بك! 🤖 أنا المساعد الذكي. اسألني أي سؤال حول الباقات أو طريقة الاستخدام."}
    ]

# --- 4. أيقونة المساعد الذكي العائمة ---
with st.popover("🤖"):
    st.markdown("### 🤖 المساعد الذكي الفوري")
    chat_box = st.container(height=260)
    with chat_box:
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
    
    pop_q = st.text_input("اكتب سؤالك هنا...", key="float_bot_input", placeholder="مثال: ما هي الأسعار؟")
    if st.button("إرسال 🚀", key="float_bot_btn", use_container_width=True, type="primary"):
        if pop_q:
            st.session_state.chat_history.append({"role": "user", "content": pop_q})
            st.session_state.chat_history.append({"role": "assistant", "content": get_smart_bot_reply(pop_q)})
            st.rerun()

# --- 5. بوابة الدخول بنظام شريط التنقل العلوي (Navbar) ---
if not st.session_state.logged_in:
    if "show_pricing_page" not in st.session_state:
        st.session_state.show_pricing_page = False

    nav1, nav2, nav3, nav4 = st.columns([3, 1.3, 1.3, 1.2])
    with nav1:
        st.markdown("<h3 style='color:#0d6efd; margin:0;'>🌐 Telecom Billing Pro</h3>", unsafe_allow_html=True)
    with nav2:
        if st.button("🔑 تسجيل الدخول / التسجيل", use_container_width=True, type="secondary" if st.session_state.show_pricing_page else "primary"):
            st.session_state.show_pricing_page = False
            st.rerun()
    with nav3:
        if st.button("💎 الباقات والتسعير", use_container_width=True, type="primary" if st.session_state.show_pricing_page else "secondary"):
            st.session_state.show_pricing_page = True
            st.rerun()
    with nav4:
        st.link_button("💬 واتساب", "https://wa.me", use_container_width=True)

    st.divider()

    if st.session_state.show_pricing_page:
        st.markdown("<h2 style='text-align: center; color: #0d6efd;'>💎 اختر الباقة المناسبة لحجم شركتك</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #6c757d; margin-bottom: 20px;'>ابدأ بتجربة مجانية 7 أيام بدون أي التزام، أو اختر باقتك الشهرية أو السنوية.</p>", unsafe_allow_html=True)

        st.markdown("""
        <div class="trial-banner">
            <h4>🎁 تجربة مجانية لمدة 7 أيام (0 ج.م) — حتى 5 موظفين!</h4>
            <p style="font-size: 0.92em; margin-top: 4px;">سجّل شركتك الآن وجرّب النظام بالكامل على ملفاتك الحقيقية قبل دفع أي اشتراك.</p>
        </div>
        """, unsafe_allow_html=True)

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown("""
            <div class="saas-card">
                <h4 style="color:#0d6efd !important;">🥉 الباقة الصغيرة</h4>
                <div class="price-tag">1,200 <small style="font-size:0.45em; color:#555 !important;">ج.م / شهرياً</small></div>
                <p style="font-size:0.85em; color:#666 !important;">مناسبة للشركات الناشئة</p>
                <div class="feature-list">
                    ✅ حتى <b>5 موظفين / خطوط</b><br>
                    ✅ حساب المكالمات بالثانية<br>
                    ✅ دعم جميع الشبكات المصرية<br>
                    ✅ دليل ربط الخطوط بالموظفين<br>
                    ✅ إصدار فواتير ضريبية PDF
                </div>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            st.markdown("""
            <div class="saas-card-featured">
                <span style="background:#0d6efd; color:#ffffff !important; padding:3px 12px; border-radius:20px; font-size:0.78em; font-weight:bold;">⭐ الأكثر طلباً</span>
                <h4 style="color:#0d6efd !important; margin-top:8px;">🥈 الباقة المتوسطة</h4>
                <div class="price-tag">2,500 <small style="font-size:0.45em; color:#555 !important;">ج.م / شهرياً</small></div>
                <p style="font-size:0.85em; color:#666 !important;">مثالية لمكاتب العقارات والسياحة</p>
                <div class="feature-list">
                    ✅ حتى <b>15 موظف / خط</b><br>
                    ✅ رفع ملفات متعددة دفعة واحدة<br>
                    ✅ باقات مجمعة وفردية للموظفين<br>
                    ✅ تقارير أداء ومقارنة الموظفين<br>
                    ✅ دعم فني مباشر عبر واتساب
                </div>
            </div>
            """, unsafe_allow_html=True)
        with c3:
            st.markdown("""
            <div class="saas-card">
                <h4 style="color:#0d6efd !important;">🥇 الباقة الكبرى</h4>
                <div class="price-tag">5,000 <small style="font-size:0.45em; color:#555 !important;">ج.م / شهرياً</small></div>
                <p style="font-size:0.85em; color:#666 !important;">لمراكز الكول سنتر والشركات الكبرى</p>
                <div class="feature-list">
                    ✅ <b>عدد مفتوح</b> من الموظفين<br>
                    ✅ أرشيف غير محدود للفواتير<br>
                    ✅ تخصيص كامل لمعاملات الشبكات<br>
                    ✅ فواتير مستقلة لكل موظف<br>
                    ✅ أولوية قصوى في الدعم الفني
                </div>
            </div>
            """, unsafe_allow_html=True)
        with c4:
            st.markdown("""
            <div class="saas-card" style="border-top: 5px solid #ffc107;">
                <span style="background:#ffc107; color:#1a1a1a !important; padding:3px 12px; border-radius:20px; font-size:0.78em; font-weight:bold;">👑 وفر 60%</span>
                <h4 style="color:#b58100 !important; margin-top:8px;">💎 الباقة السنوية VIP</h4>
                <div class="price-tag" style="color:#b58100 !important;">24,000 <small style="font-size:0.45em; color:#555 !important;">ج.م / سنوياً</small></div>
                <p style="font-size:0.85em; color:#666 !important;">بدلاً من 60,000 ج.م</p>
                <div class="feature-list">
                    ✅ <b>عدد مفتوح</b> طوال العام<br>
                    ✅ جميع مزايا الباقة الكبرى<br>
                    ✅ استقرار كامل للسعر لمدة سنة<br>
                    ✅ تدريب وتهيئة مجانية للفريق<br>
                    ✅ دعم فني VIP على مدار الساعة
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        b_col1, b_col2, b_col3 = st.columns([1.5, 1, 1.5])
        with b_col2:
            if st.button("🚀 سجّل شركتك واشترك الآن", use_container_width=True, type="primary"):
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
                    submit_btn = st.form_submit_button(T["login_btn"], use_container_width=True, type="primary")
                    
                    if submit_btn:
                        c.execute("SELECT password_hash, company_name, is_active, end_date, plan_name, max_employees FROM users WHERE username = ?", (user_input.strip(),))
                        record = c.fetchone()
                        if record and record[0] == hash_password(pass_input):
                            is_active = record[2]
                            end_date_str = record[3]
                            
                            if is_active == 1 and end_date_str and user_input.strip() != "admin":
                                end_dt = datetime.strptime(end_date_str, "%Y-%m-%d").date()
                                if datetime.now().date() > end_dt:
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
                                if end_date_str:
                                    st.error(f"⛔ انتهت مدة اشتراكك بتاريخ ({end_date_str}). يرجى التواصل مع الإدارة لتجديد الباقة.")
                                else:
                                    st.warning("⏳ حساب شركتك مسجل بنجاح ولكنه بانتظار التفعيل من الإدارة. سنتواصل معك قريباً.")
                        else:
                            st.error("❌ اسم المستخدم أو كلمة المرور غير صحيحة.")

            with auth_tabs[1]:
                with st.form("register_form"):
                    reg_comp = st.text_input(T["comp_name"])
                    reg_phone = st.text_input(T["phone"])
                    reg_plan = st.selectbox(T["choose_plan"], list(PLANS_INFO.keys()))
                    reg_user = st.text_input(T["username"])
                    reg_pass = st.text_input(T["password"], type="password")
                    reg_btn = st.form_submit_button(T["reg_btn"], use_container_width=True)
                    
                    if reg_btn:
                        if reg_comp and reg_phone and reg_user and reg_pass:
                            try:
                                p_data = PLANS_INFO[reg_plan]
                                c.execute("""INSERT INTO users 
                                             (username, password_hash, company_name, phone, plan_name, plan_days, max_employees, is_active) 
                                             VALUES (?, ?, ?, ?, ?, ?, ?, 0)""",
                                          (reg_user.strip(), hash_password(reg_pass), reg_comp.strip(), reg_phone.strip(), reg_plan, p_data["days"], p_data["max_emp"]))
                                conn.commit()
                                st.success(f"🎉 تم تسجيل طلب ({reg_comp}) بنجاح! سنتواصل معك لتفعيل الحساب.")
                            except sqlite3.IntegrityError:
                                st.error("⚠️ اسم المستخدم هذا مستخدم بالفعل، يرجى اختيار اسم آخر.")
                        else:
                            st.warning("يرجى ملء جميع الحقول المطلوبة.")

    render_footer()
    st.stop()

# =====================================================================
# ما يلي يظهر فقط بعد تسجيل الدخول
# =====================================================================

st.sidebar.success(f"{T['welcome']} {st.session_state.company_name}")

if st.session_state.username != "admin" and st.session_state.end_date:
    end_dt = datetime.strptime(st.session_state.end_date, "%Y-%m-%d").date()
    days_left = (end_dt - datetime.now().date()).days
    st.sidebar.info(f"📅 {st.session_state.plan_name}\n\n⏳ {days_left} Days Left ({st.session_state.end_date})")

with st.sidebar.expander("🔑 Change Password / تغيير كلمة المرور"):
    new_own_pass = st.text_input("New Password:", type="password", key="own_pass_input")
    if st.button("Save / حفظ", use_container_width=True):
        if new_own_pass:
            c.execute("UPDATE users SET password_hash = ? WHERE username = ?", (hash_password(new_own_pass), st.session_state.username))
            conn.commit()
            st.success("Updated! / تم التحديث")

if st.sidebar.button(T["logout"], use_container_width=True):
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.company_name = ""
    st.rerun()

st.sidebar.divider()
st.sidebar.header(T["settings"])
company_name = st.sidebar.text_input(T["inv_comp"], value=st.session_state.company_name)

billing_mode = st.sidebar.radio(T["billing_mode"], [T["mode_pool"], T["mode_ind"]])
default_home_network = st.sidebar.selectbox(T["home_net"], ["Vodafone", "Orange", "Etisalat", "WE"])
bundle_label = T["bundle_pool"] if billing_mode == T["mode_pool"] else T["bundle_ind"]
bundle_units = st.sidebar.number_input(bundle_label, min_value=0, value=1000, step=100)

other_net_multiplier = st.sidebar.number_input(T["multiplier"], min_value=1, value=5)
extra_rate_per_min = st.sidebar.number_input(T["extra_rate"], min_value=0.0, value=0.20, step=0.01)
tax_rate = st.sidebar.slider(T["tax"], min_value=0, max_value=30, value=14)
ignore_zero_calls = st.sidebar.checkbox(T["ignore_zero"], value=True)

st.sidebar.divider()
st.sidebar.markdown(f"""
<div style="text-align: center; padding: 10px; background-color: #f1f3f5; border-radius: 8px; color: #1a1a1a !important;">
    <p style="margin-bottom: 8px; font-weight: bold; font-size: 0.9em; color: #1a1a1a !important;">{T['support_title']}</p>
    <a href="https://wa.me" target="_blank" style="background-color: #25D366; color: #ffffff !important; padding: 7px 14px; text-decoration: none; border-radius: 6px; font-size: 0.85em; font-weight: bold; display: inline-block;">
        💬 01010169726
    </a>
</div>
""", unsafe_allow_html=True)

bundle_unit_seconds = bundle_units * 60
extra_rate_per_sec = extra_rate_per_min / 60

def format_phone(phone_number):
    num = str(phone_number).strip().replace("+20", "0").replace("+2", "").replace(" ", "").replace(".0", "")
    if len(num) == 10 and num.startswith(("10", "11", "12", "15")):
        return "0" + num
    return num

def get_network(phone_number):
    num = format_phone(phone_number)
    if num.startswith("010"): return "Vodafone"
    elif num.startswith("011"): return "Etisalat"
    elif num.startswith("012"): return "Orange"
    elif num.startswith("015"): return "WE"
    return "Landline/Other"

def get_company_line_directory(owner_user):
    c.execute("SELECT line_number, employee_name, network FROM employee_lines WHERE owner_username = ?", (owner_user,))
    rows = c.fetchall()
    return {format_phone(r[0]): {"name": r[1], "network": r[2]} for r in rows}

def standardize_columns(df, default_emp_name="Employee"):
    col_map = {}
    for col in df.columns:
        c_lower = str(col).strip().lower()
        if c_lower in ["الرقم", "number", "phone", "phone number", "address", "destination", "called"]:
            col_map[col] = "الرقم"
        elif c_lower in ["المدة_بالثانية", "duration", "duration (sec)", "seconds"]:
            col_map[col] = "المدة_بالثانية"
        elif c_lower in ["الموظف", "employee", "agent", "extension", "caller", "source", "from"]:
            col_map[col] = "الموظف"
        elif c_lower in ["name", "contact", "الاسم"]:
            col_map[col] = "اسم_العميل"
        elif c_lower in ["type", "call type", "النوع"]:
            col_map[col] = "النوع"
    df = df.rename(columns=col_map)
    if "الموظف" not in df.columns:
        df["الموظف"] = default_emp_name
    return df

def generate_sample_csv(num_rows=30):
    employees = ["Ahmed Ali", "Sara Mahmoud", "Karim Hassan", "Mona Tarek"] if not IS_AR else ["أحمد علي", "سارة محمود", "كريم حسن", "منى طارق"]
    prefixes = ["010", "011", "012", "015"]
    data = []
    for _ in range(num_rows):
        emp = random.choice(employees)
        num = random.choice(prefixes) + str(random.randint(10000000, 99999999))
        dur = random.choice([25, 60, 130, 245, 390])
        data.append({"الموظف": emp, "الرقم": num, "المدة_بالثانية": dur})
    return pd.DataFrame(data)

def process_outgoing_billing(df, mode, line_dir):
    if "النوع" in df.columns:
        df = df[df["النوع"].astype(str).str.lower().isin(["outgoing", "2", "صادرة", "صادر"])]

    is_pooled = (mode == T["mode_pool"])
    pooled_remaining = bundle_unit_seconds
    emp_balances = {}
    total_extra_cost = 0.0
    results = []

    for _, row in df.iterrows():
        duration_sec = int(float(row["المدة_بالثانية"]))
        if ignore_zero_calls and duration_sec == 0:
            continue

        raw_emp = str(row.get("الموظف", "Employee")).strip()
        if pd.isna(raw_emp) or raw_emp == "": raw_emp = "Employee"

        formatted_emp_num = format_phone(raw_emp)
        if formatted_emp_num in line_dir:
            emp = line_dir[formatted_emp_num]["name"]
            emp_home_net = line_dir[formatted_emp_num]["network"]
        else:
            emp = raw_emp
            detected_emp_net = get_network(formatted_emp_num)
            emp_home_net = detected_emp_net if detected_emp_net != "Landline/Other" else default_home_network

        client_name = row.get("اسم_العميل", "-")
        if pd.isna(client_name) or str(client_name).strip() == "": client_name = "-"

        number = format_phone(row["الرقم"])
        target_network = get_network(number)

        multiplier = 1 if target_network == emp_home_net else other_net_multiplier
        required_unit_sec = duration_sec * multiplier

        if is_pooled:
            current_rem = pooled_remaining
        else:
            if emp not in emp_balances:
                emp_balances[emp] = bundle_unit_seconds
            current_rem = emp_balances[emp]

        if current_rem >= required_unit_sec:
            current_rem -= required_unit_sec
            consumed_units = round(required_unit_sec / 60, 2)
            extra_sec = 0
            cost = 0.0
        else:
            covered_actual_sec = current_rem / multiplier
            extra_sec = round(duration_sec - covered_actual_sec, 2)
            consumed_units = round(current_rem / 60, 2)
            current_rem = 0
            cost = round(extra_sec * extra_rate_per_sec, 4)
            total_extra_cost += cost

        if is_pooled:
            pooled_remaining = current_rem
        else:
            emp_balances[emp] = current_rem

        results.append({
            "Employee": emp,
            "Line Network": emp_home_net,
            "Client": client_name,
            "Phone": number,
            "Target Network": target_network,
            "Duration (sec)": duration_sec,
            "Units Consumed": consumed_units,
            "Extra Sec": extra_sec,
            "Extra Cost (EGP)": cost,
            "Remaining Units": round(current_rem / 60, 2)
        })

    total_rem_units = round(pooled_remaining / 60, 1) if is_pooled else (round(sum(emp_balances.values()) / 60, 1) if emp_balances else bundle_units)
    return pd.DataFrame(results), total_extra_cost, total_rem_units

# --- 6. واجهة العمل الرئيسية ---
st.title(f"{T['dash_title']} | {st.session_state.company_name}")

with st.expander(T["upload_exp"], expanded=True):
    col_up, col_gen = st.columns([2, 1])
    with col_up:
        uploaded_files = st.file_uploader(T["upload_lbl"], type=["csv"], accept_multiple_files=True)
    with col_gen:
        sample_50 = generate_sample_csv(50).to_csv(index=False).encode("utf-8-sig")
        st.download_button(T["dl_sample"], data=sample_50, file_name="sample_calls.csv", mime="text/csv")

if uploaded_files:
    all_dfs = []
    for file in uploaded_files:
        emp_name_from_file = os.path.splitext(file.name)[0]
        temp_df = pd.read_csv(file)
        temp_df = standardize_columns(temp_df, default_emp_name=emp_name_from_file)
        all_dfs.append(temp_df)
    calls_df = pd.concat(all_dfs, ignore_index=True)
else:
    calls_df = generate_sample_csv(25)

line_directory = get_company_line_directory(st.session_state.username)
report_df, subtotal_cost, remaining_units_final = process_outgoing_billing(calls_df, billing_mode, line_directory)

detected_emp_count = report_df["Employee"].nunique() if not report_df.empty else 0
if st.session_state.username != "admin" and detected_emp_count > st.session_state.max_employees:
    st.error(f"⛔ **تجاوز الحد المسموح في باقتك!** الملف يحتوي على **{detected_emp_count} موظفين**، بينما باقتك تسمح بـ **{st.session_state.max_employees} موظفين** كحد أقصى.")
    render_footer()
    st.stop()

total_sec_sum = int(report_df["Duration (sec)"].sum()) if not report_df.empty else 0
tax_amount = round(subtotal_cost * (tax_rate / 100), 2)
final_total = round(subtotal_cost + tax_amount, 2)

tab_names = [T["t_summary"], T["t_details"], T["t_invoice"], T["t_lines"], T["t_archive"], T["t_guide"]]
if st.session_state.username == "admin":
    tab_names.append(T["t_admin"])

tabs = st.tabs(tab_names)

with tabs[0]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(T["m_sec"], f"{total_sec_sum:,}")
    c2.metric(T["m_rem"], f"{remaining_units_final:,}")
    c3.metric(T["m_extra"], f"{round(subtotal_cost, 2)} EGP")
    c4.metric(T["m_total"], f"{final_total} EGP")

    if not report_df.empty:
        st.subheader(T["emp_perf"])
        emp_summary = report_df.groupby(["Employee", "Line Network"]).agg(
            Calls=("Phone", "count"),
            Total_Sec=("Duration (sec)", "sum"),
            Total_Min=("Duration (sec)", lambda x: round(x.sum()/60, 1)),
            Units_Used=("Units Consumed", "sum"),
            Remaining=("Remaining Units", "last"),
            Extra_Cost=("Extra Cost (EGP)", "sum")
        ).reset_index().sort_values(by="Units_Used", ascending=False)
        st.dataframe(emp_summary, use_container_width=True, hide_index=True)

with tabs[1]:
    if not report_df.empty:
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            emp_list = ["All"] + list(report_df["Employee"].unique())
            selected_emp_filter = st.selectbox("Filter by Employee / تصفية بالموظف:", emp_list)
        with col_f2:
            search_query = st.text_input("🔍 Search Phone / Client:")

        filtered_df = report_df.copy()
        if selected_emp_filter != "All":
            filtered_df = filtered_df[filtered_df["Employee"] == selected_emp_filter]
        if search_query:
            filtered_df = filtered_df[
                filtered_df["Employee"].astype(str).str.contains(search_query, case=False) |
                filtered_df["Client"].astype(str).str.contains(search_query, case=False) |
                filtered_df["Phone"].astype(str).str.contains(search_query)
            ]
        st.dataframe(filtered_df, use_container_width=True, hide_index=True)

with tabs[2]:
    invoice_date = datetime.now().strftime("%Y-%m-%d")
    inv_scope_list = ["Entire Company / الشركة بالكامل"] + (list(report_df["Employee"].unique()) if not report_df.empty else [])
    selected_invoice_target = st.selectbox("Invoice Scope / نطاق الفاتورة:", inv_scope_list)

    if selected_invoice_target == "Entire Company / الشركة بالكامل" or report_df.empty:
        inv_df = report_df
        inv_title = company_name
        inv_emp_count = f"{detected_emp_count} Employees"
    else:
        inv_df = report_df[report_df["Employee"] == selected_invoice_target]
        inv_title = f"{company_name} — {selected_invoice_target}"
        inv_emp_count = f"1 Employee ({selected_invoice_target})"

    inv_sec = int(inv_df["Duration (sec)"].sum()) if not inv_df.empty else 0
    inv_sub = round(inv_df["Extra Cost (EGP)"].sum(), 2) if not inv_df.empty else 0.0
    inv_tax = round(inv_sub * (tax_rate / 100), 2)
    inv_final = round(inv_sub + inv_tax, 2)
    inv_rem = round(inv_df["Remaining Units"].iloc[-1], 1) if not inv_df.empty else bundle_units

    st.markdown(f"""
    <div style="border: 2px solid #dee2e6; border-radius: 12px; padding: 25px; background-color: #ffffff !important; color: #1a1a1a !important;">
        <h3 style="color: #0d6efd !important;">Telecom Billing Invoice — {inv_title}</h3>
        <p style="color: #1a1a1a !important;"><strong>Date:</strong> {invoice_date} | <strong>Mode:</strong> {billing_mode}</p>
        <hr>
        <p style="color: #1a1a1a !important;">Scope: <strong>{inv_emp_count}</strong></p>
        <p style="color: #1a1a1a !important;">Total Billable Seconds: <strong>{inv_sec:,} sec</strong> ({round(inv_sec/60, 1)} min)</p>
        <p style="color: #1a1a1a !important;">Remaining Bundle Units: <strong>{inv_rem:,} units</strong></p>
        <p style="color: #1a1a1a !important;">Extra Cost (Out-of-Bundle): <strong>{inv_sub} EGP</strong></p>
        <p style="color: #1a1a1a !important;">VAT Tax ({tax_rate}%): <strong>{inv_tax} EGP</strong></p>
        <h4 style="color: #0d6efd !important;">Total Due: {inv_final} EGP</h4>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    if st.button(T["save_inv"], type="primary"):
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO invoices (owner_username, company_name, date, total_seconds, extra_cost, tax_amount, final_total) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (st.session_state.username, inv_title, now_str, inv_sec, inv_sub, inv_tax, inv_final))
        conn.commit()
        st.success("Saved! / تم الحفظ بنجاح")

with tabs[3]:
    st.subheader(T["t_lines"])
    with st.form("add_line_form"):
        l_col1, l_col2, l_col3 = st.columns([2, 2, 1])
        with l_col1:
            new_line_num = st.text_input("Line Number / رقم الخط:")
        with l_col2:
            new_line_emp = st.text_input("Employee Name / اسم الموظف:")
        with l_col3:
            st.write("")
            st.write("")
            add_line_btn = st.form_submit_button("Add ➕", use_container_width=True)
            
        if add_line_btn and new_line_num and new_line_emp:
            f_num = format_phone(new_line_num)
            det_net = get_network(f_num)
            c.execute("INSERT INTO employee_lines (owner_username, line_number, employee_name, network) VALUES (?, ?, ?, ?)",
                      (st.session_state.username, f_num, new_line_emp.strip(), det_net))
            conn.commit()
            st.success(f"Added {f_num} ({det_net}) -> {new_line_emp}")
            st.rerun()

    lines_df = pd.read_sql_query("SELECT id AS 'ID', line_number AS 'Line Number', employee_name AS 'Employee', network AS 'Network' FROM employee_lines WHERE owner_username = ?", conn, params=(st.session_state.username,))
    if not lines_df.empty:
        st.dataframe(lines_df, use_container_width=True, hide_index=True)

with tabs[4]:
    st.subheader(T["t_archive"])
    query = "SELECT id AS 'ID', company_name AS 'Company / Scope', date AS 'Date', total_seconds AS 'Seconds', final_total AS 'Total (EGP)' FROM invoices WHERE owner_username = ? ORDER BY id DESC"
    saved_invoices = pd.read_sql_query(query, conn, params=(st.session_state.username,))
    if saved_invoices.empty:
        st.info("No saved invoices yet.")
    else:
        st.dataframe(saved_invoices, use_container_width=True, hide_index=True)

with tabs[5]:
    st.subheader("📖 الدليل الشامل لاستخدام النظام باحترافية")
    st.markdown("""
    <div class="guide-box">
        <h4>1️⃣ المرحلة الأولى: تهيئة دليل خطوط الموظفين</h4>
        <p>• إذا كانت شركتك تمتلك خطوط بيزنس مسجلة باسم الشركة (أرقام فقط بدون أسماء) ومن شبكات مختلفة، انتقل إلى تبويب <b>📱 دليل الخطوط</b>.<br>
        • أدخل رقم كل خط واسم الموظف المستلم له مرة واحدة فقط؛ سيقوم النظام بالتعرف على شبكة كل خط تلقائياً وحساب معامل الشبكات الأخرى بدقة لكل موظف على حدة.</p>
    </div>
    <div class="guide-box">
        <h4>2️⃣ المرحلة الثانية: استخراج ملفات سجل المكالمات (CSV)</h4>
        <p>• <b>في حالة السنترال (VoIP / Call Center):</b> صدّر تقرير المكالمات (CDR) بصيغة <b>CSV</b>.<br>
        • <b>في حالة هواتف الأندرويد للمندوبين:</b> حمّل تطبيق <i>Call Log Backup & Restore</i> وصدّر المكالمات بصيغة <b>CSV</b>، ثم غيّر اسم الملف ليصبح باسم الموظف (مثلاً: <code>أحمد_علي.csv</code>).</p>
    </div>
    <div class="guide-box">
        <h4>3️⃣ المرحلة الثالثة: ضبط إعدادات الباقة والتسعير من القائمة الجانبية</h4>
        <p>• اختر <b>نظام حساب الباقات:</b> (باقة شركات موحدة تضم كل الموظفين معاً، أو باقة مستقلة لكل موظف على حدة).<br>
        • أدخل رصيد الوحدات، ومعامل الشبكات الأخرى (الافتراضي 5 وحدات للدقيقة)، وسعر الدقيقة الإضافية خارج الباقة، ونسبة الضريبة (14%).</p>
    </div>
    <div class="guide-box">
        <h4>4️⃣ المرحلة الرابعة: رفع الملفات وتحليل النتائج وإصدار الفواتير</h4>
        <p>• اضغط على <b>Browse files</b> في أعلى الصفحة، ويمكنك تحديد 10 أو 20 ملفاً معاً ورفعها بضغطة واحدة.<br>
        • من تبويب <b>🧾 الفاتورة الرسمية</b> يمكنك إصدار فاتورة للشركة بالكامل أو اختيار موظف محدد لإصدار فاتورته الخاصة وطباعتها (<code>Ctrl + P</code>).</p>
    </div>
    """, unsafe_allow_html=True)

if st.session_state.username == "admin":
    with tabs[6]:
        st.subheader(T["t_admin"])
        all_users = pd.read_sql_query("""
            SELECT username AS 'Username', company_name AS 'Company', phone AS 'Phone', 
                   plan_name AS 'Plan', max_employees AS 'Max Emp', end_date AS 'Expiry', is_active AS 'Active' 
            FROM users WHERE username != 'admin'
        """, conn)
        st.dataframe(all_users, use_container_width=True, hide_index=True)
        
        if not all_users.empty:
            st.divider()
            col_act1, col_act2 = st.columns(2)
            with col_act1:
                target_user = st.selectbox("Select User:", all_users["Username"].tolist())
                c_sub1, c_sub2 = st.columns(2)
                with c_sub1:
                    custom_days = st.selectbox("Days:", [7, 30, 90, 365], index=1)
                with c_sub2:
                    custom_max_emp = st.selectbox("Max Employees:", [5, 15, 50, 9999])
            with col_act2:
                st.write("Actions:")
                b1, b2, b3 = st.columns(3)
                with b1:
                    if st.button("✅ Activate", use_container_width=True, type="primary"):
                        today = datetime.now().date()
                        expiry = today + timedelta(days=custom_days)
                        c.execute("UPDATE users SET is_active = 1, start_date = ?, end_date = ?, max_employees = ? WHERE username = ?",
                                  (today.strftime("%Y-%m-%d"), expiry.strftime("%Y-%m-%d"), custom_max_emp, target_user))
                        conn.commit()
                        st.rerun()
                with b2:
                    if st.button("⛔ Suspend", use_container_width=True):
                        c.execute("UPDATE users SET is_active = 0 WHERE username = ?", (target_user,))
                        conn.commit()
                        st.rerun()
                with b3:
                    if st.button("🗑️ Delete", use_container_width=True):
                        c.execute("DELETE FROM users WHERE username = ?", (target_user,))
                        c.execute("DELETE FROM invoices WHERE owner_username = ?", (target_user,))
                        c.execute("DELETE FROM employee_lines WHERE owner_username = ?", (target_user,))
                        conn.commit()
                        st.rerun()

            st.divider()
            col_rst1, col_rst2 = st.columns([2, 1])
            with col_rst1:
                new_reset_pass = st.text_input(f"Reset Password for ({target_user}):", type="password")
            with col_rst2:
                st.write("")
                st.write("")
                if st.button("Update Password 🔄", use_container_width=True):
                    if new_reset_pass:
                        c.execute("UPDATE users SET password_hash = ? WHERE username = ?", (hash_password(new_reset_pass), target_user))
                        conn.commit()
                        st.success("Password updated!")

render_footer()
