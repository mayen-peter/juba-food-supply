import streamlit as st
from supabase import create_client

SUPABASE_URL = "https://svpsgatcybfrsolfepgw.supabase.co"
SUPABASE_KEY = "sb_publishable_mvD5bziUuzEw0he0ZR-yyg_hEGpZtg5"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

st.title('Juba food supply - for Suppliers')

with st.form("add_supplier", clear_on_submit=True):
    name = st.text_input('supplier name')
    item = st.selectbox('what do you sell?', ['Rice', 'Chicken', 'Beef', 'Vegetables', 'Drinks', 'Cooking Gas', 'Fish'])
    price = st.number_input('price(ssp)', min_value=0)
    location = st.selectbox('location', ['Juba', 'Munuki', 'Konyokoyo', 'Gudele', 'Hai Cinema', 'Jebel', 'Sherikat'])
    phone = st.text_input('phone/whatsApp Number')
    available = st.selectbox('Available Today?', ['Yes', 'No'])

    submitted = st.form_submit_button("Add My Product")

if submitted:
    supabase.table("suppliers").insert({
        'name': name,
        'item': item,
        'price': price,
        'location': location,
        'phone': phone,
        'available': available
    }).execute()
    st.success("Added to supabase!")
    st.rerun()


st.divider()
#...NEW FEATURES

search = st.text_input("search by name, item, or location")
show_only_available = st.checkbox("show only available today")


response = supabase.table("suppliers").select("*").execute()
all_suppliers = response.data

#...filter in python

filtered = []

for s in all_suppliers:
    if show_only_available and s["available"] != "Yes":
        continue
    if search:
        text = (s["name"] + s["item"] + s["location"]).lower()
        if search.lower() not in text:
            continue
    filtered.append(s)

st.write(f"Found {len(filtered)} suppliers")


for s in filtered:
    st.write(f"**{s['name']}** - {s['item']} - {s['price']} ssp - {s['location']} - {s['phone']}")

#...whatsapp button

    clean_phone = s["phone"].replace("+", "").replace("", "")
    st.link_button(f"whatsApp {s['name']}", f"https://wa.me/{clean_phone}")
    if st.button(f"Delete {s['name']}", key=f"del_{s['id']}"):
        supabase.table("suppliers").delete().eq("id", s["id"]).execute()
        st.rerun()

    st.divider()


