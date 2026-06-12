import streamlit as st
import requests

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
API_BASE = "http://127.0.0.1:8000"

st.set_page_config(page_title="Splitwise Clone", page_icon="💰", layout="wide")

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    /* ---------- global ---------- */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="st-"] { font-family: 'Inter', sans-serif; }

    /* ---------- sidebar ---------- */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    }
    section[data-testid="stSidebar"] * {
        color: #e0e0e0 !important;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        color: #fff !important;
    }

    /* ---------- cards ---------- */
    .card {
        background: linear-gradient(135deg, #1e1e2f 0%, #2a2a40 100%);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 16px;
        border: 1px solid rgba(255,255,255,0.06);
        box-shadow: 0 8px 32px rgba(0,0,0,0.25);
    }
    .card h3 { margin: 0 0 4px 0; color: #f0f0f0; font-size: 1.1rem; }
    .card p  { margin: 0; color: #a0a0b8; font-size: 0.9rem; }

    /* ---------- stat cards ---------- */
    .stat-card {
        background: linear-gradient(135deg, #6c5ce7 0%, #a29bfe 100%);
        border-radius: 16px;
        padding: 28px 24px;
        text-align: center;
        box-shadow: 0 8px 32px rgba(108,92,231,0.3);
    }
    .stat-card .number { font-size: 2.4rem; font-weight: 800; color: #fff; }
    .stat-card .label  { font-size: 0.85rem; color: rgba(255,255,255,0.8); margin-top: 4px; }

    .stat-card-green {
        background: linear-gradient(135deg, #00b894 0%, #55efc4 100%);
        border-radius: 16px; padding: 28px 24px; text-align: center;
        box-shadow: 0 8px 32px rgba(0,184,148,0.3);
    }
    .stat-card-green .number { font-size: 2.4rem; font-weight: 800; color: #fff; }
    .stat-card-green .label  { font-size: 0.85rem; color: rgba(255,255,255,0.8); margin-top: 4px; }

    .stat-card-orange {
        background: linear-gradient(135deg, #e17055 0%, #fab1a0 100%);
        border-radius: 16px; padding: 28px 24px; text-align: center;
        box-shadow: 0 8px 32px rgba(225,112,85,0.3);
    }
    .stat-card-orange .number { font-size: 2.4rem; font-weight: 800; color: #fff; }
    .stat-card-orange .label  { font-size: 0.85rem; color: rgba(255,255,255,0.8); margin-top: 4px; }

    /* ---------- balance cards ---------- */
    .balance-card {
        background: linear-gradient(135deg, #1e1e2f 0%, #2a2a40 100%);
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 12px;
        border-left: 4px solid #6c5ce7;
        box-shadow: 0 4px 20px rgba(0,0,0,0.2);
    }
    .balance-card .debtor { font-size: 1.15rem; font-weight: 700; color: #f0f0f0; }
    .balance-card .owes-line {
        font-size: 0.92rem; color: #a0a0b8; margin: 6px 0 0 12px;
    }
    .balance-card .amount { color: #ff7675; font-weight: 700; }
    .balance-card .creditor { color: #55efc4; font-weight: 600; }

    /* ---------- header ---------- */
    .page-header {
        font-size: 1.8rem; font-weight: 800;
        background: linear-gradient(90deg, #6c5ce7, #a29bfe, #55efc4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
    }
    .page-sub { color: #a0a0b8; font-size: 0.95rem; margin-bottom: 28px; }

    /* ---------- misc ---------- */
    div[data-testid="stForm"] {
        background: linear-gradient(135deg, #1e1e2f 0%, #2a2a40 100%);
        border-radius: 16px; padding: 24px;
        border: 1px solid rgba(255,255,255,0.06);
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Helper – safe API call
# ---------------------------------------------------------------------------
def api(method: str, path: str, **kwargs):
    """Return (ok: bool, data | error_msg)."""
    try:
        r = getattr(requests, method)(f"{API_BASE}{path}", timeout=5, **kwargs)
        if r.status_code < 300:
            return True, r.json()
        # try to pull FastAPI detail
        try:
            detail = r.json().get("detail", r.text)
        except Exception:
            detail = r.text
        return False, detail
    except requests.ConnectionError:
        return False, "⚠️ Cannot reach the backend. Is uvicorn running on port 8000?"
    except Exception as e:
        return False, str(e)

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 💰 Splitwise Clone")
    st.markdown("---")
    page = st.radio(
        "Navigate",
        ["🏠 Dashboard", "👤 Users", "👥 Groups", "💸 Expenses", "📊 Balances"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.caption("FastAPI + Streamlit")

# ===================================================================
# PAGE: Dashboard
# ===================================================================
if page == "🏠 Dashboard":
    st.markdown('<div class="page-header">Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Overview of your expense sharing service</div>', unsafe_allow_html=True)

    ok_u, users = api("get", "/users/")
    ok_g, groups = api("get", "/balances")

    user_count = len(users) if ok_u else 0

    # count groups
    ok_gr, grp_list = api("get", "/users/")  # we don't have a /groups list endpoint, so approximate
    # Let's just show users and balances
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="number">{user_count}</div>
            <div class="label">Total Users</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        debt_count = len(groups) if ok_g else 0
        st.markdown(f"""
        <div class="stat-card-orange">
            <div class="number">{debt_count}</div>
            <div class="label">Users With Debts</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        total_owed = 0
        if ok_g and isinstance(groups, dict):
            for v in groups.values():
                if isinstance(v, dict) and "owes" in v:
                    total_owed += sum(v["owes"].values())
        st.markdown(f"""
        <div class="stat-card-green">
            <div class="number">₹{total_owed:,.0f}</div>
            <div class="label">Total Outstanding</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    if ok_u and users:
        st.markdown("#### 👤 Registered Users")
        for u in users:
            st.markdown(f"""
            <div class="card">
                <h3>🧑 {u['name']}</h3>
                <p>User ID: {u['id']}</p>
            </div>""", unsafe_allow_html=True)

# ===================================================================
# PAGE: Users
# ===================================================================
elif page == "👤 Users":
    st.markdown('<div class="page-header">User Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Create and manage users</div>', unsafe_allow_html=True)

    col_left, col_right = st.columns([1, 2])

    with col_left:
        st.markdown("#### ➕ Create User")
        with st.form("create_user", clear_on_submit=True):
            name = st.text_input("Name", placeholder="Enter user name")
            submitted = st.form_submit_button("Create User", use_container_width=True)
            if submitted:
                if not name.strip():
                    st.error("Name cannot be empty.")
                else:
                    ok, data = api("post", "/users/", json={"name": name.strip()})
                    if ok:
                        st.success(f"✅ User **{data['name']}** created (ID: {data['id']})")
                        st.rerun()
                    else:
                        st.error(f"❌ {data}")

    with col_right:
        st.markdown("#### 📋 All Users")
        ok, users = api("get", "/users/")
        if not ok:
            st.error(users)
        elif not users:
            st.info("No users yet. Create one!")
        else:
            for u in users:
                col_user, col_delete = st.columns([3, 1])
                with col_user:
                    st.markdown(f"""
                    <div class="card">
                        <h3>🧑 {u['name']}</h3>
                        <p>User ID: {u['id']}</p>
                    </div>""", unsafe_allow_html=True)
                with col_delete:
                    if st.button("🗑️ Delete", key=f"delete_user_{u['id']}", use_container_width=True):
                        ok, msg = api("delete", f"/users/{u['id']}")
                        if ok:
                            st.success(f"✅ User deleted!")
                            st.rerun()
                        else:
                            st.error(f"❌ {msg}")

# ===================================================================
# PAGE: Groups
# ===================================================================
elif page == "👥 Groups":
    st.markdown('<div class="page-header">Group Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Create groups and manage members</div>', unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["➕ Create Group", "🧑‍🤝‍🧑 Add Member", "👀 View Members", "📋 All Groups"])

    # --- Create Group ---
    with tab1:
        with st.form("create_group", clear_on_submit=True):
            gname = st.text_input("Group Name", placeholder="e.g. Goa Trip")
            submitted = st.form_submit_button("Create Group", use_container_width=True)
            if submitted:
                if not gname.strip():
                    st.error("Group name cannot be empty.")
                else:
                    ok, data = api("post", "/groups/", json={"name": gname.strip()})
                    if ok:
                        st.success(f"✅ Group **{data['name']}** created (ID: {data['id']})")
                    else:
                        st.error(f"❌ {data}")

    # --- Add Member ---
    with tab2:
        ok_users, users = api("get", "/users/")
        if not ok_users or not users:
            st.warning("Create users first before adding members.")
        else:
            with st.form("add_member", clear_on_submit=True):
                group_id = st.number_input("Group ID", min_value=1, step=1)
                user_options = {f"{u['name']} (ID: {u['id']})": u["id"] for u in users}
                selected = st.selectbox("Select User", list(user_options.keys()))
                submitted = st.form_submit_button("Add Member", use_container_width=True)
                if submitted:
                    uid = user_options[selected]
                    ok, data = api("post", f"/groups/{group_id}/members", json={"user_id": uid})
                    if ok:
                        st.success(f"✅ {data.get('message', 'Member added!')}")
                    else:
                        st.error(f"❌ {data}")

    # --- View Members ---
    with tab3:
        gid = st.number_input("Enter Group ID", min_value=1, step=1, key="view_members_gid")
        if st.button("Load Members", use_container_width=True):
            ok, data = api("get", f"/groups/{int(gid)}/members")
            if not ok:
                st.error(f"❌ {data}")
            elif not data:
                st.info("No members in this group.")
            else:
                st.session_state["members_data"] = data
                st.session_state["members_gid"] = int(gid)

        if "members_data" in st.session_state and st.session_state.get("members_gid") == int(gid):
            for m in st.session_state["members_data"]:
                col_member, col_remove = st.columns([4, 1])
                with col_member:
                    st.markdown(f"""
                    <div class="card">
                        <h3>🧑 {m['name']}</h3>
                        <p>User ID: {m['id']}</p>
                    </div>""", unsafe_allow_html=True)
                with col_remove:
                    st.markdown("<div style='margin-top:18px'></div>", unsafe_allow_html=True)
                    if st.button("➖ Remove", key=f"remove_member_{gid}_{m['id']}", use_container_width=True):
                        ok, msg = api("delete", f"/groups/{int(gid)}/members/{m['id']}")
                        if ok:
                            st.success(f"✅ {m['name']} removed from group!")
                            # Refresh list
                            ok2, refreshed = api("get", f"/groups/{int(gid)}/members")
                            if ok2:
                                st.session_state["members_data"] = refreshed
                            st.rerun()
                        else:
                            st.error(f"❌ {msg}")

    # --- View All Groups ---
    with tab4:
        ok_all, all_groups = api("get", "/groups/")
        if st.button("🔄 Refresh Groups", use_container_width=True):
            st.rerun()
        if not ok_all:
            st.error(f"❌ {all_groups}")
        elif not all_groups:
            st.info("No groups yet. Create one!")
        else:
            st.markdown(f"**Total Groups: {len(all_groups)}**")
            st.markdown("")
            for g in all_groups:
                col_card, col_del = st.columns([4, 1])
                with col_card:
                    st.markdown(f"""
                    <div class="card">
                        <h3>👥 {g['name']}</h3>
                        <p>Group ID: {g['id']}</p>
                    </div>""", unsafe_allow_html=True)
                with col_del:
                    st.markdown("<div style='margin-top:18px'></div>", unsafe_allow_html=True)
                    if st.button("🗑️ Delete", key=f"del_group_{g['id']}", use_container_width=True):
                        ok_d, msg_d = api("delete", f"/groups/{g['id']}")
                        if ok_d:
                            st.success(f"✅ {msg_d.get('message', 'Group deleted!')}")
                            st.rerun()
                        else:
                            st.error(f"❌ {msg_d}")

# ===================================================================
# PAGE: Expenses
# ===================================================================
elif page == "💸 Expenses":
    st.markdown('<div class="page-header">Expense Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Record and view shared expenses</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["➕ Add Expense", "📋 View Expenses"])

    # --- Add Expense ---
    with tab1:
        ok_users, users = api("get", "/users/")
        if not ok_users or not users:
            st.warning("Create users first.")
        else:
            with st.form("add_expense", clear_on_submit=True):
                group_id = st.number_input("Group ID", min_value=1, step=1)
                user_options = {f"{u['name']} (ID: {u['id']})": u["id"] for u in users}
                payer = st.selectbox("Paid By", list(user_options.keys()))
                amount = st.number_input("Amount (₹)", min_value=0.01, step=0.01, format="%.2f")
                desc = st.text_input("Description", placeholder="e.g. Dinner, Cab, Hotel")
                submitted = st.form_submit_button("Add Expense", use_container_width=True)
                if submitted:
                    if not desc.strip():
                        st.error("Description cannot be empty.")
                    else:
                        payload = {
                            "group_id": group_id,
                            "paid_by": user_options[payer],
                            "amount": amount,
                            "description": desc.strip(),
                        }
                        ok, data = api("post", "/expenses", json=payload)
                        if ok:
                            st.success(
                                f"✅ Expense **{data['description']}** of **₹{data['amount']:,.2f}** "
                                f"paid by **{data['paid_by_name']}** recorded!"
                            )
                        else:
                            st.error(f"❌ {data}")

    # --- View Expenses ---
    with tab2:
        gid = st.number_input("Enter Group ID", min_value=1, step=1, key="view_expenses_gid")
        if st.button("View Expenses", use_container_width=True):
            ok, data = api("get", f"/groups/{gid}/expenses")
            if not ok:
                st.error(f"❌ {data}")
            elif not data:
                st.info("No expenses in this group yet.")
            else:
                for exp in data:
                    st.markdown(f"""
                    <div class="card">
                        <h3>🧾 {exp['description']}</h3>
                        <p>💰 Amount: <strong>₹{exp['amount']:,.2f}</strong> &nbsp;|&nbsp;
                           🧑 Paid by: <strong>{exp['paid_by_name']}</strong> &nbsp;|&nbsp;
                           📅 {exp['created_at']}</p>
                    </div>""", unsafe_allow_html=True)

# ===================================================================
# PAGE: Balances
# ===================================================================
elif page == "📊 Balances":
    st.markdown('<div class="page-header">Balances</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Who owes whom — net balances across all groups</div>', unsafe_allow_html=True)

    if st.button("🔄 Refresh Balances", use_container_width=True):
        st.rerun()

    ok, data = api("get", "/balances")

    if not ok:
        st.error(f"❌ {data}")
    elif not data:
        st.info("🎉 All settled up! No outstanding balances.")
    else:
        # Summary stats
        total_debts = 0
        total_amount = 0
        for debtor, info in data.items():
            if isinstance(info, dict) and "owes" in info:
                for creditor, amt in info["owes"].items():
                    total_debts += 1
                    total_amount += amt

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="stat-card-orange">
                <div class="number">{total_debts}</div>
                <div class="label">Active Debts</div>
            </div>""", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="stat-card">
                <div class="number">₹{total_amount:,.2f}</div>
                <div class="label">Total Outstanding</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("---")

        # Detailed breakdown
        for debtor, info in data.items():
            if isinstance(info, dict) and "owes" in info:
                owes_lines = ""
                for creditor, amt in info["owes"].items():
                    owes_lines += f'<div class="owes-line">→ owes <span class="creditor">{creditor}</span>: <span class="amount">₹{amt:,.2f}</span></div>'
                st.markdown(f"""
                <div class="balance-card">
                    <div class="debtor">🧑 {debtor}</div>
                    {owes_lines}
                </div>""", unsafe_allow_html=True)
