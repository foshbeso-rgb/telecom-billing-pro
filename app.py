import streamlit as st
import pandas as pd
import sqlite3
import random
import hashlib
import os
from datetime import datetime, timedelta

# إعداد الصفحة
st.set_page_config(page_title="Telecom Billing Pro | نظام محاسبة المكالمات", page_icon="🔒", layout="wide")

# --- 1. تنسيقات CSS الاحترافية (RTL + بطاقات الأسعار + إخفاء شريط GitHub) ---
st.markdown("""
<style>
    [data-testid="stToolbar"] { visibility: hidden; }
    footer { visibility: hidden; }
    .stApp, .main, [data-testid="stSidebar"] {
        direction: rtl;
        text-align: right;
    }
    [data-testid="stMetric"] {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
        border-right: 5px solid #0d6efd;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.04);
    }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        background-color: #f1f3f5;
        border-radius: 8px 8px 0 0;
        padding: 10px 16px;
        font-weight: bold;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0d6efd !important;
        color: white !important;
    }
    .pricing-card {
        border: 1px solid #dee2e6;
        border-radius: 12px;
        padding: 18px;
        background-color: #ffffff;
        box-shadow: 0 4px 10px rgba(0,0,0,0.05);
        height: 100%;
    }
    .pricing-card-pro {
        border: 2px solid #0d6efd;
        border-radius: 12px;
        padding: 18px;
        background-color: #f8fbff;
        box-shadow: 0 6px 15px rgba(13,110,253,0.12);
        height: 100%;
    }
    .custom-footer {
        text-align: center;
        margin-top: 40px;
        padding: 15px;
        border-top: 1px solid #e9ecef;
        color: #6c757d;
        font-size: 0.9em;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. إعداد قاعدة البيانات المؤمنة ---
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

# حساب المدير الافتراضي: admin / Fouad@2027
c.execute("""INSERT OR IGNORE INTO users 
             (username, password_hash, company_name, phone, plan_name, plan_days, max_employees, start_date, end_date, is_active) 
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
          ("admin", hash_password("Fouad@2027"), "الإدارة العامة (المطور)", "01010169726", "اشتراك دائم", 3650, 9999, "2027-01-01", "2037-01-01", 1))
conn.commit()

PLANS_INFO = {
    "تجربة مجانية (7 أيام - حتى 5 موظفين)": {"days": 7, "max_emp": 5},
    "باقة الشركات الصغيرة - حتى 5 موظفين (1,200 ج.م / شهرياً)": {"days": 30, "max_emp": 5},
    "باقة الشركات المتوسطة - حتى 15 موظف (2,500 ج.م / شهرياً)": {"days": 30, "max_emp": 15},
    "باقة الشركات الكبرى - مفتوح (5,000 ج.م / شهرياً)": {"days": 30, "max_emp": 9999},
    "الباقة السنوية المتكاملة - مفتوح (24,000 ج.م / سنوياً)": {"days": 365, "max_emp": 9999}
}

def render_footer():
    st.markdown("""
    <div class="custom-footer">
        <p style="margin: 0;">© 2027 <b>Telecom Billing Pro</b> — جميع الحقوق محفوظة.</p>
        <p style="margin: 4px 0 0 0;">تطوير وبرمجة: <b>م. فؤاد عباس (Fouad Abbas)</b> | لتطوير البرمجيات وحلول الأعمال</p>
    </div>
    """, unsafe_allow_html=True)

# --- 3. إدارة الجلسة ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.company_name = ""
    st.session_state.end_date = ""
    st.session_state.plan_name = ""
    st.session_state.max_employees = 5

# --- 4. بوابة الدخول وعرض الباقات الخمس ---
if not st.session_state.logged_in:
    st.markdown("<h2 style='text-align: center; color: #0d6efd;'>🔒 منصة Telecom Billing Pro لمحاسبة مكالمات الشركات</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #6c757d;'>راقب استهلاك خطوط موظفيك بالثانية، امنع هدر الباقات، وأصدر فواتيرك بضغطة زر.</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        auth_tab1, auth_tab2, auth_tab3 = st.tabs(["🔑 تسجيل الدخول", "🏢 تسجيل شركة جديدة", "💎 الباقات والمميزات"])
        
        with auth_tab1:
            with st.form("login_form"):
                user_input = st.text_input("اسم المستخدم (Username):")
                pass_input = st.text_input("كلمة المرور (Password):", type="password")
                submit_btn = st.form_submit_button("دخول للنظام 🔓", use_container_width=True, type="primary")
                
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

        with auth_tab2:
            with st.form("register_form"):
                st.caption("اختر الباقة المناسبة وسجّل بيانات شركتك، وسيتم التواصل معك لتفعيل الحساب فوراً.")
                reg_comp = st.text_input("اسم الشركة / المؤسسة:")
                reg_phone = st.text_input("رقم هاتف التواصل (واتساب / اتصال):")
                reg_plan = st.selectbox("اختر الباقة المطلوبة:", list(PLANS_INFO.keys()))
                reg_user = st.text_input("اختر اسم مستخدم للدخول (حروف إنجليزية بدون مسافات):")
                reg_pass = st.text_input("اختر كلمة مرور قوية:", type="password")
                reg_btn = st.form_submit_button("إرسال طلب الاشتراك ✅", use_container_width=True)
                
                if reg_btn:
                    if reg_comp and reg_phone and reg_user and reg_pass:
                        try:
                            p_data = PLANS_INFO[reg_plan]
                            c.execute("""INSERT INTO users 
                                         (username, password_hash, company_name, phone, plan_name, plan_days, max_employees, is_active) 
                                         VALUES (?, ?, ?, ?, ?, ?, ?, 0)""",
                                      (reg_user.strip(), hash_password(reg_pass), reg_comp.strip(), reg_phone.strip(), reg_plan, p_data["days"], p_data["max_emp"]))
                            conn.commit()
                            st.success(f"🎉 تم تسجيل طلب ({reg_comp}) على ({reg_plan}) بنجاح! سنتواصل معك لتفعيل الحساب.")
                        except sqlite3.IntegrityError:
                            st.error("⚠️ اسم المستخدم هذا مستخدم بالفعل، يرجى اختيار اسم آخر.")
                    else:
                        st.warning("يرجى ملء جميع الحقول المطلوبة.")

        with auth_tab3:
            st.markdown("### اختر الباقة المناسبة لحجم فريقك")
            top1, top2 = st.columns(2)
            with top1:
                st.markdown("""
                <div class="pricing-card" style="border-right: 5px solid #198754;">
                    <h4 style="color:#198754;">🎁 التجربة المجانية (7 أيام)</h4>
                    <h3>0 ج.م <small>/ لمدة أسبوع</small></h3>
                    <p>✅ تجربة كاملة للنظام حتى <b>5 موظفين</b> قبل الاشتراك الفعلي.</p>
                </div>
                """, unsafe_allow_html=True)
            with top2:
                st.markdown("""
                <div class="pricing-card" style="border-right: 5px solid #ffc107; background-color: #fffdf5;">
                    <h4 style="color:#b58100;">👑 الباقة السنوية المتكاملة (وفر 60%)</h4>
                    <h3>24,000 ج.م <small>/ سنوياً (بدلاً من 60,000)</small></h3>
                    <p>✅ <b>عدد مفتوح</b> من الموظفين + جميع المزايا + دعم فني VIP طوال العام.</p>
                </div>
                """, unsafe_allow_html=True)

            st.write("")
            p1, p2, p3 = st.columns(3)
            with p1:
                st.markdown("""
                <div class="pricing-card">
                    <h4 style="color:#0d6efd;">🥉 باقة الشركات الصغيرة</h4>
                    <h3>1,200 ج.م <small>/ شهرياً</small></h3>
                    <hr>
                    <p>✅ حتى <b>5 موظفين / خطوط</b></p>
                    <p>✅ حساب المكالمات بالثانية</p>
                    <p>✅ دعم جميع الشبكات المصرية</p>
                    <p>✅ دليل ربط الخطوط بالموظفين</p>
                    <p>✅ إصدار فواتير ضريبية PDF</p>
                </div>
                """, unsafe_allow_html=True)
            with p2:
                st.markdown("""
                <div class="pricing-card-pro">
                    <span style="background:#0d6efd; color:white; padding:2px 8px; border-radius:5px; font-size:0.8em;">الأكثر طلباً</span>
                    <h4 style="color:#0d6efd; margin-top:5px;">🥈 الباقة المتوسطة</h4>
                    <h3>2,500 ج.م <small>/ شهرياً</small></h3>
                    <hr>
                    <p>✅ حتى <b>15 موظف / خط</b></p>
                    <p>✅ رفع ملفات متعددة دفعة واحدة</p>
                    <p>✅ حساب الباقات المجمعة والفردية</p>
                    <p>✅ تقارير أداء ومقارنة الموظفين</p>
                    <p>✅ دعم فني مباشر عبر واتساب</p>
                </div>
                """, unsafe_allow_html=True)
            with p3:
                st.markdown("""
                <div class="pricing-card">
                    <h4 style="color:#0d6efd;">🥇 باقة الشركات الكبرى</h4>
                    <h3>5,000 ج.م <small>/ شهرياً</small></h3>
                    <hr>
                    <p>✅ <b>عدد مفتوح</b> من الموظفين</p>
                    <p>✅ مثالية لمراكز الكول سنتر</p>
                    <p>✅ أرشيف غير محدود للفواتير</p>
                    <p>✅ تخصيص كامل لمعاملات الشبكات</p>
                    <p>✅ أولوية قصوى في الدعم الفني</p>
                </div>
                """, unsafe_allow_html=True)

        # قسم التواصل المباشر في بوابة الدخول
        st.markdown("""
        <div style="text-align: center; margin-top: 30px; padding: 20px; border: 1px solid #dee2e6; background-color: #f8f9fa; border-radius: 12px;">
            <h4 style="color: #212529; margin-bottom: 8px;">📞 هل لديك استفسار أو ترغب في تفعيل اشتراك شركتك؟</h4>
            <p style="color: #6c757d; margin-bottom: 15px;">تواصل معنا مباشرة وسيتم الرد عليك وتفعيل حسابك فوراً</p>
            <a href="https://wa.me" target="_blank" style="background-color: #25D366; color: white; padding: 10px 20px; text-decoration: none; border-radius: 8px; font-weight: bold; margin: 5px; display: inline-block;">
                💬 واتساب: 01010169726
            </a>
            <a href="mailto:foshbeso@gmail.com" style="background-color: #0d6efd; color: white; padding: 10px 20px; text-decoration: none; border-radius: 8px; font-weight: bold; margin: 5px; display: inline-block;">
                ✉️ foshbeso@gmail.com
            </a>
        </div>
        """, unsafe_allow_html=True)

    render_footer()
    st.stop()

# =====================================================================
# ما يلي يظهر فقط بعد تسجيل الدخول بحساب مفعّل
# =====================================================================

st.sidebar.success(f"مرحباً، {st.session_state.company_name}")

if st.session_state.username != "admin" and st.session_state.end_date:
    end_dt = datetime.strptime(st.session_state.end_date, "%Y-%m-%d").date()
    days_left = (end_dt - datetime.now().date()).days
    max_emp_text = "مفتوح" if st.session_state.max_employees >= 9000 else f"{st.session_state.max_employees} موظفين"
    st.sidebar.info(f"📅 الباقة: {st.session_state.plan_name}\n\n👥 الحد المسموح: **{max_emp_text}**\n\n⏳ متبقي: **{days_left} يوم**")

with st.sidebar.expander("📖 دليل الاستخدام السريع"):
    st.markdown("""
    **1. ربط أرقام خطوط الشركة:**
    * افتح تبويب **دليل خطوط الموظفين** وسجّل رقم كل خط بيزنس مع اسم الموظف، وسيتعرف النظام على شبكة خطه تلقائياً.

    **2. تجهيز ورفع الملفات (CSV):**
    * ارفع ملف السنترال الموحد أو ملفات هواتف الموظفين دفعة واحدة.
    * يلتزم النظام بالحد الأقصى لعدد الموظفين المسموح في باقتك.
    """)

with st.sidebar.expander("🔑 تغيير كلمة المرور الخاصة بك"):
    new_own_pass = st.text_input("كلمة المرور الجديدة:", type="password", key="own_pass_input")
    if st.button("حفظ كلمة المرور", use_container_width=True):
        if new_own_pass:
            c.execute("UPDATE users SET password_hash = ? WHERE username = ?", (hash_password(new_own_pass), st.session_state.username))
            conn.commit()
            st.success("تم تحديث كلمة مرورك بنجاح!")

if st.sidebar.button("🚪 تسجيل الخروج", use_container_width=True):
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.company_name = ""
    st.rerun()

st.sidebar.divider()
st.sidebar.header("⚙️ إعدادات التعاقد والباقة")
company_name = st.sidebar.text_input("اسم الشركة في الفاتورة:", value=st.session_state.company_name)

billing_mode = st.sidebar.radio(
    "نظام حساب الباقات في شركتك:",
    ["باقة شركات موحدة (مجمّعة لكل الموظفين)", "باقة مستقلة لكل موظف (باقة باقة)"]
)

default_home_network = st.sidebar.selectbox("الشبكة الافتراضية (للخطوط غير المسجلة بالدليل):", ["Vodafone", "Orange", "Etisalat", "WE"])
bundle_label = "رصيد الباقة الإجمالي للشركة (وحدات):" if "موحدة" in billing_mode else "رصيد باقة الموظف الواحد (وحدات):"
bundle_units = st.sidebar.number_input(bundle_label, min_value=0, value=1000, step=100)

other_net_multiplier = st.sidebar.number_input("معامل الشبكات الأخرى (وحدة/دقيقة):", min_value=1, value=5)
extra_rate_per_min = st.sidebar.number_input("سعر الدقيقة خارج الباقة (ج.م):", min_value=0.0, value=0.20, step=0.01)
tax_rate = st.sidebar.slider("ضريبة القيمة المضافة (%):", min_value=0, max_value=30, value=14)
ignore_zero_calls = st.sidebar.checkbox("استبعاد المكالمات غير المجابة (0 ثانية)", value=True)

# صندوق الدعم الفني في القائمة الجانبية
st.sidebar.divider()
st.sidebar.markdown("""
<div style="text-align: center; padding: 10px; background-color: #f1f3f5; border-radius: 8px;">
    <p style="margin-bottom: 8px; font-weight: bold; font-size: 0.9em;">🛠️ الدعم الفني وتجديد الاشتراك</p>
    <a href="https://wa.me" target="_blank" style="background-color: #25D366; color: white; padding: 7px 14px; text-decoration: none; border-radius: 6px; font-size: 0.85em; font-weight: bold; display: inline-block;">
        💬 واتساب: 01010169726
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
    return "أرضي / أخرى"

def get_company_line_directory(owner_user):
    c.execute("SELECT line_number, employee_name, network FROM employee_lines WHERE owner_username = ?", (owner_user,))
    rows = c.fetchall()
    directory = {}
    for line_num, emp_name, net in rows:
        directory[format_phone(line_num)] = {"name": emp_name, "network": net}
    return directory

def standardize_columns(df, default_emp_name="موظف"):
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
    employees = ["أحمد علي", "سارة محمود", "كريم حسن", "منى طارق"]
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

    is_pooled = "موحدة" in mode
    pooled_remaining = bundle_unit_seconds
    emp_balances = {}
    
    total_extra_cost = 0.0
    results = []

    for _, row in df.iterrows():
        duration_sec = int(float(row["المدة_بالثانية"]))
        if ignore_zero_calls and duration_sec == 0:
            continue

        raw_emp = str(row.get("الموظف", "موظف")).strip()
        if pd.isna(raw_emp) or raw_emp == "": raw_emp = "موظف"

        formatted_emp_num = format_phone(raw_emp)
        if formatted_emp_num in line_dir:
            emp = line_dir[formatted_emp_num]["name"]
            emp_home_net = line_dir[formatted_emp_num]["network"]
        else:
            emp = raw_emp
            detected_emp_net = get_network(formatted_emp_num)
            emp_home_net = detected_emp_net if detected_emp_net != "أرضي / أخرى" else default_home_network

        client_name = row.get("اسم_العميل", "غير مسجل")
        if pd.isna(client_name) or str(client_name).strip() == "": client_name = "غير مسجل"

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
            "الموظف": emp,
            "شبكة خط الموظف": emp_home_net,
            "العميل المطلوب": client_name,
            "رقم الهاتف": number,
            "شبكة العميل": target_network,
            "المدة (ثانية)": duration_sec,
            "الوحدات المستهلكة": consumed_units,
            "ثواني خارج الباقة": extra_sec,
            "التكلفة الإضافية (ج.م)": cost,
            "المتبقي بالباقة": round(current_rem / 60, 2)
        })

    if is_pooled:
        total_rem_units = round(pooled_remaining / 60, 1)
    else:
        total_rem_units = round(sum(emp_balances.values()) / 60, 1) if emp_balances else bundle_units

    return pd.DataFrame(results), total_extra_cost, total_rem_units

# --- 5. واجهة العمل الرئيسية ---
st.title(f"📊 لوحة مراقبة استهلاك الموظفين | {st.session_state.company_name}")

with st.expander("📂 اضغط هنا لرفع ملفات سجل المكالمات (ملف واحد أو عدة ملفات للموظفين)", expanded=True):
    col_up, col_gen = st.columns([2, 1])
    with col_up:
        uploaded_files = st.file_uploader("اختر ملف أو أكثر بصيغة CSV:", type=["csv"], accept_multiple_files=True)
    with col_gen:
        st.write("تحميل ملف اختبار شامل:")
        sample_50 = generate_sample_csv(50).to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇️ تحميل نموذج 50 مكالمة", data=sample_50, file_name="sample_calls.csv", mime="text/csv")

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

detected_emp_count = report_df["الموظف"].nunique() if not report_df.empty else 0
if st.session_state.username != "admin" and detected_emp_count > st.session_state.max_employees:
    st.error(f"⛔ **تجاوز الحد المسموح في باقتك!**\n\nالملفات المرفوعة تحتوي على **{detected_emp_count} موظفين**، بينما باقتك الحالية ({st.session_state.plan_name}) تسمح بـ **{st.session_state.max_employees} موظفين** كحد أقصى.\n\nيرجى تقليل عدد الملفات/الموظفين أو التواصل مع الإدارة لترقية باقتك.")
    render_footer()
    st.stop()

total_sec_sum = int(report_df["المدة (ثانية)"].sum()) if not report_df.empty else 0
tax_amount = round(subtotal_cost * (tax_rate / 100), 2)
final_total = round(subtotal_cost + tax_amount, 2)

tab_names = [
    "📊 استهلاك الموظفين والملخص", 
    "📋 السجل التفصيلي والبحث", 
    "🧾 الفاتورة الرسمية", 
    "📱 دليل خطوط الموظفين",
    "🗄️ أرشيف فواتيرك"
]
if st.session_state.username == "admin":
    tab_names.append("👑 إدارة الاشتراكات (Admin)")

tabs = st.tabs(tab_names)

with tabs[0]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("إجمالي الثواني", f"{total_sec_sum:,} ث")
    c2.metric("إجمالي المتبقي بالباقات", f"{remaining_units_final:,} و.")
    c3.metric("التكلفة الإضافية", f"{round(subtotal_cost, 2)} ج.م")
    c4.metric("الإجمالي بالضريبة", f"{final_total} ج.م")

    if not report_df.empty:
        st.subheader("👥 تقرير أداء واستهلاك كل موظف")
        emp_summary = report_df.groupby(["الموظف", "شبكة خط الموظف"]).agg(
            عدد_المكالمات=("رقم الهاتف", "count"),
            إجمالي_الثواني=("المدة (ثانية)", "sum"),
            إجمالي_الدقائق=("المدة (ثانية)", lambda x: round(x.sum()/60, 1)),
            الوحدات_المستهلكة=("الوحدات المستهلكة", "sum"),
            المتبقي_في_الباقة=("المتبقي بالباقة", "last"),
            التكلفة_الإضافية=("التكلفة الإضافية (ج.م)", "sum")
        ).reset_index().sort_values(by="الوحدات_المستهلكة", ascending=False)
        st.dataframe(emp_summary, use_container_width=True, hide_index=True)

with tabs[1]:
    if not report_df.empty:
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            emp_list = ["الكل"] + list(report_df["الموظف"].unique())
            selected_emp_filter = st.selectbox("اختر الموظف لعرض مكالماته:", emp_list)
        with col_f2:
            search_query = st.text_input("🔍 أو ابحث برقم الهاتف / اسم العميل (اضغط Enter):")

        filtered_df = report_df.copy()
        if selected_emp_filter != "الكل":
            filtered_df = filtered_df[filtered_df["الموظف"] == selected_emp_filter]
        if search_query:
            filtered_df = filtered_df[
                filtered_df["الموظف"].astype(str).str.contains(search_query, case=False) |
                filtered_df["العميل المطلوب"].astype(str).str.contains(search_query, case=False) |
                filtered_df["رقم الهاتف"].astype(str).str.contains(search_query)
            ]
        st.dataframe(filtered_df, use_container_width=True, hide_index=True)

with tabs[2]:
    invoice_date = datetime.now().strftime("%Y-%m-%d")
    inv_scope_list = ["الشركة بالكامل (جميع الموظفين)"] + (list(report_df["الموظف"].unique()) if not report_df.empty else [])
    selected_invoice_target = st.selectbox("اختر الجهة المراد إصدار الفاتورة لها:", inv_scope_list)

    if selected_invoice_target == "الشركة بالكامل (جميع الموظفين)" or report_df.empty:
        inv_df = report_df
        inv_title = company_name
        inv_emp_count = f"{detected_emp_count} موظف"
    else:
        inv_df = report_df[report_df["الموظف"] == selected_invoice_target]
        inv_title = f"{company_name} — الموظف: {selected_invoice_target}"
        inv_emp_count = f"موظف واحد ({selected_invoice_target})"

    inv_sec = int(inv_df["المدة (ثانية)"].sum()) if not inv_df.empty else 0
    inv_sub = round(inv_df["التكلفة الإضافية (ج.م)"].sum(), 2) if not inv_df.empty else 0.0
    inv_tax = round(inv_sub * (tax_rate / 100), 2)
    inv_final = round(inv_sub + inv_tax, 2)
    inv_rem = round(inv_df["المتبقي بالباقة"].iloc[-1], 1) if not inv_df.empty else bundle_units

    st.markdown(f"""
    <div style="border: 2px solid #dee2e6; border-radius: 12px; padding: 25px; background-color: #ffffff; color: #212529;">
        <h3 style="color: #0d6efd;">فاتورة استهلاك اتصالات — {inv_title}</h3>
        <p><strong>التاريخ:</strong> {invoice_date} | <strong>نظام الباقة:</strong> {billing_mode}</p>
        <hr>
        <p>نطاق الفاتورة: <strong>{inv_emp_count}</strong></p>
        <p>إجمالي الثواني المحتسبة: <strong>{inv_sec:,} ثانية</strong> ({round(inv_sec/60, 1)} دقيقة)</p>
        <p>المتبقي في الباقة: <strong>{inv_rem:,} وحدة</strong></p>
        <p>التكلفة الإضافية خارج الباقة: <strong>{inv_sub} ج.م</strong></p>
        <p>الضريبة ({tax_rate}%): <strong>{inv_tax} ج.م</strong></p>
        <h4 style="color: #0d6efd;">الإجمالي المستحق: {inv_final} ج.م</h4>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    if st.button("💾 اعتماد وحفظ هذه الفاتورة في أرشيفك الخاص", type="primary"):
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO invoices (owner_username, company_name, date, total_seconds, extra_cost, tax_amount, final_total) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (st.session_state.username, inv_title, now_str, inv_sec, inv_sub, inv_tax, inv_final))
        conn.commit()
        st.success(f"تم حفظ فاتورة ({inv_title}) في أرشيفك الخاص بنجاح!")

with tabs[3]:
    st.subheader("📱 دليل ربط أرقام خطوط الشركة بأسماء الموظفين")
    st.info("إذا كانت خطوط شركتك مسجلة بأرقام فقط (ومن شبكات مختلفة)، أضف كل رقم واسم الموظف المستلم له هنا ليتعرف عليه النظام وشبكته تلقائياً عند رفع أي ملف.")
    
    with st.form("add_line_form"):
        l_col1, l_col2, l_col3 = st.columns([2, 2, 1])
        with l_col1:
            new_line_num = st.text_input("رقم خط الشركة (مثال: 01012345678):")
        with l_col2:
            new_line_emp = st.text_input("اسم الموظف المستلم للخط:")
        with l_col3:
            st.write("")
            st.write("")
            add_line_btn = st.form_submit_button("إضافة للدليل ➕", use_container_width=True)
            
        if add_line_btn:
            if new_line_num and new_line_emp:
                f_num = format_phone(new_line_num)
                det_net = get_network(f_num)
                c.execute("INSERT INTO employee_lines (owner_username, line_number, employee_name, network) VALUES (?, ?, ?, ?)",
                          (st.session_state.username, f_num, new_line_emp.strip(), det_net))
                conn.commit()
                st.success(f"تم ربط الرقم {f_num} ({det_net}) بالموظف {new_line_emp}!")
                st.rerun()
            else:
                st.warning("يرجى إدخال رقم الخط واسم الموظف.")

    lines_df = pd.read_sql_query("SELECT id AS 'م', line_number AS 'رقم الخط', employee_name AS 'الموظف المستلم', network AS 'الشبكة المكتشفة' FROM employee_lines WHERE owner_username = ?", conn, params=(st.session_state.username,))
    if not lines_df.empty:
        st.dataframe(lines_df, use_container_width=True, hide_index=True)

with tabs[4]:
    st.subheader(f"🗄️ الفواتير المحفوظة الخاصة بـ ({st.session_state.company_name})")
    query = "SELECT id AS 'رقم الفاتورة', company_name AS 'اسم الشركة', date AS 'التاريخ', total_seconds AS 'الثواني', final_total AS 'الإجمالي النهائي' FROM invoices WHERE owner_username = ? ORDER BY id DESC"
    saved_invoices = pd.read_sql_query(query, conn, params=(st.session_state.username,))
    if saved_invoices.empty:
        st.info("لا توجد فواتير محفوظة في حسابك حتى الآن.")
    else:
        st.dataframe(saved_invoices, use_container_width=True, hide_index=True)

if st.session_state.username == "admin":
    with tabs[5]:
        st.subheader("👑 إدارة طلبات واشتراكات الشركات")
        all_users = pd.read_sql_query("""
            SELECT username AS 'المستخدم', 
                   company_name AS 'الشركة', 
                   phone AS 'الهاتف', 
                   plan_name AS 'الباقة المختارة',
                   max_employees AS 'الحد الأقصى للموظفين',
                   end_date AS 'تاريخ الانتهاء',
                   is_active AS 'الحالة (1=نشط، 0=موقوف)' 
            FROM users WHERE username != 'admin'
        """, conn)
        st.dataframe(all_users, use_container_width=True, hide_index=True)
        
        if not all_users.empty:
            st.divider()
            col_act1, col_act2 = st.columns(2)
            with col_act1:
                target_user = st.selectbox("اختر حساب شركة للتحكم به:", all_users["المستخدم"].tolist())
                c_sub1, c_sub2 = st.columns(2)
                with c_sub1:
                    custom_days = st.selectbox("مدة التفعيل / التجديد:", [7, 30, 90, 365], index=1, format_func=lambda x: f"{x} يوم")
                with c_sub2:
                    custom_max_emp = st.selectbox("الحد الأقصى للموظفين:", [5, 15, 50, 9999], format_func=lambda x: "مفتوح" if x == 9999 else f"{x} موظفين")
            with col_act2:
                st.write("إجراءات الاشتراك:")
                b1, b2, b3 = st.columns(3)
                with b1:
                    if st.button("✅ تفعيل / ترقية", use_container_width=True, type="primary"):
                        today = datetime.now().date()
                        expiry = today + timedelta(days=custom_days)
                        c.execute("UPDATE users SET is_active = 1, start_date = ?, end_date = ?, max_employees = ? WHERE username = ?",
                                  (today.strftime("%Y-%m-%d"), expiry.strftime("%Y-%m-%d"), custom_max_emp, target_user))
                        conn.commit()
                        st.success(f"تم تفعيل ({target_user}) حتى {expiry} بحد أقصى {custom_max_emp} موظف!")
                        st.rerun()
                with b2:
                    if st.button("⛔ إيقاف مؤقت", use_container_width=True):
                        c.execute("UPDATE users SET is_active = 0 WHERE username = ?", (target_user,))
                        conn.commit()
                        st.warning(f"تم إيقاف حساب {target_user}.")
                        st.rerun()
                with b3:
                    if st.button("🗑️ حذف نهائي", use_container_width=True):
                        c.execute("DELETE FROM users WHERE username = ?", (target_user,))
                        c.execute("DELETE FROM invoices WHERE owner_username = ?", (target_user,))
                        c.execute("DELETE FROM employee_lines WHERE owner_username = ?", (target_user,))
                        conn.commit()
                        st.error(f"تم حذف حساب ({target_user}) وبياناته نهائياً!")
                        st.rerun()

            st.divider()
            st.write("**🔑 إعادة تعيين كلمة مرور لعميل نسي الباسورد:**")
            col_rst1, col_rst2 = st.columns([2, 1])
            with col_rst1:
                new_reset_pass = st.text_input(f"اكتب كلمة المرور الجديدة لحساب ({target_user}):", type="password")
            with col_rst2:
                st.write("")
                st.write("")
                if st.button("تحديث كلمة المرور 🔄", use_container_width=True):
                    if new_reset_pass:
                        c.execute("UPDATE users SET password_hash = ? WHERE username = ?", (hash_password(new_reset_pass), target_user))
                        conn.commit()
                        st.success(f"تم تغيير كلمة مرور حساب ({target_user}) بنجاح!")
                    else:
                        st.warning("اكتب كلمة المرور الجديدة أولاً.")

render_footer()
