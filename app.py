import json
import urllib.parse
import streamlit as st
import database as db

# ============ الإعدادات ============
WHATSAPP_NUMBER = "212619892740"   # رقم الواتساب ديالك
ADMIN_PHONE = "0619892740"         # حسابك أنت = المسؤول (بلا كود)
PRICE_PER_PIECE = 0.80             # 80 سنتيم للحبة

PRODUCTS = [
    {"id": 1,  "name": "كوكوسة جلوى كوكو",       "box": 40},
    {"id": 2,  "name": "غريبية",            "box": 50},
    {"id": 3,  "name": "بونبونا شكلاط",    "box": 35},
    {"id": 4,  "name": "وردة ",           "box": 30},
    {"id": 5,  "name": "نجمة",           "box": 40},
    {"id": 6,  "name": "جلوى كاوكاو",            "box": 25},
    {"id": 7,  "name": "غريبة كوكو",             "box": 50},
    {"id": 8,  "name": "حلوى ثمر",      "box": 30},
    {"id": 9,  "name": "مملحات ",     "box": 35},
    {"id": 10, "name": "بسطيلات ",       "box": 40},
]

st.set_page_config(page_title="حلويات مغربية", page_icon="🍬", layout="wide")
db.init_db()

# ============ الجلسة ============
if "user" not in st.session_state:
    st.session_state.user = None
if "cart" not in st.session_state:
    st.session_state.cart = {}


def price_box(pieces):
    return round(pieces * PRICE_PER_PIECE, 2)


# ============ الشريط الجانبي ============
with st.sidebar:
    st.title("🍬 حلويات مغربية ")
    st.caption("الطلب بالجملة للمتاجر ومنازل")

    if st.session_state.user:
        u = st.session_state.user
        st.success(f"👤 {u['name']}\n\n🏪 {u['shop']}")
        st.caption(f"📞 {u['phone']}")
        if st.button("🚪 خروج", use_container_width=True):
            st.session_state.user = None
            st.session_state.cart = {}
            st.rerun()
    else:
        st.info("سجل الدخول باش تشوف الكاتالوغ والأثمنة")

    st.divider()
    total_boxes = sum(st.session_state.cart.values())
    st.metric("🛒 كرطونات فالسلة", total_boxes)


# ============ الصفحة الرئيسية ============
st.title("🍬 حلويات مغربية ")
st.markdown("**لأصحاب المتاجر و المنازل التوصيل مجاني** — طلب سهل، أثمنة الجملة، توصيل داخل المدينة.")


# ============ غير مسجل ============
if not st.session_state.user:
    st.divider()
    tab1, tab2 = st.tabs(["🔐 تسجيل الدخول", "📝 حساب جديد"])

    with tab1:
        phone = st.text_input("رقم الهاتف", key="login_phone",
                              placeholder="0612345678")
        pw = st.text_input("كلمة السر", type="password", key="login_pw")
        if st.button("دخول", type="primary"):
            user = db.login(phone, pw)
            if user:
                st.session_state.user = {
                    "id": user[0], "name": user[1],
                    "shop": user[2], "phone": user[3],
                }
                st.rerun()
            else:
                st.error("❌ معلومات غالطة")

    with tab2:
        name = st.text_input("الاسم الكامل", key="reg_name")
        shop = st.text_input("اسم الحانوت", key="reg_shop")
        phone = st.text_input("رقم الهاتف", key="reg_phone",
                              placeholder="0612345678")
        pw = st.text_input("كلمة السر", type="password", key="reg_pw")
        pw2 = st.text_input("تأكيد كلمة السر", type="password", key="reg_pw2")
        if st.button("تسجيل", type="primary"):
            if not (name and shop and phone and pw):
                st.warning("⚠️ عمر جميع الخانات")
            elif pw != pw2:
                st.error("❌ كلمات السر ما متطابقاش")
            elif len(pw) < 4:
                st.warning("⚠️ كلمة السر قصيرة بزاف")
            else:
                if db.register(name, shop, phone, pw):
                    st.success("✅ تسجلت! دابا سير لـ 'تسجيل الدخول'")
                else:
                    st.error("❌ هاد الرقم مسجل من قبل")

    st.stop()


# ============ مسجل الدخول ============
tab_cat, tab_cart, tab_orders, tab_admin = st.tabs(
    ["🍬 الكاتالوغ", "🛒 السلة", "📦 الطلبيات ديالي", "🔐 لوحة التحكم"]
)

# ---------- الكاتالوغ ----------
with tab_cat:
    st.subheader("الكاتالوغ")
    st.caption("الثمن للحبة: **0.80 درهم** — الثمن الإجمالي حسب عدد الحبات فـ كل كرطونة.")

    cols = st.columns(3)
    for i, p in enumerate(PRODUCTS):
        with cols[i % 3]:
            with st.container(border=True):
                st.markdown(f"### 🍬 {p['name']}")
                st.markdown(f"📦 **الكرطونة:** {p['box']} حبة")
                st.markdown(f"💰 **الثمن:** {price_box(p['box']):.2f} درهم")
                st.caption(f"({p['box']} × 0.80 درهم)")
                qty = st.number_input(
                    "عدد الكرطونات",
                    min_value=0, max_value=500,
                    value=st.session_state.cart.get(p["id"], 0),
                    key=f"qty_{p['id']}",
                )
                st.session_state.cart[p["id"]] = qty

# ---------- السلة ----------
with tab_cart:
    st.subheader("🛒 ملخص الطلبية")

    items_text = []
    total = 0.0
    has_items = False

    for p in PRODUCTS:
        q = st.session_state.cart.get(p["id"], 0)
        if q > 0:
            has_items = True
            pt = q * price_box(p["box"])
            total += pt
            st.write(f"• **{p['name']}** — {q} كرطونة × {price_box(p['box']):.2f} = **{pt:.2f} درهم**")
            items_text.append(f"{p['name']} × {q} كرطونة")

    if not has_items:
        st.info("السلة خاوية — سير للكاتالوغ وزيد شي منتجات")
    else:
        st.divider()
        st.subheader(f"💰 المجموع: {total:.2f} درهم")

        if st.button("✅ تأكيد الطلبية", type="primary"):
            u = st.session_state.user
            order_id = db.save_order(
                u["id"],
                json.dumps(items_text, ensure_ascii=False),
                total,
            )

            msg = (
                f"🍬 *طلبية جديدة #{order_id}*\n"
                f"👤 {u['name']}\n"
                f"🏪 {u['shop']}\n"
                f"📞 {u['phone']}\n\n"
                f"📦 *المنتجات:*\n"
                + "\n".join(f"- {x}" for x in items_text)
                + f"\n\n💰 *المجموع: {total:.2f} درهم*"
            )
            wa_url = f"https://wa.me/{WHATSAPP_NUMBER}?text={urllib.parse.quote(msg)}"

            st.success(f"✅ الطلبية **#{order_id}** تسجلت!")
            st.markdown(
                f"### 📲 [اضغط هنا لإرسال الطلبية عبر واتساب]({wa_url})",
                unsafe_allow_html=False,
            )

            st.session_state.cart = {}
            st.balloons()

# ---------- الطلبيات ديالي ----------
with tab_orders:
    st.subheader("📦 الطلبيات ديالي")
    orders = db.get_user_orders(st.session_state.user["id"])
    if not orders:
        st.info("مازال ما عندك حتى طلبية")
    else:
        for o in orders:
            oid, items_json, tot, status, created = o
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"### طلبية #{oid}")
                    items_list = json.loads(items_json)
                    for it in items_list:
                        st.write(f"- {it}")
                    st.caption(f"🕒 {created}")
                with col2:
                    st.metric("المجموع", f"{tot:.2f} درهم")
                    if status == "تم التوصيل":
                        st.success(f"✅ {status}")
                    else:
                        st.warning(f"⏳ {status}")

# ---------- لوحة التحكم ----------
with tab_admin:
    st.subheader("🔐 لوحة التحكم")

    # كتبان غير لحساب المسؤول — بلا كلمة سر
    if st.session_state.user["phone"] != ADMIN_PHONE:
        st.info("ℹ️ هاد الصفحة خاصة بالمسؤول فقط.")
    else:
        orders = db.get_all_orders()
        if not orders:
            st.info("مازال ما كاينة حتى طلبية")
        else:
            st.success(f"عدد الطلبيات: **{len(orders)}**")
            for o in orders:
                oid, items_json, tot, status, created, name, shop, phone = o
                with st.container(border=True):
                    c1, c2 = st.columns([3, 1])
                    with c1:
                        st.markdown(f"### طلبية #{oid} — {shop}")
                        st.write(f"👤 {name} | 📞 {phone}")
                        for it in json.loads(items_json):
                            st.write(f"- {it}")
                        st.caption(f"🕒 {created}")
                    with c2:
                        st.metric("المجموع", f"{tot:.2f} درهم")
                        if status == "تم التوصيل":
                            st.success(f"✅ {status}")
                        else:
                            st.warning(f"⏳ {status}")
                            if st.button("✅ تم التوصيل", key=f"done_{oid}"):
                                db.mark_delivered(oid)
                                st.rerun()
