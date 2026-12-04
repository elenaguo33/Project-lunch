from __future__ import annotations

import html
from typing import Any

import streamlit as st


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        /* Global layout polish */
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
        }

        /* Digital EPS Student Lunch Card */
        .eps-card {
            background: linear-gradient(135deg, #0B1F3A 0%, #153E75 55%, #1D4ED8 100%);
            border-radius: 20px;
            padding: 1.5rem 1.75rem;
            color: #FFFFFF;
            box-shadow: 0 14px 32px rgba(15, 41, 66, 0.22);
            position: relative;
            overflow: hidden;
            margin-bottom: 1rem;
            border: 1px solid rgba(255, 255, 255, 0.14);
        }
        .eps-card::after {
            content: "";
            position: absolute;
            top: -45px;
            right: -45px;
            width: 170px;
            height: 170px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(250, 204, 21, 0.24) 0%, rgba(250, 204, 21, 0) 70%);
            pointer-events: none;
        }
        .eps-card-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1.15rem;
        }
        .eps-brand {
            font-size: 0.85rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            color: #BFDBFE;
        }
        .eps-status-pill {
            font-size: 0.75rem;
            font-weight: 700;
            padding: 0.25rem 0.7rem;
            border-radius: 999px;
            letter-spacing: 0.03em;
        }
        .status-healthy {
            background: rgba(34, 197, 94, 0.22);
            color: #86EFAC;
            border: 1px solid rgba(134, 239, 172, 0.4);
        }
        .status-low {
            background: rgba(245, 158, 11, 0.24);
            color: #FDE68A;
            border: 1px solid rgba(253, 230, 138, 0.45);
        }
        .status-critical {
            background: rgba(239, 68, 68, 0.28);
            color: #FCA5A5;
            border: 1px solid rgba(252, 165, 165, 0.45);
        }
        .eps-balance-label {
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #CBD5E1;
            margin-bottom: 0.15rem;
        }
        .eps-balance-value {
            font-size: 2.6rem;
            font-weight: 800;
            line-height: 1.1;
            letter-spacing: -0.02em;
            margin-bottom: 1.1rem;
            color: #FFFFFF;
        }
        .eps-card-footer {
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            border-top: 1px solid rgba(255, 255, 255, 0.15);
            padding-top: 0.85rem;
            gap: 1rem;
        }
        .eps-holder-name {
            font-size: 1.05rem;
            font-weight: 700;
            color: #FFFFFF;
        }
        .eps-holder-email {
            font-size: 0.8rem;
            color: #BFDBFE;
        }
        .eps-card-id {
            font-family: "Courier New", monospace;
            font-size: 0.85rem;
            color: #E2E8F0;
            background: rgba(255, 255, 255, 0.12);
            padding: 0.25rem 0.6rem;
            border-radius: 8px;
        }

        /* Menu card header */
        .menu-card-head {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 0.5rem;
            margin-bottom: 0.35rem;
        }
        .menu-emoji-badge {
            font-size: 1.65rem;
            line-height: 1;
            background: #EFF6FF;
            border-radius: 12px;
            width: 44px;
            height: 44px;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }
        .menu-title-wrap {
            flex: 1;
            min-width: 0;
        }
        .menu-item-name {
            font-size: 1rem;
            font-weight: 700;
            color: #0F172A;
            line-height: 1.25;
        }
        .menu-item-cat {
            font-size: 0.72rem;
            font-weight: 600;
            color: #475569;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }
        .menu-price-pill {
            background: #DBEAFE;
            color: #1E40AF;
            font-weight: 800;
            font-size: 0.92rem;
            padding: 0.22rem 0.6rem;
            border-radius: 999px;
            white-space: nowrap;
        }
        .menu-desc {
            font-size: 0.83rem;
            color: #475569;
            margin: 0.35rem 0 0.5rem 0;
            min-height: 2.3rem;
        }
        .menu-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 0.3rem;
            margin-bottom: 0.5rem;
        }
        .menu-tag {
            font-size: 0.68rem;
            font-weight: 600;
            padding: 0.12rem 0.48rem;
            border-radius: 6px;
            background: #F1F5F9;
            color: #334155;
        }

        /* ==============================================================
           PIXELATED ANIMATED SHOPPING CART
           ============================================================== */
        @keyframes pixelCartBounce {
            0%   { transform: translate(0px, 0px); }
            25%  { transform: translate(3px, -4px); }
            50%  { transform: translate(6px, 0px); }
            75%  { transform: translate(3px, -2px); }
            100% { transform: translate(0px, 0px); }
        }
        @keyframes pixelIdleFloat {
            0%, 100% { transform: translateY(0px); }
            50%      { transform: translateY(-3px); }
        }
        @keyframes pixelMaterialize {
            0% {
                opacity: 0;
                transform: scale(0.86) translateY(6px);
                filter: contrast(2.2) saturate(1.4);
            }
            33% {
                opacity: 0.45;
                transform: scale(1.03) translateY(-2px);
                filter: contrast(1.8);
            }
            66% {
                opacity: 0.85;
                transform: scale(0.99) translateY(1px);
                filter: contrast(1.2);
            }
            100% {
                opacity: 1;
                transform: scale(1) translateY(0px);
                filter: none;
            }
        }
        @keyframes pixelSparkle {
            0%, 100% { opacity: 0.25; transform: scale(1); }
            50%      { opacity: 1; transform: scale(1.25); }
        }
        @keyframes pixelWheelBlink {
            0%, 49%  { fill: #0F172A; }
            50%, 100%{ fill: #38BDF8; }
        }

        .pixel-cart-box {
            background-color: #0F172A;
            background-image:
                linear-gradient(rgba(56, 189, 248, 0.08) 1px, transparent 1px),
                linear-gradient(90deg, rgba(56, 189, 248, 0.08) 1px, transparent 1px);
            background-size: 8px 8px;
            border: 3px solid #38BDF8;
            box-shadow: 5px 5px 0px #1D4ED8;
            padding: 1rem 1.1rem;
            margin-bottom: 0.9rem;
            color: #F8FAFC;
            font-family: "Courier New", Courier, monospace;
            image-rendering: pixelated;
            animation: pixelMaterialize 0.42s steps(4, end);
        }
        .pixel-cart-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
        }
        .pixel-cart-title {
            font-size: 1rem;
            font-weight: 900;
            letter-spacing: 0.08em;
            color: #38BDF8;
            text-transform: uppercase;
            text-shadow: 2px 2px 0px #0B1F3A;
        }
        .pixel-cart-sub {
            font-size: 0.76rem;
            color: #CBD5E1;
            margin-top: 0.2rem;
        }
        .pixel-svg-active {
            image-rendering: pixelated;
            animation: pixelCartBounce 0.8s steps(4, end) infinite;
        }
        .pixel-svg-idle {
            image-rendering: pixelated;
            animation: pixelIdleFloat 1.4s steps(2, end) infinite;
        }
        .pixel-wheel {
            animation: pixelWheelBlink 0.5s steps(2, end) infinite;
        }
        .pixel-spark {
            animation: pixelSparkle 0.9s steps(2, end) infinite;
        }
        .pixel-meter-track {
            width: 100%;
            height: 12px;
            background: #1E293B;
            border: 2px solid #64748B;
            margin-top: 0.7rem;
            display: flex;
            gap: 2px;
            padding: 1px;
        }
        .pixel-meter-block {
            flex: 1;
            height: 100%;
        }

        /* Daily Budget & Low-Balance Helper Banner */
        .daily-budget-card {
            background: #FFFFFF;
            border: 1px solid #CBD5E1;
            border-left: 5px solid #1D4ED8;
            border-radius: 14px;
            padding: 1rem 1.2rem;
            margin-bottom: 1rem;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
        }
        .daily-budget-card.warn {
            border-left-color: #F59E0B;
            background: #FFFBEB;
        }
        .daily-budget-card.over {
            border-left-color: #EF4444;
            background: #FEF2F2;
        }
        .daily-budget-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.45rem;
        }
        .daily-budget-title {
            font-weight: 800;
            font-size: 0.98rem;
            color: #0F172A;
        }
        .daily-budget-pill {
            font-size: 0.74rem;
            font-weight: 700;
            padding: 0.2rem 0.55rem;
            border-radius: 999px;
            background: #DBEAFE;
            color: #1E40AF;
        }
        .daily-budget-pill.warn {
            background: #FEF3C7;
            color: #92400E;
        }
        .daily-budget-pill.over {
            background: #FEE2E2;
            color: #991B1B;
        }
        .daily-budget-meta {
            font-size: 0.84rem;
            color: #334155;
            margin-top: 0.35rem;
        }

        /* Login hero */
        .login-hero {
            text-align: center;
            padding: 1.8rem 1.5rem 1.2rem 1.5rem;
            background: linear-gradient(135deg, #0B1F3A 0%, #1D4ED8 100%);
            border-radius: 20px;
            color: #FFFFFF;
            margin-bottom: 1.5rem;
            box-shadow: 0 12px 28px rgba(15, 41, 66, 0.2);
        }
        .login-hero h1 {
            color: #FFFFFF;
            font-size: 2rem;
            margin-bottom: 0.35rem;
        }
        .login-hero p {
            color: #DBEAFE;
            font-size: 1rem;
            margin: 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_lunch_card(
    student_name: str,
    email: str,
    student_id: int,
    balance: float,
    low_threshold: float,
) -> None:
    if balance < 5.0:
        status_cls = "status-critical"
        status_label = "TOP UP NEEDED"
    elif balance < low_threshold:
        status_cls = "status-low"
        status_label = "LOW BALANCE"
    else:
        status_cls = "status-healthy"
        status_label = "ACTIVE CARD"

    safe_name = html.escape(student_name)
    safe_email = html.escape(email)
    st.markdown(
        f"""
        <div class="eps-card">
            <div class="eps-card-top">
                <div class="eps-brand">🦅 Eastside Prep • Student Lunch Card</div>
                <div class="eps-status-pill {status_cls}">{status_label}</div>
            </div>
            <div class="eps-balance-label">Available Balance</div>
            <div class="eps-balance-value">${balance:,.2f}</div>
            <div class="eps-card-footer">
                <div>
                    <div class="eps-holder-name">{safe_name}</div>
                    <div class="eps-holder-email">{safe_email}</div>
                </div>
                <div class="eps-card-id">ID #{student_id:04d}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_menu_item_header(item: dict[str, Any]) -> None:
    safe_name = html.escape(item["name"])
    safe_cat = html.escape(item["category"])
    safe_desc = html.escape(item["description"])
    tags_html = "".join(
        f'<span class="menu-tag">{html.escape(t)}</span>'
        for t in item.get("tags", [])[:3]
    )
    st.markdown(
        f"""
        <div class="menu-card-head">
            <div class="menu-emoji-badge">{item['emoji']}</div>
            <div class="menu-title-wrap">
                <div class="menu-item-name">{safe_name}</div>
                <div class="menu-item-cat">{safe_cat}</div>
            </div>
            <div class="menu-price-pill">${item['price']:.2f}</div>
        </div>
        <div class="menu-desc">{safe_desc}</div>
        <div class="menu-tags">{tags_html}</div>
        """,
        unsafe_allow_html=True,
    )


def render_pixel_cart_header(
    item_count: int,
    cart_total: float,
    balance: float,
    daily_remaining: float,
    anim_tick: int = 0,
) -> None:
    """Renders a retro pixel-art animated shopping cart header with pixel blocks."""
    is_active = item_count > 0
    svg_cls = "pixel-svg-active" if is_active else "pixel-svg-idle"
    wheel_cls = "pixel-wheel" if is_active else ""

    # Pixel blocks stacked inside the cart basket based on item count (up to 6 visible blocks)
    block_colors = ["#FACC15", "#4ADE80", "#F472B6", "#FB923C", "#A78BFA", "#38BDF8"]
    block_coords = [
        (5, 4),
        (8, 4),
        (11, 4),
        (6, 2),
        (9, 2),
        (12, 2),
    ]
    visible_blocks = min(item_count, len(block_coords))
    blocks_svg = ""
    for i in range(visible_blocks):
        bx, by = block_coords[i]
        color = block_colors[i % len(block_colors)]
        blocks_svg += f'<rect x="{bx}" y="{by}" width="2" height="2" fill="{color}" />'

    # Sparkle pixels when active
    sparkles_svg = ""
    if is_active:
        sparkles_svg = (
            '<rect class="pixel-spark" x="2" y="1" width="1" height="1" fill="#FACC15" />'
            '<rect class="pixel-spark" x="15" y="1" width="1" height="1" fill="#38BDF8" />'
        )

    # 10-block pixelated budget meter (cart_total relative to balance)
    total_blocks = 10
    ratio = min(1.0, cart_total / balance) if balance > 0 else (1.0 if cart_total > 0 else 0.0)
    filled_blocks = int(round(ratio * total_blocks))
    if cart_total > balance:
        fill_color = "#EF4444"
    elif cart_total > daily_remaining:
        fill_color = "#F59E0B"
    else:
        fill_color = "#4ADE80"

    meter_blocks = "".join(
        f'<div class="pixel-meter-block" style="background:{fill_color if i < filled_blocks else "#334155"};"></div>'
        for i in range(total_blocks)
    )

    status_text = (
        f"{item_count} ITEM{'S' if item_count != 1 else ''} • ${cart_total:.2f}"
        if is_active
        else "EMPTY • ADD ITEMS TO LOAD CART"
    )

    # Include anim_tick as an HTML comment so Streamlit refreshes the DOM node and retriggers pixelMaterialize
    st.markdown(
        f"""
        <!-- tick:{anim_tick} -->
        <div class="pixel-cart-box">
            <div class="pixel-cart-top">
                <div>
                    <div class="pixel-cart-title">👾 PIXEL CART</div>
                    <div class="pixel-cart-sub">{status_text}</div>
                </div>
                <svg class="{svg_cls}" width="72" height="54" viewBox="0 0 18 14" shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg">
                    {sparkles_svg}
                    {blocks_svg}
                    <!-- Handle -->
                    <rect x="1" y="3" width="2" height="1" fill="#94A3B8" />
                    <rect x="3" y="4" width="1" height="2" fill="#94A3B8" />
                    <!-- Basket -->
                    <rect x="4" y="6" width="11" height="1" fill="#38BDF8" />
                    <rect x="4" y="7" width="1" height="3" fill="#38BDF8" />
                    <rect x="14" y="7" width="1" height="2" fill="#38BDF8" />
                    <rect x="5" y="9" width="9" height="1" fill="#38BDF8" />
                    <!-- Grid inside basket -->
                    <rect x="7" y="7" width="1" height="2" fill="#0EA5E9" />
                    <rect x="10" y="7" width="1" height="2" fill="#0EA5E9" />
                    <!-- Wheels -->
                    <rect class="{wheel_cls}" x="6" y="11" width="2" height="2" fill="#F8FAFC" />
                    <rect class="{wheel_cls}" x="11" y="11" width="2" height="2" fill="#F8FAFC" />
                </svg>
            </div>
            <div class="pixel-meter-track" title="Cart share of current balance">
                {meter_blocks}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_daily_budget_card(
    daily_budget: float,
    spent_today: float,
    balance: float,
) -> None:
    remaining_today = round(daily_budget - spent_today, 2)
    days_left = int(balance // daily_budget) if daily_budget > 0 else 0

    if remaining_today < 0:
        card_cls = "over"
        pill_cls = "over"
        pill_text = f"OVER BY ${abs(remaining_today):.2f}"
    elif remaining_today <= daily_budget * 0.25:
        card_cls = "warn"
        pill_cls = "warn"
        pill_text = f"${remaining_today:.2f} LEFT TODAY"
    else:
        card_cls = ""
        pill_cls = ""
        pill_text = f"${remaining_today:.2f} LEFT TODAY"

    st.markdown(
        f"""
        <div class="daily-budget-card {card_cls}">
            <div class="daily-budget-header">
                <div class="daily-budget-title">📅 Daily Budget Manager</div>
                <div class="daily-budget-pill {pill_cls}">{pill_text}</div>
            </div>
            <div class="daily-budget-meta">
                Spent today: <strong>${spent_today:.2f}</strong> / <strong>${daily_budget:.2f}</strong> daily goal
                &nbsp;•&nbsp; At this daily rate, your <strong>${balance:.2f}</strong> balance lasts about
                <strong>{days_left} school day{'s' if days_left != 1 else ''}</strong>.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
