from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from data_manager import (
    add_funds,
    get_affordable_items,
    get_smart_combos,
    get_today_spending,
    load_menu,
    load_students,
    load_transactions,
    record_purchase,
    register_student,
    update_student_preferences,
)
from styles import (
    inject_custom_css,
    render_daily_budget_card,
    render_lunch_card,
    render_menu_item_header,
    render_pixel_cart_header,
)

PAGES = [
    "🏠 Dashboard",
    "🍽️ Order Menu",
    "💡 What Can I Buy?",
    "🧾 History",
    "📊 Analytics",
    "⚙️ Funds & Settings",
]


def _init_state() -> None:
    defaults: dict[str, Any] = {
        "logged_in": False,
        "email": "",
        "nav_page": "🏠 Dashboard",
        "cart": {},
        "cart_anim_tick": 0,
        "last_receipt": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _cart_add(item_id: str, qty: int = 1, toast_label: str | None = None) -> None:
    cart: dict[str, int] = st.session_state.cart
    cart[item_id] = cart.get(item_id, 0) + qty
    st.session_state.cart_anim_tick += 1
    if toast_label:
        st.toast(f"Added {toast_label} to Pixel Cart!", icon="👾")


def _cart_dec(item_id: str) -> None:
    cart: dict[str, int] = st.session_state.cart
    if item_id in cart:
        cart[item_id] -= 1
        if cart[item_id] <= 0:
            del cart[item_id]
        st.session_state.cart_anim_tick += 1


def _cart_clear() -> None:
    st.session_state.cart = {}
    st.session_state.cart_anim_tick += 1


def _cart_totals(menu_by_id: dict[str, dict[str, Any]]) -> tuple[int, float]:
    total_qty = 0
    total_price = 0.0
    for item_id, qty in st.session_state.cart.items():
        if qty > 0 and item_id in menu_by_id:
            total_qty += qty
            total_price = round(total_price + menu_by_id[item_id]["price"] * qty, 2)
    return total_qty, total_price


def _render_login_screen(students: dict[str, dict[str, Any]]) -> None:
    _, center, _ = st.columns([1, 2.2, 1])
    with center:
        st.markdown(
            """
            <div class="login-hero">
                <h1>🦅 EPS Student Lunch Card</h1>
                <p>Order cafeteria favorites, track your daily budget, and manage your lunch balance.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        tab_signin, tab_signup = st.tabs(["Sign In", "Create New Account"])

        with tab_signin:
            with st.form("login_form", clear_on_submit=False):
                name_input = st.text_input("Student Name", placeholder="e.g., Elena Guo")
                email_input = st.text_input(
                    "EPS Email Address", placeholder="e.g., eguo33@eastsideprep.org"
                )
                submitted = st.form_submit_button(
                    "Sign In to Lunch Card", type="primary", use_container_width=True
                )

            if submitted:
                email_key = email_input.strip().lower()
                student = students.get(email_key)
                if student and student["name"].strip().lower() == name_input.strip().lower():
                    st.session_state.logged_in = True
                    st.session_state.email = email_key
                    st.session_state.nav_page = "🏠 Dashboard"
                    st.session_state.cart = {}
                    st.session_state.last_receipt = None
                    st.toast(f"Welcome back, {student['name']}!", icon="🦅")
                    st.rerun()
                else:
                    st.error("Invalid name or EPS email address. Check the demo accounts below!")

            with st.expander("Quick Demo Accounts", expanded=True):
                st.caption("Click any student below to sign in instantly:")
                demo_cols = st.columns(min(3, max(1, len(students))))
                for idx, student in enumerate(students.values()):
                    with demo_cols[idx % len(demo_cols)]:
                        if st.button(
                            f"🦅 {student['name']}\n${student['balance']:.2f}",
                            key=f"quick_login_{student['email']}",
                            use_container_width=True,
                        ):
                            st.session_state.logged_in = True
                            st.session_state.email = student["email"]
                            st.session_state.nav_page = "🏠 Dashboard"
                            st.session_state.cart = {}
                            st.session_state.last_receipt = None
                            st.rerun()

        with tab_signup:
            with st.form("signup_form", clear_on_submit=True):
                new_name = st.text_input("Full Name", placeholder="e.g., Alex Chen")
                new_email = st.text_input(
                    "EPS Email", placeholder="e.g., achen32@eastsideprep.org"
                )
                c1, c2 = st.columns(2)
                with c1:
                    start_bal = st.number_input(
                        "Starting Balance ($)", min_value=0.0, max_value=1000.0, value=50.0, step=5.0
                    )
                with c2:
                    daily_goal = st.number_input(
                        "Daily Budget Goal ($)", min_value=2.0, max_value=100.0, value=12.0, step=1.0
                    )
                create_btn = st.form_submit_button(
                    "Create Student Account", type="primary", use_container_width=True
                )

            if create_btn:
                ok, msg, created = register_student(new_name, new_email, start_bal, daily_goal)
                if ok and created:
                    st.session_state.logged_in = True
                    st.session_state.email = created["email"]
                    st.session_state.nav_page = "🏠 Dashboard"
                    st.toast(msg, icon="🎉")
                    st.rerun()
                else:
                    st.error(msg)


def _render_sidebar(
    student: dict[str, Any],
    spent_today: float,
    cart_qty: int,
    cart_total: float,
) -> None:
    with st.sidebar:
        st.markdown("### 🦅 EPS Lunch Card")
        st.markdown(f"**{student['name']}**  \n`{student['email']}`")

        daily_rem = round(student["daily_budget"] - spent_today, 2)
        c1, c2 = st.columns(2)
        c1.metric("Balance", f"${student['balance']:.2f}")
        c2.metric("Today Left", f"${max(0.0, daily_rem):.2f}")

        if cart_qty > 0:
            st.info(f"👾 Pixel Cart: **{cart_qty}** item(s) — **${cart_total:.2f}**")

        st.divider()
        current_idx = (
            PAGES.index(st.session_state.nav_page)
            if st.session_state.nav_page in PAGES
            else 0
        )
        chosen = st.radio(
            "Navigation",
            PAGES,
            index=current_idx,
            label_visibility="collapsed",
        )
        if chosen != st.session_state.nav_page:
            st.session_state.nav_page = chosen
            st.rerun()

        st.divider()
        if st.button("Log Out", use_container_width=True):
            st.session_state.clear()
            st.rerun()


def _render_dashboard(
    student: dict[str, Any],
    transactions: list[dict[str, Any]],
    menu: list[dict[str, Any]],
    spent_today: float,
) -> None:
    st.title(f"Welcome back, {student['name']}!")

    balance = student["balance"]
    daily_budget = student["daily_budget"]
    low_alert = student["low_balance_alert"]
    daily_rem = round(daily_budget - spent_today, 2)

    purchases = [t for t in transactions if t.get("type", "Purchase") == "Purchase"]
    total_spent = round(sum(float(t["amount"]) for t in purchases), 2)

    left_col, right_col = st.columns([1.35, 1])
    with left_col:
        render_lunch_card(
            student_name=student["name"],
            email=student["email"],
            student_id=student["id"],
            balance=balance,
            low_threshold=low_alert,
        )
    with right_col:
        m1, m2 = st.columns(2)
        m1.metric("Total Spent", f"${total_spent:,.2f}")
        m2.metric("Total Orders", f"{len(purchases)}")
        m3, m4 = st.columns(2)
        m3.metric("Daily Goal", f"${daily_budget:.2f}")
        m4.metric("Spent Today", f"${spent_today:.2f}", delta=f"${daily_rem:.2f} left")

    # Daily Budget Manager
    render_daily_budget_card(daily_budget, spent_today, balance)
    progress_val = min(1.0, spent_today / daily_budget) if daily_budget > 0 else 1.0
    st.progress(progress_val, text=f"Daily Budget Used: {int(progress_val * 100)}%")

    # Proactive Low-Balance or Low-Daily-Budget Helper Alert
    is_low_balance = balance < low_alert
    is_low_daily = daily_rem <= 5.0
    if is_low_balance or is_low_daily:
        effective_cap = min(balance, max(0.0, daily_rem)) if is_low_daily and balance >= daily_rem else balance
        affordable = get_affordable_items(menu, effective_cap)
        with st.container(border=True):
            if is_low_balance:
                st.warning(
                    f"⚠️ **Low Balance Alert:** Your card is at **${balance:.2f}** (below your ${low_alert:.2f} threshold). "
                    f"You can still buy **{len(affordable)}** items right now!"
                )
            else:
                st.info(
                    f"📅 **Daily Budget Watch:** You have **${max(0.0, daily_rem):.2f}** left in today's budget. "
                    f"There are **{len(affordable)}** menu items that fit!"
                )
            if affordable:
                preview_cols = st.columns(min(4, len(affordable)))
                for idx, item in enumerate(affordable[:4]):
                    with preview_cols[idx]:
                        st.markdown(f"**{item['emoji']} {item['name']}**  \n`${item['price']:.2f}`")
            if st.button("💡 See Everything I Can Buy", type="primary"):
                st.session_state.nav_page = "💡 What Can I Buy?"
                st.rerun()

    # Quick Actions
    st.subheader("Quick Actions")
    qa1, qa2, qa3, qa4 = st.columns(4)
    with qa1:
        if st.button("🍽️ Order Lunch", type="primary", use_container_width=True):
            st.session_state.nav_page = "🍽️ Order Menu"
            st.rerun()
    with qa2:
        if st.button("💡 What Can I Buy?", use_container_width=True):
            st.session_state.nav_page = "💡 What Can I Buy?"
            st.rerun()
    with qa3:
        if st.button("💵 Quick Top-Up +$10", use_container_width=True):
            ok, msg, _ = add_funds(student["email"], student["name"], 10.0)
            if ok:
                st.toast(msg, icon="💵")
                st.rerun()
    with qa4:
        if st.button("💵 Quick Top-Up +$25", use_container_width=True):
            ok, msg, _ = add_funds(student["email"], student["name"], 25.0)
            if ok:
                st.toast(msg, icon="💵")
                st.rerun()

    # Recent Activity
    st.subheader("Recent Activity")
    if transactions:
        recent_df = pd.DataFrame(transactions[:6])[
            ["date", "time", "item", "category", "quantity", "amount", "type"]
        ]
        recent_df.columns = ["Date", "Time", "Item", "Category", "Qty", "Amount ($)", "Type"]
        st.dataframe(
            recent_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Amount ($)": st.column_config.NumberColumn(format="$%.2f"),
            },
        )
    else:
        st.info("No transactions yet. Head to **Order Menu** to place your first order!")


def _render_order_menu(
    student: dict[str, Any],
    menu: list[dict[str, Any]],
    menu_by_id: dict[str, dict[str, Any]],
    spent_today: float,
) -> None:
    st.title("🍽️ Cafeteria Menu & Pixel Cart")

    balance = student["balance"]
    daily_budget = student["daily_budget"]
    daily_rem = round(daily_budget - spent_today, 2)
    cart_qty, cart_total = _cart_totals(menu_by_id)

    menu_col, cart_col = st.columns([2.15, 1.05], gap="large")

    # ---------------- RIGHT COLUMN: PIXELATED ANIMATED SHOPPING CART ----------------
    with cart_col:
        render_pixel_cart_header(
            item_count=cart_qty,
            cart_total=cart_total,
            balance=balance,
            daily_remaining=max(0.0, daily_rem),
            anim_tick=st.session_state.cart_anim_tick,
        )

        if st.session_state.last_receipt:
            receipt = st.session_state.last_receipt
            with st.container(border=True):
                st.success(f"✅ Order Complete! Paid **${receipt['total']:.2f}**")
                for line in receipt["items"]:
                    st.caption(
                        f"{line['emoji']} {line['name']} ×{line['quantity']} — ${line['line_total']:.2f}"
                    )
                if st.button("Dismiss Receipt", use_container_width=True):
                    st.session_state.last_receipt = None
                    st.rerun()

        with st.container(border=True):
            if cart_qty == 0:
                st.caption("Your Pixel Cart is empty. Click **+ Add** on any menu item to load it up!")
            else:
                for item_id, qty in list(st.session_state.cart.items()):
                    if item_id not in menu_by_id:
                        continue
                    item = menu_by_id[item_id]
                    line_sum = round(item["price"] * qty, 2)
                    r1, r2, r3 = st.columns([2.4, 0.7, 0.7])
                    with r1:
                        st.markdown(
                            f"**{item['emoji']} {item['name']}**  \n"
                            f"<span style='font-size:0.8rem;color:#475569;'>{qty} × ${item['price']:.2f} = **${line_sum:.2f}**</span>",
                            unsafe_allow_html=True,
                        )
                    with r2:
                        if st.button("➖", key=f"cart_dec_{item_id}", use_container_width=True):
                            _cart_dec(item_id)
                            st.rerun()
                    with r3:
                        if st.button("➕", key=f"cart_inc_{item_id}", use_container_width=True):
                            _cart_add(item_id, 1)
                            st.rerun()

                st.divider()
                projected_bal = round(balance - cart_total, 2)
                projected_daily_rem = round(daily_rem - cart_total, 2)

                st.markdown(f"### Total: `${cart_total:.2f}`")
                st.caption(f"Balance after checkout: **${projected_bal:.2f}**")

                if projected_daily_rem < 0:
                    st.warning(
                        f"📅 This cart exceeds today's daily budget by **${abs(projected_daily_rem):.2f}**."
                    )
                else:
                    st.caption(f"Daily budget left after order: **${projected_daily_rem:.2f}**")

                if cart_total > balance:
                    st.error(
                        f"Not enough balance! Short by **${cart_total - balance:.2f}**. "
                        "Remove an item or add funds."
                    )

                b1, b2 = st.columns([1.6, 1])
                with b1:
                    if st.button(
                        "🚀 Checkout",
                        type="primary",
                        disabled=(cart_total > balance or cart_qty == 0),
                        use_container_width=True,
                    ):
                        ok, msg, _, lines = record_purchase(
                            student["email"],
                            student["name"],
                            st.session_state.cart,
                            menu_by_id,
                        )
                        if ok:
                            st.session_state.last_receipt = {
                                "total": cart_total,
                                "items": lines,
                            }
                            _cart_clear()
                            st.toast(msg, icon="🎉")
                            st.balloons()
                            st.rerun()
                        else:
                            st.error(msg)
                with b2:
                    if st.button("🗑️ Clear", use_container_width=True):
                        _cart_clear()
                        st.rerun()

    # ---------------- LEFT COLUMN: SEARCHABLE MENU GRID ----------------
    with menu_col:
        f1, f2 = st.columns([2, 1.2])
        with f1:
            search_q = st.text_input(
                "Search menu",
                placeholder="Search Tea, Olipop, Beef, Pizza, Cookies...",
                label_visibility="collapsed",
            )
        with f2:
            sort_mode = st.selectbox(
                "Sort by",
                ["Featured", "Price: Low to High", "Price: High to Low", "Name: A–Z"],
                label_visibility="collapsed",
            )

        categories = ["All"] + sorted({m["category"] for m in menu})
        selected_cat = st.pills(
            "Category",
            categories,
            default="All",
            label_visibility="collapsed",
        )
        if not selected_cat:
            selected_cat = "All"

        budget_filter = st.radio(
            "Budget filter",
            [
                "Show All Items",
                f"Fits My Card Balance (${balance:.2f})",
                f"Fits Today's Remaining Budget (${max(0.0, daily_rem):.2f})",
            ],
            horizontal=True,
            label_visibility="collapsed",
        )

        filtered = list(menu)
        if selected_cat != "All":
            filtered = [m for m in filtered if m["category"] == selected_cat]
        if search_q.strip():
            q = search_q.strip().lower()
            filtered = [
                m
                for m in filtered
                if q in m["name"].lower()
                or q in m["description"].lower()
                or q in m["category"].lower()
                or any(q in t.lower() for t in m["tags"])
            ]
        if budget_filter.startswith("Fits My Card"):
            filtered = [m for m in filtered if m["price"] <= balance + 1e-9]
        elif budget_filter.startswith("Fits Today's"):
            filtered = [m for m in filtered if m["price"] <= max(0.0, daily_rem) + 1e-9]

        if sort_mode == "Price: Low to High":
            filtered.sort(key=lambda x: (x["price"], x["name"]))
        elif sort_mode == "Price: High to Low":
            filtered.sort(key=lambda x: (-x["price"], x["name"]))
        elif sort_mode == "Name: A–Z":
            filtered.sort(key=lambda x: x["name"])

        st.caption(f"Showing **{len(filtered)}** of {len(menu)} cafeteria items")

        if not filtered:
            st.info("No items match your filters. Try clearing your search or budget filter!")
        else:
            grid_cols = st.columns(2)
            for idx, item in enumerate(filtered):
                with grid_cols[idx % 2]:
                    with st.container(border=True):
                        render_menu_item_header(item)
                        in_cart = st.session_state.cart.get(item["id"], 0)
                        if in_cart > 0:
                            c_dec, c_lbl, c_inc = st.columns([1, 1.4, 1])
                            with c_dec:
                                if st.button("➖", key=f"menu_dec_{item['id']}", use_container_width=True):
                                    _cart_dec(item["id"])
                                    st.rerun()
                            with c_lbl:
                                st.markdown(
                                    f"<div style='text-align:center;font-weight:700;padding-top:6px;'>In Cart: {in_cart}</div>",
                                    unsafe_allow_html=True,
                                )
                            with c_inc:
                                if st.button("➕", key=f"menu_inc_{item['id']}", use_container_width=True):
                                    _cart_add(item["id"], 1, item["name"])
                                    st.rerun()
                        else:
                            if st.button(
                                f"➕ Add (${item['price']:.2f})",
                                key=f"menu_add_{item['id']}",
                                use_container_width=True,
                            ):
                                _cart_add(item["id"], 1, item["name"])
                                st.rerun()


def _render_what_can_i_buy(
    student: dict[str, Any],
    menu: list[dict[str, Any]],
    spent_today: float,
) -> None:
    st.title("💡 What Can I Buy? & Daily Budget Planner")
    st.caption(
        "Running low on funds or watching today's daily allowance? See every combo and item you can afford right now."
    )

    balance = student["balance"]
    daily_budget = student["daily_budget"]
    daily_rem = round(max(0.0, daily_budget - spent_today), 2)

    render_daily_budget_card(daily_budget, spent_today, balance)

    mode = st.radio(
        "Check affordability against:",
        [
            f"Today's Remaining Daily Budget (${daily_rem:.2f})",
            f"My Current Card Balance (${balance:.2f})",
            "Custom Low-Balance Simulator",
        ],
        horizontal=True,
    )

    if mode.startswith("Today's"):
        cap = daily_rem
    elif mode.startswith("My Current"):
        cap = balance
    else:
        cap = st.slider(
            "Simulate having this much money left ($)",
            min_value=0.50,
            max_value=25.00,
            value=5.00,
            step=0.50,
        )

    affordable = get_affordable_items(menu, cap)
    combos = get_smart_combos(menu, cap)

    k1, k2, k3 = st.columns(3)
    k1.metric("Target Budget", f"${cap:.2f}")
    k2.metric("Affordable Items", f"{len(affordable)} / {len(menu)}")
    k3.metric("Smart Combos Found", f"{len(combos)}")

    if cap < 0.50:
        st.error(
            "Your available budget is under $0.50 (the price of Water). "
            "Head to **Funds & Settings** to top up your card!"
        )
        return

    # Smart Combos
    if combos:
        st.subheader("🔥 Best Combos Within Your Budget")
        combo_cols = st.columns(len(combos))
        for idx, combo in enumerate(combos):
            with combo_cols[idx]:
                with st.container(border=True):
                    st.markdown(f"#### {combo['title']}")
                    st.caption(combo["subtitle"])
                    for item in combo["items"]:
                        st.markdown(f"- {item['emoji']} **{item['name']}** (`${item['price']:.2f}`)")
                    st.markdown(
                        f"**Combo Total:** `${combo['total']:.2f}` &nbsp;•&nbsp; "
                        f"Leftover: `${combo['leftover']:.2f}`"
                    )
                    if st.button(
                        "👾 Add Combo to Cart",
                        key=f"add_combo_{idx}_{cap}",
                        type="primary",
                        use_container_width=True,
                    ):
                        for item in combo["items"]:
                            _cart_add(item["id"], 1)
                        st.toast(f"Added {combo['title']} to Pixel Cart!", icon="👾")
                        st.session_state.nav_page = "🍽️ Order Menu"
                        st.rerun()

    # Individual Affordable Items
    st.subheader(f"🛒 All {len(affordable)} Items Under ${cap:.2f}")
    cat_filter = st.pills(
        "Filter affordable by category",
        ["All"] + sorted({i["category"] for i in affordable}),
        default="All",
    )
    shown = affordable if (not cat_filter or cat_filter == "All") else [
        i for i in affordable if i["category"] == cat_filter
    ]

    cols = st.columns(3)
    for idx, item in enumerate(shown):
        with cols[idx % 3]:
            with st.container(border=True):
                render_menu_item_header(item)
                leftover = round(cap - item["price"], 2)
                st.caption(f"Leaves **${leftover:.2f}** remaining")
                if st.button(
                    f"➕ Add to Cart (${item['price']:.2f})",
                    key=f"aff_add_{item['id']}",
                    use_container_width=True,
                ):
                    _cart_add(item["id"], 1, item["name"])
                    st.rerun()


def _render_history(student: dict[str, Any], transactions: list[dict[str, Any]]) -> None:
    st.title("🧾 Transaction History")
    if not transactions:
        st.info("No transactions found for your account yet.")
        return

    df = pd.DataFrame(transactions)[
        ["date", "time", "item", "category", "quantity", "amount", "type"]
    ]
    df.columns = ["Date", "Time", "Item", "Category", "Qty", "Amount", "Type"]

    c1, c2, c3 = st.columns([2, 1.2, 1.2])
    with c1:
        q = st.text_input("Search item", placeholder="Filter by item name...")
    with c2:
        cats = ["All"] + sorted(df["Category"].dropna().unique().tolist())
        sel_cat = st.selectbox("Category", cats)
    with c3:
        sel_type = st.selectbox("Type", ["All", "Purchase", "Deposit"])

    filtered = df.copy()
    if q.strip():
        filtered = filtered[filtered["Item"].str.contains(q.strip(), case=False, na=False)]
    if sel_cat != "All":
        filtered = filtered[filtered["Category"] == sel_cat]
    if sel_type != "All":
        filtered = filtered[filtered["Type"] == sel_type]

    m1, m2, m3 = st.columns(3)
    purch_total = filtered.loc[filtered["Type"] == "Purchase", "Amount"].sum()
    dep_total = filtered.loc[filtered["Type"] == "Deposit", "Amount"].sum()
    m1.metric("Matching Records", len(filtered))
    m2.metric("Purchases Shown", f"${purch_total:,.2f}")
    m3.metric("Deposits Shown", f"${dep_total:,.2f}")

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Amount": st.column_config.NumberColumn("Amount ($)", format="$%.2f"),
        },
    )

    csv_bytes = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download Filtered History (CSV)",
        data=csv_bytes,
        file_name=f"{student['name'].lower().replace(' ', '_')}_lunch_history.csv",
        mime="text/csv",
    )


def _render_analytics(student: dict[str, Any], transactions: list[dict[str, Any]]) -> None:
    st.title("📊 Spending Analytics")
    purchases = [t for t in transactions if t.get("type", "Purchase") == "Purchase"]
    if not purchases:
        st.info("Place an order first to unlock spending charts and insights!")
        return

    df = pd.DataFrame(purchases)
    total_spent = float(df["amount"].sum())
    avg_order = float(df["amount"].mean())
    top_cat = df.groupby("category")["amount"].sum().idxmax()
    top_item = df["item"].value_counts().idxmax()

    # Average spend per active day
    daily_totals = df.groupby("date")["amount"].sum()
    avg_per_day = float(daily_totals.mean()) if len(daily_totals) > 0 else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Spent", f"${total_spent:,.2f}")
    k2.metric("Avg. per Day", f"${avg_per_day:.2f}", delta=f"Goal ${student['daily_budget']:.2f}")
    k3.metric("Avg. Transaction", f"${avg_order:.2f}")
    k4.metric("Top Category", top_cat)

    st.caption(f"Most frequent item: **{top_item}**")

    ch1, ch2 = st.columns(2)
    with ch1:
        st.subheader("Spending by Category")
        cat_series = df.groupby("category")["amount"].sum().sort_values(ascending=False)
        st.bar_chart(cat_series, color="#1D4ED8")

    with ch2:
        st.subheader("Daily Spending Over Time")
        date_series = daily_totals.sort_index()
        st.bar_chart(date_series, color="#0EA5E9")


def _render_funds_and_settings(student: dict[str, Any]) -> None:
    st.title("⚙️ Add Funds & Budget Settings")

    col_funds, col_prefs = st.columns(2, gap="large")

    with col_funds:
        st.subheader("💵 Add Money to Lunch Card")
        st.metric("Current Balance", f"${student['balance']:,.2f}")

        st.caption("Quick Top-Up:")
        b1, b2, b3 = st.columns(3)
        for col, amt in [(b1, 10.0), (b2, 25.0), (b3, 50.0)]:
            with col:
                if st.button(f"+${int(amt)}", key=f"topup_{int(amt)}", use_container_width=True):
                    ok, msg, _ = add_funds(student["email"], student["name"], amt)
                    if ok:
                        st.toast(msg, icon="💵")
                        st.rerun()

        with st.form("custom_topup_form"):
            custom_amt = st.number_input(
                "Custom Deposit Amount ($)",
                min_value=1.0,
                max_value=500.0,
                value=15.0,
                step=1.0,
            )
            submit_topup = st.form_submit_button(
                "Add Funds to Card", type="primary", use_container_width=True
            )
        if submit_topup:
            ok, msg, _ = add_funds(student["email"], student["name"], custom_amt)
            if ok:
                st.success(msg)
                st.toast(msg, icon="💵")
                st.rerun()
            else:
                st.error(msg)

    with col_prefs:
        st.subheader("📅 Daily Budget & Alerts")
        with st.form("budget_prefs_form"):
            daily_val = st.number_input(
                "Daily Budget Goal ($ / school day)",
                min_value=1.0,
                max_value=100.0,
                value=float(student["daily_budget"]),
                step=0.5,
            )
            weekly_val = st.number_input(
                "Weekly Budget Goal ($ / 5 school days)",
                min_value=5.0,
                max_value=500.0,
                value=float(student["weekly_budget"]),
                step=2.5,
                help=f"Suggested 5-day weekly budget: ${daily_val * 5:.2f}",
            )
            low_val = st.number_input(
                "Low-Balance Alert Threshold ($)",
                min_value=1.0,
                max_value=200.0,
                value=float(student["low_balance_alert"]),
                step=1.0,
                help="Triggers the 'What Can I Buy?' helper when your balance drops below this amount.",
            )
            save_prefs = st.form_submit_button(
                "Save Budget Preferences", type="primary", use_container_width=True
            )

        if save_prefs:
            updated = update_student_preferences(
                student["email"], daily_val, weekly_val, low_val
            )
            if updated:
                st.success("Budget preferences saved!")
                st.toast("Daily budget & alert settings updated!", icon="✅")
                st.rerun()


def main() -> None:
    st.set_page_config(
        page_title="EPS Student Lunch Card 🦅",
        page_icon="🦅",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_custom_css()
    _init_state()

    students = load_students()
    menu = load_menu()
    menu_by_id = {item["id"]: item for item in menu}

    if not st.session_state.logged_in or st.session_state.email not in students:
        _render_login_screen(students)
        return

    student = students[st.session_state.email]
    transactions = load_transactions(student["email"])
    spent_today = get_today_spending(transactions)
    cart_qty, cart_total = _cart_totals(menu_by_id)

    _render_sidebar(student, spent_today, cart_qty, cart_total)

    page = st.session_state.nav_page
    if page == "🏠 Dashboard":
        _render_dashboard(student, transactions, menu, spent_today)
    elif page == "🍽️ Order Menu":
        _render_order_menu(student, menu, menu_by_id, spent_today)
    elif page == "💡 What Can I Buy?":
        _render_what_can_i_buy(student, menu, spent_today)
    elif page == "🧾 History":
        _render_history(student, transactions)
    elif page == "📊 Analytics":
        _render_analytics(student, transactions)
    elif page == "⚙️ Funds & Settings":
        _render_funds_and_settings(student)


if __name__ == "__main__":
    main()
