import streamlit as st
import pandas as pd
import sqlite3
import random
import hashlib
import os
from datetime import datetime, timedelta

# إعداد الصفحة
st.set_page_config(page_title="Telecom Billing Pro | نظام محاسبة المكالمات", page_icon="🔒", layout="wide")

# --- 1. تنسيقات CSS الاحترافية وضبط الاتجاه العربي (RTL) وإخفاء شريط GitHub ---
st.markdown("""
<style>
    /* إخفاء شريط أدوات Streamlit وأيقونة GitHub عن العملاء */
    [data-testid="stToolbar"] {
        visibility: hidden;
    }
    footer {
        visibility: hidden;
    }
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
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #f1f3f5;
        border-radius: 8px 8px 0 0;
        padding: 10px 18px;
        font-weight: bold;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0d6efd !important;
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)


# --- 2. إعداد قاعدة البيانات المؤمنة بنظام الاشتراكات والتواريخ ---
conn = sqlite3.connect("telecom_billing_v3.db", check_same_thread=False)
c = conn.cursor()

c.execute('''
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password_hash TEXT,
        company_name TEXT,
        phone TEXT,
        plan_name TEXT,
        plan_days INTEGER,
        start_date TEXT,
        end_date TEXT,
        is_active INTEGER DEFAULT 0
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

# حساب المدير الافتراضي (أنت): admin / Fouad@2027
c.execute("""INSERT OR IGNORE INTO users 
             (username, password_hash, company_name, phone, plan_name, plan_days, start_date, end_date, is_active) 
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
          ("admin", hash_password("Fouad@2027"), "الإدارة العامة (المطور)", "01000000000", "اشتراك دائم", 3650, "2027-01-01", "2037-01-01", 1))
conn.commit()

# باقات الاشتراك المحدّثة وفق أسعار السوق المصري (2027)
PLANS = {
    "تجربة مجانية (7 أيام)": 7,
    "باقة الشركات الصغيرة - حتى 5 موظفين (1,200 ج.م / 30 يوم)": 30,
    "باقة الشركات المتوسطة - حتى 15 موظف (2,500 ج.م / 30 يوم)": 30,
    "باقة الشركات الكبرى - مفتوح (5,000 ج.م / 30 يوم)": 30,
    "الباقة السنوية المتكاملة (24,000 ج.م / 365 يوم)": 365
}

# --- 3. إدارة الجلسة ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.company_name = ""
    st.session_state.end_date = ""
    st.session_state.plan_name = ""

# --- 4. بوابة الدخول وتسجيل الشركات الجديدة ---
if not st.session_state.logged_in:
    st.markdown("<h2 style='text-align: center; color: #0d6efd;'>🔒 بوابة الدخول لنظام محاسبة مكالمات الشركات</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #6c757d;'>منصة متكاملة لإدارة ومراقبة استهلاك خطوط الموظفين بالثانية.</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.6, 1])
    with col2:
        auth_tab1, auth_tab2 = st.tabs(["🔑 تسجيل الدخول", "🏢 تسجيل شركة جديدة"])
        
        with auth_tab1:
            with st.form("login_form"):
                user_input = st.text_input("اسم المستخدم (Username):")
                pass_input = st.text_input("كلمة المرور (Password):", type="password")
                submit_btn = st.form_submit_button("دخول للنظام 🔓", use_container_width=True, type="primary")
                
                if submit_btn:
                    c.execute("SELECT password_hash, company_name, is_active, end_date, plan_name FROM users WHERE username = ?", (user_input.strip(),))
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
                            st.rerun()
                        else:
                            if end_date_str:
                                st.error(f"⛔ انتهت مدة اشتراكك بتاريخ ({end_date_str}). يرجى التواصل مع الإدارة لتجديد الباقة.")
                            else:
                                st.warning("⏳ حساب شركتك مسجل بنجاح ولكنه بانتظار التفعيل من الإدارة. سنتواصل معك قريباً.")
                    else:
                        st.error("❌ اسم المستخدم أو كلمة المرور غير صحيحة.")
            st.caption("نسيت كلمة المرور؟ تواصل مع إدارة النظام من رقم هاتفك المسجل لإعادة تعيينها فوراً.")

        with auth_tab2:
            with st.form("register_form"):
                st.caption("اختر الباقة المناسبة وسجّل بيانات شركتك، وسيتم التواصل معك لتفعيل الحساب فوراً.")
                reg_comp = st.text_input("اسم الشركة / المؤسسة:")
                reg_phone = st.text_input("رقم هاتف التواصل (واتساب / اتصال):")
                reg_plan = st.selectbox("اختر الباقة المطلوبة:", list(PLANS.keys()))
                reg_user = st.text_input("اختر اسم مستخدم للدخول (حروف إنجليزية بدون مسافات):")
                reg_pass = st.text_input("اختر كلمة مرور قوية:", type="password")
                reg_btn = st.form_submit_button("إرسال طلب الاشتراك ✅", use_container_width=True)
                
                if reg_btn:
                    if reg_comp and reg_phone and reg_user and reg_pass:
                        try:
                            days = PLANS[reg_plan]
                            c.execute("""INSERT INTO users 
                                         (username, password_hash, company_name, phone, plan_name, plan_days, is_active) 
                                         VALUES (?, ?, ?, ?, ?, ?, 0)""",
                                      (reg_user.strip(), hash_password(reg_pass), reg_comp.strip(), reg_phone.strip(), reg_plan, days))
                            conn.commit()
                            st.success(f"🎉 تم تسجيل طلب ({reg_comp}) على ({reg_plan}) بنجاح! سنتواصل معك على رقمك لتفعيل الحساب.")
                        except sqlite3.IntegrityError:
                            st.error("⚠️ اسم المستخدم هذا مستخدم بالفعل، يرجى اختيار اسم آخر.")
                    else:
                        st.warning("يرجى ملء جميع الحقول المطلوبة.")
    st.stop()

# =====================================================================
# ما يلي يظهر فقط بعد تسجيل الدخول بحساب مفعّل
# =====================================================================

st.sidebar.success(f"مرحباً، {st.session_state.company_name}")

if st.session_state.username != "admin" and st.session_state.end_date:
    end_dt = datetime.strptime(st.session_state.end_date, "%Y-%m-%d").date()
    days_left = (end_dt - datetime.now().date()).days
    if days_left <= 3:
        st.sidebar.error(f"⚠️ تنبيه: متبقي {days_left} أيام على انتهاء اشتراكك ({st.session_state.end_date})")
    else:
        st.sidebar.info(f"📅 الباقة: {st.session_state.plan_name}\n\n⏳ متبقي: **{days_left} يوم** (ينتهي في {st.session_state.end_date})")

# --- دليل الاستخدام المدمج في القائمة الجانبية لتوفير مساحة الشاشة ---
with st.sidebar.expander("📖 دليل الاستخدام السريع"):
    st.markdown("""
    **1. تجهيز الملفات (CSV):**
    * صدّر سجل المكالمات من السنترال أو تطبيق الهاتف بصيغة CSV.
    * سمِّ كل ملف باسم الموظف (مثل: `أحمد.csv`).

    **2. ضبط الباقة:**
    * اختر **باقة موحدة** إذا كان الرصيد مشتركاً، أو **باقة مستقلة** لكل موظف.
    * حدد الشبكة، رصيد الوحدات، وسعر الدقيقة الإضافية.

    **3. الحساب والفاتورة:**
    * ارفع الملفات دفعة واحدة، وسيتم استبعاد المكالمات الـ `0` ثانية وحساب كل موظف تلقائياً.
    * اختر اسم الموظف أو الشركة بالكامل من تبويب **الفاتورة الرسمية** لطباعتها أو حفظها.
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

home_network = st.sidebar.selectbox("شبكة الخط الأساسية:", ["Vodafone", "Orange", "Etisalat", "WE"])
bundle_label = "رصيد الباقة الإجمالي للشركة (وحدات):" if "موحدة" in billing_mode else "رصيد باقة الموظف الواحد (وحدات):"
bundle_units = st.sidebar.number_input(bundle_label, min_value=0, value=1000, step=100)

other_net_multiplier = st.sidebar.number_input("معامل الشبكات الأخرى (وحدة/دقيقة):", min_value=1, value=5)
extra_rate_per_min = st.sidebar.number_input("سعر الدقيقة خارج الباقة (ج.م):", min_value=0.0, value=0.20, step=0.01)
tax_rate = st.sidebar.slider("ضريبة القيمة المضافة (%):", min_value=0, max_value=30, value=14)
ignore_zero_calls = st.sidebar.checkbox("استبعاد المكالمات غير المجابة (0 ثانية)", value=True)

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

def standardize_columns(df, default_emp_name="موظف"):
    col_map = {}
    for col in df.columns:
        c_lower = str(col).strip().lower()
        if c_lower in ["الرقم", "number", "phone", "phone number", "address"]:
            col_map[col] = "الرقم"
        elif c_lower in ["المدة_بالثانية", "duration", "duration (sec)", "seconds"]:
            col_map[col] = "المدة_بالثانية"
        elif c_lower in ["الموظف", "employee", "agent", "extension"]:
            col_map[col] = "الموظف"
        elif c_lower in ["name", "contact", "الاسم"]:
            col_map[col] = "اسم_العميل"
        elif c_lower in ["type", "call type", "النوع"]:
            col_map[col] = "النوع"
    df = df.rename(columns=col_map)
    if "الموظف" not in df.columns:
        df["الموظف"] = default_emp_name
    return df

def generate_sample_csv(num_rows=50):
    employees = ["أحمد علي", "سارة محمود", "كريم حسن", "منى طارق", "محمود سامي"]
    prefixes = ["010", "011", "012", "015"]
    data = []
    for _ in range(num_rows):
        emp = random.choice(employees)
        num = random.choice(prefixes) + str(random.randint(10000000, 99999999))
        dur = random.choice([25, 60, 130, 245, 390])
        data.append({"الموظف": emp, "الرقم": num, "المدة_بالثانية": dur})
    return pd.DataFrame(data)

def process_outgoing_billing(df, mode):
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

        emp = row.get("الموظف", "موظف")
        if pd.isna(emp) or str(emp).strip() == "": emp = "موظف"
        emp = str(emp).strip()

        client_name = row.get("اسم_العميل", "غير مسجل")
        if pd.isna(client_name) or str(client_name).strip() == "": client_name = "غير مسجل"

        number = format_phone(row["الرقم"])
        network = get_network(number)

        multiplier = 1 if network == home_network else other_net_multiplier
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
            "العميل المطلوب": client_name,
            "رقم الهاتف": number,
            "الشبكة": network,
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
    calls_df = generate_sample_csv(30)

report_df, subtotal_cost, remaining_units_final = process_outgoing_billing(calls_df, billing_mode)
total_sec_sum = int(report_df["المدة (ثانية)"].sum()) if not report_df.empty else 0
tax_amount = round(subtotal_cost * (tax_rate / 100), 2)
final_total = round(subtotal_cost + tax_amount, 2)

tab_names = [
    "📊 استهلاك الموظفين والملخص", 
    "📋 السجل التفصيلي والبحث", 
    "🧾 الفاتورة الرسمية", 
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
        emp_summary = report_df.groupby("الموظف").agg(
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
    
    # اختيار إصدار الفاتورة للشركة بالكامل أو لموظف محدد
    inv_scope_list = ["الشركة بالكامل (جميع الموظفين)"] + (list(report_df["الموظف"].unique()) if not report_df.empty else [])
    selected_invoice_target = st.selectbox("اختر الجهة المراد إصدار الفاتورة لها:", inv_scope_list)

    if selected_invoice_target == "الشركة بالكامل (جميع الموظفين)" or report_df.empty:
        inv_df = report_df
        inv_title = company_name
        inv_emp_count = f"{report_df['الموظف'].nunique() if not report_df.empty else 0} موظف"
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
    st.subheader(f"🗄️ الفواتير المحفوظة الخاصة بـ ({st.session_state.company_name})")
    query = "SELECT id AS 'رقم الفاتورة', company_name AS 'اسم الشركة', date AS 'التاريخ', total_seconds AS 'الثواني', final_total AS 'الإجمالي النهائي' FROM invoices WHERE owner_username = ? ORDER BY id DESC"
    saved_invoices = pd.read_sql_query(query, conn, params=(st.session_state.username,))
    if saved_invoices.empty:
        st.info("لا توجد فواتير محفوظة في حسابك حتى الآن.")
    else:
        st.dataframe(saved_invoices, use_container_width=True, hide_index=True)

# --- 6. لوحة تحكم الأدمن (تفعيل + إيقاف + حذف نهائي + استعادة باسورد) ---
if st.session_state.username == "admin":
    with tabs[4]:
        st.subheader("👑 إدارة طلبات واشتراكات الشركات")
        all_users = pd.read_sql_query("""
            SELECT username AS 'المستخدم', 
                   company_name AS 'الشركة', 
                   phone AS 'الهاتف', 
                   plan_name AS 'الباقة المختارة',
                   start_date AS 'تاريخ التفعيل',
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
                custom_days = st.selectbox("مدة التفعيل / التجديد:", [7, 30, 90, 365], index=1, format_func=lambda x: f"{x} يوم")
            with col_act2:
                st.write("إجراءات الاشتراك:")
                b1, b2, b3 = st.columns(3)
                with b1:
                    if st.button("✅ تفعيل / تجديد", use_container_width=True, type="primary"):
                        today = datetime.now().date()
                        expiry = today + timedelta(days=custom_days)
                        c.execute("UPDATE users SET is_active = 1, start_date = ?, end_date = ? WHERE username = ?",
                                  (today.strftime("%Y-%m-%d"), expiry.strftime("%Y-%m-%d"), target_user))
                        conn.commit()
                        st.success(f"تم تفعيل ({target_user}) لمدة {custom_days} يوم حتى تاريخ {expiry}!")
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
