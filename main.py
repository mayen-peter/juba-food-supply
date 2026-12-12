import streamlit as st
from supabase import create_client

st.set_page_config(page_title="JUMAS - Juba Marketing System", page_icon="🛒", layout="wide")

st.markdown(""""
<style>
    .main { background-color: #F0F7FF; }
    h1 { color: #0B3D91 !important; text-align: center; font-size: 60x !important; }
    h2, h3 { color: #0B3D91 !important; }
    .stButton>button {
        background-color:#008000;
        color: white;
        border-radius: 12px;
        font-weight: bold;
        border: none;
        padding: 10px 20px;
    }
    .stButton>button:hover { background-color: #006400; color: #FFD700;}
    .stTextInput>div>div>input { border: 2px solid #0B3D91; border-radius: 10px;}
</style>
""", unsafe_allow_html=True)

st.markdown(""""
<style>
    #MainMenu {visibility:hidden;}
    footer {visibility:hidden;}
    header {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

st.markdown("# 🛒 JUMAS")
st.markdown("<h3 style='text-align: center; color: #008000;'>Juba Marketing System - Fresh Food, Fast Delivery in Juba, South Sudan</h3>", unsafe_allow_html=True)
st.markdown("<div style='background-color: #FFD700; height: 6px; border-radius: 5px;'></div>", unsafe_allow_html=True)
st.markdown("")


SUPABASE_URL = "https://svpsgatcybfrsolfepgw.supabase.co"
SUPABASE_KEY = "sb_publishable_mvD5bziUuzEw0he0ZR-yyg_hEGpZtg5"

if not SUPABASE_URL:
    SUPABASE_URL = "https://svpsgatcybfrsolfepgw.supabase.co"
if not SUPABASE_KEY:
    SUPABASE_KEY = "sb_publishable_mvD5bziUuzEw0he0ZR-yyg_hEGpZtg5"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def clean_text(x):
    return  str(x).replace("*", "").replace("_", "").strip()

def clean_phone(p):
    p = clean_text(p).replace("", "").replace("_", "")
    if p.startswith("o"):
        p = "+211" + p[1:]
    return p

if "user_phone" not in st.session_state:
    st.session_state.user_phone = None

if "user_name" not in st.session_state:
    st.session_state.user_name = None

if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

st.title("🛒 JUMAS")
st.subheader(" Juba Marketing System - Juba Food Supply")

st.write("Connecting food suppliers and buyers in Juba. Search, Compare prices, chat on whatsApp.")

def get_data(res):
    if res is None:
        return []
    if isinstance(res, list):
        return res
    if isinstance(res, dict):
        d = res.get("data", [])
        return d if isinstance(d, list) else []
    if hasattr(res, "data"):
        d = res.data
        if callable(d):
            try:
                d = d()
            except Exception:
                return []
        return d if isinstance(d, list) else []
    return []

try:
    res = supabase.table("suppliers").select("*").order("id", desc=True).execute()
    suppliers = get_data(res)

except Exception as e:
    st.error(f"Could not load suppliers: {e}")
    suppliers = []


if suppliers:
    st.info(f"📊 **{len(suppliers)}** products listed in Juba right now")

tab_buyer, tab_supplier, tab_admin = st.tabs(["👀 For Buyers", "👩‍🍳 For Suppliers", "🔏 Admin"])

with tab_buyer:
    st.subheader("Find Food in Juba")
    st.write("No login needed. Search and WhatsApp the supplier directly.")

    col_search, col_loc = st.columns([2, 1])

    with col_search:
        search = st.text_input("🔍 Search", placeholder="search name, food.... eg. Rice, Chicken, Peter", key="buyer_search")
    with col_loc:
        #location filter
        all_locs = []
        for s in suppliers:
            loc = clean_text(s.get("location", ""))
            if loc and loc not in all_locs:
                all_locs.append(loc)
        locations = ["All Locations"] + sorted(all_locs)
        loc_filter = st.selectbox(" Location", locations)

        filtered = suppliers
        if search:
            s_search = search.strip().lower()
            filtered = []
            for s in suppliers:
                food = str(s.get("food", "")).lower()
                name = str(s.get("name", "")).lower()
                loc = str(s.get("location", "")).lower()
                if s_search in food or s_search in name or s_search in loc:
                    filtered.append(s)
        else:
            filtered = suppliers

        if loc_filter != "All Locations":
            filtered = [s for s in filtered if str(s.get("location", "")).strip().lower() == loc_filter.strip().lower()]

        if not filtered:
            st.info("No products found. Try another search.")
        else:
            for s in filtered:
                clean_name = clean_text(s.get("name", ""))
                clean_food = clean_text(s.get("food", ""))
                clean_location = clean_text(s.get("location", ""))
                clean_phone = clean_text(s.get("phone", ""))

                if not clean_name and not clean_phone:
                    continue

                st.markdown(f"### {clean_food} - {s.get('price')} SSP")
                st.markdown(f"** {clean_name}** - 📍{clean_location} - 📞 {clean_phone}")
                wa = clean_phone.replace("+", "").replace("", "")

                clean_phone = str(s.get("phone", "")).replace("+", "").replace("", "")
                clean_name = str(s.get("name", ""))
                if wa:
                    st.markdown(f"[🟢whatsApp {clean_name}](https://wa.me/{wa})")
                st.divider()

with tab_supplier:
    st.subheader("Supplier Login - phone Login")

    if not st.session_state.user_phone:
        st.info("Login with your phone to add / delete your products only.")
        login_name = st.text_input("Your Name")
        login_phone = st.text_input("Your WhatsApp Number (e.g +211928304090)")
        if st.button("🔏 Login with phone"):
            login_name = clean_text(login_name)
            login_phone = str(login_phone).strip().replace("_", "")
            if len(login_name) < 3:
                st.error(" please write your real name")
            elif len(login_phone) < 9:
                st.error(" phone too short. Use +211...")
            else:
                existing = supabase.table("suppliers").select("*").eq("phone", login_phone).execute()
                existing_data = get_data(existing)
                if existing.data:
                    st.session_state.user_name = clean_text(existing_data[0].get("name", login_name))
                else:
                    st.session_state.user_name = login_name
                st.session_state.user_phone = login_phone
                st.success(f"Welcome {st.session_state.user_name}!")
                st.rerun()
    else:
        st.success(f" Logged in as **{st.session_state.user_name}!")
        if st.button(" Logout"):
            st.session_state.user_phone = None
            st.session_state.user_name = None
            st.rerun()

        st.divider()

        st.subheader(" Add My Product")

        with st.form("supplier_form", clear_on_submit=True):
            food = st.text_input("what food do you sell? *")
            price = st.number_input("Price in SSP *", min_value=0, step=100)
            location = st.text_input("Location in Juba *")
            submitted = st.form_submit_button("Add My Product")
            if submitted:
                food = clean_text(food)
                location = clean_text(location)
                if len(food) < 2:
                    st.error(" please write what food you sell.")
                elif price <= 0:
                    st.error(" price cannot be 0")
                elif len(location) < 2:
                    st.error(" please write your location.")

                check = supabase.table("suppliers").select("*").eq("phone", st.session_state.user_phone).eq("food", food).eq("price", int(price)).execute()
                check_data = get_data((check))

                if check_data:
                    st.warning(" You already added this product!!")

                else:
                    try:
                        result = supabase.table("suppliers").insert({
                        "name": st.session_state.user_name,
                        "food": food,
                        "price": int(price),
                        "location": location,
                        "phone": st.session_state.user_phone
                        }).execute()
                        st.success(f" Added {food} - {price} SSP!")
                        import time
                        time.sleep(2)
                        st.rerun()

                    except Exception as e:
                        st.error(f" Insert failed: {e}")


    st.divider()

    st.subheader("My Products - You Can Delete Only Yours")
    my_products = [s for s in suppliers if clean_text(s.get("phone", "")) == st.session_state.user_phone]
    if not my_products:
        st.info("You have no products yet. Add one above.")
    for s in my_products:
        st.markdown(f"**{clean_text(s.get('food', ''))}** - {s.get('price')} SSP - {clean_text(s.get('location', ''))}")
        if st.button(f" Delete {clean_text(s.get('food', ''))}", key=f"del_my_{s.get('id')}"):
            supabase.table("suppliers").delete().eq("id", s.get("id")).execute()
            st.cache_data.clear()
        st.divider()

with tab_admin:
    st.subheader("Admin Dashboard - Only Mayen")
    if not st.session_state.is_admin:
        admin_pass = st.text_input("Admin Password", type="password", key="admin_pass")
        if st.button(" Login as Admin"):
            if admin_pass == "MayenAdmin123":
                    st.session_state.is_admin = True
                    st.rerun()
            else:
                st.error( "Wrong admin password")
    else:
        st.success(" Admin Logged in")
        if st.button(" Admin Logout"):
            st.session_state.is_admin = False
            st.rerun()

        st.metric("Total Products", len(suppliers))
        st.metric("Total Suppliers (unique phones", len(set([clean_text(s.get("phone", "")) for s in suppliers])))

        st.subheader("Manage All Suppliers")
        for s in suppliers:
            clean_name = clean_text(s.get("name", ""))
            clean_food = clean_text(s.get("food", ""))
            clean_location = clean_text(s.get("location", ""))
            clean_phone = clean_text(s.get("phone", ""))

            col1, col2 = st.columns([4, 1])

            with col1:
                st.markdown(f"**{clean_name}** - {s.get('price')} SSP - {clean_location} - {clean_phone}")
            with col2:
                if st.button(" Delete", key=f"admin_del_{s.get('id')}"):
                    supabase.table("suppliers").delete.eq("id", s.get(id)).execute()
                    st.cache_data.clear()
                    st.rerun()

            st.divider()

st.caption("JUMAS ©️2026 - Built by Mayen for Juba, South Sudan | Final year project")













