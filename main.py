import streamlit as st
import json
import random
import string
from pathlib import Path
from datetime import datetime

# ------------------ DATABASE ------------------
DB_FILE = "library.json"

if not Path(DB_FILE).exists():
    with open(DB_FILE, "w") as f:
        json.dump({"books": [], "members": []}, f, indent=4)

def load_data():
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4, default=str)

# ------------------ UTILS ------------------
def gen_id(prefix="B"):
    return prefix + "-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=5))

# ------------------ UI ------------------
st.set_page_config(page_title="Library Manager", layout="wide")

st.markdown("""
<style>
.main {
    background-color: #0f172a;
    color: white;
}
.stButton>button {
    background-color: #2563eb;
    color: white;
    border-radius: 10px;
    padding: 10px 20px;
}
</style>
""", unsafe_allow_html=True)

st.title("📚 Library Management System")
st.caption("Modern • Clean • Professional UI")

data = load_data()

menu = st.sidebar.selectbox(
    "Choose Action",
    ["Add Book", "View Books", "Add Member", "View Members", "Borrow Book", "Return Book"]
)

# ------------------ ADD BOOK ------------------
if menu == "Add Book":
    st.subheader("➕ Add New Book")

    title = st.text_input("Book Title")
    author = st.text_input("Author")
    copies = st.number_input("Number of Copies", min_value=1)

    if st.button("Add Book"):
        book = {
            "id": gen_id(),
            "title": title,
            "author": author,
            "total_copies": copies,
            "available_copies": copies,
            "added_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        data["books"].append(book)
        save_data(data)
        st.success("Book added successfully!")

# ------------------ VIEW BOOKS ------------------
elif menu == "View Books":
    st.subheader("📖 All Books")

    if data["books"]:
        st.dataframe(data["books"])
    else:
        st.warning("No books available")

# ------------------ ADD MEMBER ------------------
elif menu == "Add Member":
    st.subheader("👤 Add Member")

    name = st.text_input("Name")
    email = st.text_input("Email")

    if st.button("Add Member"):
        member = {
            "id": gen_id("M"),
            "name": name,
            "email": email,
            "borrowed": [],
            "added_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        data["members"].append(member)
        save_data(data)
        st.success("Member added!")

# ------------------ VIEW MEMBERS ------------------
elif menu == "View Members":
    st.subheader("👥 Members List")

    if data["members"]:
        st.dataframe(data["members"])
    else:
        st.warning("No members found")

# ------------------ BORROW BOOK ------------------
elif menu == "Borrow Book":
    st.subheader("📦 Borrow Book")

    member_id = st.text_input("Member ID")
    book_id = st.text_input("Book ID")

    if st.button("Borrow"):
        member = next((m for m in data["members"] if m["id"] == member_id), None)
        book = next((b for b in data["books"] if b["id"] == book_id), None)

        if not member:
            st.error("Invalid Member ID")
        elif not book:
            st.error("Invalid Book ID")
        elif book["available_copies"] <= 0:
            st.warning("No copies available")
        else:
            member["borrowed"].append({
                "book_id": book["id"],
                "title": book["title"],
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            book["available_copies"] -= 1
            save_data(data)
            st.success("Book borrowed successfully!")

# ------------------ RETURN BOOK ------------------
elif menu == "Return Book":
    st.subheader("🔄 Return Book")

    member_id = st.text_input("Member ID")

    member = next((m for m in data["members"] if m["id"] == member_id), None)

    if member:
        if member["borrowed"]:
            titles = [b["title"] for b in member["borrowed"]]
            selected = st.selectbox("Select Book", titles)

            if st.button("Return"):
                book_entry = next(b for b in member["borrowed"] if b["title"] == selected)
                member["borrowed"].remove(book_entry)

                book = next((bk for bk in data["books"] if bk["id"] == book_entry["book_id"]), None)
                if book:
                    book["available_copies"] += 1

                save_data(data)
                st.success("Book returned!")
        else:
            st.info("No borrowed books")
    else:
        st.warning("Enter valid Member ID")