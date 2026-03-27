import streamlit as st
import json
import pandas as pd

st.set_page_config(
    page_title="Luggage Intelligence Dashboard",
    page_icon="🧳",
    layout="wide",
)

@st.cache_data
def load_data():
    with open("data/analyzed.json") as f:
        analyzed = json.load(f)
    products_df = pd.read_csv("data/products.csv")
    reviews_df = pd.read_csv("data/reviews.csv")
    return analyzed, products_df, reviews_df

analyzed, products_df, reviews_df = load_data()
brands_data = analyzed["brands"]
products_data = analyzed["products"]

# ── Sidebar filters ──────────────────────────────────────────
st.sidebar.title("🔍 Filters")
all_brands = list(brands_data.keys())
selected_brands = st.sidebar.multiselect(
    "Select Brands", all_brands, default=all_brands
)
min_rating = st.sidebar.slider("Minimum Rating", 1.0, 5.0, 3.5, 0.1)
price_min, price_max = st.sidebar.slider(
    "Price Range (₹)", 500, 10000, (500, 10000), 100
)

# ── Header ────────────────────────────────────────────────────
st.title("🧳 Luggage Brand Intelligence Dashboard")
st.caption("Amazon India · Competitive analysis across 6 major luggage brands")
st.divider()

# ── Overview KPI cards ────────────────────────────────────────
filtered_brands = {
    k: v for k, v in brands_data.items() if k in selected_brands
}

total_products = sum(
    1 for p in products_data if p["brand"] in selected_brands
)
total_reviews = sum(v["review_count"] for v in filtered_brands.values())
avg_sentiment = round(
    sum(v["sentiment_score"] for v in filtered_brands.values()) / len(filtered_brands), 1
) if filtered_brands else 0
best_brand = max(filtered_brands, key=lambda x: filtered_brands[x]["sentiment_score"]) if filtered_brands else "-"

c1, c2, c3, c4 = st.columns(4)
c1.metric("Brands Tracked", len(filtered_brands))
c2.metric("Products Analysed", total_products)
c3.metric("Reviews Analysed", f"{total_reviews:,}")
c4.metric("Top Sentiment Brand", best_brand)

st.divider()

# ── Navigation tabs ───────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Brand Comparison",
    "🔍 Product Drilldown",
    "🧩 Aspect Analysis",
    "🤖 Agent Insights",
])

# ════════════════════════════════════════════════════════════════
# TAB 1 — Brand Comparison
# ════════════════════════════════════════════════════════════════
with tab1:
    import plotly.express as px
    import plotly.graph_objects as go

    st.subheader("Brand Comparison")

    rows = []
    for brand, info in filtered_brands.items():
        rows.append({
            "Brand": brand,
            "Avg Price (₹)": info["avg_price"],
            "Avg Discount (%)": info["avg_discount"],
            "Avg Rating": info["avg_rating"],
            "Sentiment Score": info["sentiment_score"],
            "Reviews": info["review_count"],
        })
    df = pd.DataFrame(rows)

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            df.sort_values("Avg Price (₹)", ascending=False),
            x="Brand", y="Avg Price (₹)",
            color="Brand", title="Average Selling Price by Brand",
            text="Avg Price (₹)",
        )
        fig.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside")
        fig.update_layout(showlegend=False, height=380)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.bar(
            df.sort_values("Avg Discount (%)", ascending=False),
            x="Brand", y="Avg Discount (%)",
            color="Brand", title="Average Discount % by Brand",
            text="Avg Discount (%)",
        )
        fig2.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig2.update_layout(showlegend=False, height=380)
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        fig3 = px.scatter(
            df, x="Avg Discount (%)", y="Sentiment Score",
            size="Reviews", color="Brand", text="Brand",
            title="Sentiment Score vs Discount % (bubble = review count)",
            height=400,
        )
        fig3.update_traces(textposition="top center")
        fig3.update_layout(showlegend=False)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        fig4 = px.scatter(
            df, x="Avg Price (₹)", y="Sentiment Score",
            size="Reviews", color="Brand", text="Brand",
            title="Sentiment Score vs Price (bubble = review count)",
            height=400,
        )
        fig4.update_traces(textposition="top center")
        fig4.update_layout(showlegend=False)
        st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Brand Scorecard")
    scorecard = df.copy()
    scorecard["Avg Price (₹)"] = scorecard["Avg Price (₹)"].apply(lambda x: f"₹{x:,}")
    scorecard["Avg Discount (%)"] = scorecard["Avg Discount (%)"].apply(lambda x: f"{x}%")
    scorecard["Sentiment Score"] = scorecard["Sentiment Score"].apply(lambda x: f"{x}%")

    for _, row in df.iterrows():
        brand = row["Brand"]
        info = filtered_brands[brand]
        pros = ", ".join(info["top_pros"]) if info["top_pros"] else "—"
        cons = ", ".join(info["top_cons"]) if info["top_cons"] else "—"
        scorecard.loc[scorecard["Brand"] == brand, "Top Pros"] = pros
        scorecard.loc[scorecard["Brand"] == brand, "Top Cons"] = cons
        if info["anomaly"]:
            scorecard.loc[scorecard["Brand"] == brand, "⚠ Anomaly"] = info["anomaly"]
        else:
            scorecard.loc[scorecard["Brand"] == brand, "⚠ Anomaly"] = ""

    st.dataframe(scorecard, use_container_width=True, hide_index=True)

# ════════════════════════════════════════════════════════════════
# TAB 2 — Product Drilldown
# ════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("Product Drilldown")

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        brand_filter = st.selectbox("Brand", ["All"] + list(selected_brands))
    with col_b:
        size_options = list(products_df["size"].unique())
        size_filter = st.selectbox("Size", ["All"] + size_options)
    with col_c:
        sort_by = st.selectbox("Sort by", ["sentiment_score", "rating", "selling_price", "discount_pct"])

    filtered_products = [
        p for p in products_data
        if p["brand"] in selected_brands
        and p["rating"] >= min_rating
        and price_min <= p["selling_price"] <= price_max
        and (brand_filter == "All" or p["brand"] == brand_filter)
        and (size_filter == "All" or p["size"] == size_filter)
    ]
    filtered_products.sort(key=lambda x: x.get(sort_by, 0), reverse=True)

    st.caption(f"Showing {len(filtered_products)} products")

    for p in filtered_products[:20]:
        with st.expander(f"**{p['title']}** — ₹{p['selling_price']:,}  |  ★ {p['rating']}  |  Sentiment: {p['sentiment_score']}%"):
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Selling Price", f"₹{p['selling_price']:,}")
            c2.metric("List Price", f"₹{p['list_price']:,}")
            c3.metric("Discount", f"{p['discount_pct']}%")
            c4.metric("Rating", f"★ {p['rating']}")

            col_pros, col_cons = st.columns(2)
            with col_pros:
                st.success("**Top Praise**\n\n" + "\n\n".join(f"✓ {t}" for t in p["top_pros"]) if p["top_pros"] else "No data")
            with col_cons:
                st.error("**Top Complaints**\n\n" + "\n\n".join(f"✗ {t}" for t in p["top_cons"]) if p["top_cons"] else "No data")

# ════════════════════════════════════════════════════════════════
# TAB 3 — Aspect Analysis
# ════════════════════════════════════════════════════════════════
with tab3:
    import plotly.graph_objects as go

    st.subheader("Aspect-Level Sentiment Analysis")
    st.caption("How each brand scores on specific product aspects: wheels, zipper, handle, material, durability, size")

    aspects = ["wheels", "zipper", "handle", "material", "durability", "size"]

    fig = go.Figure()
    for brand, info in filtered_brands.items():
        scores = [info["aspect_scores"].get(a, 50) for a in aspects]
        fig.add_trace(go.Scatterpolar(
            r=scores, theta=aspects, fill="toself", name=brand
        ))

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        title="Radar Chart — Aspect Sentiment per Brand",
        height=500,
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Aspect Scores Table")
    aspect_rows = []
    for brand, info in filtered_brands.items():
        row = {"Brand": brand}
        for a in aspects:
            row[a.capitalize()] = f"{info['aspect_scores'].get(a, 50)}%"
        aspect_rows.append(row)
    st.dataframe(pd.DataFrame(aspect_rows), use_container_width=True, hide_index=True)

# ════════════════════════════════════════════════════════════════
# TAB 4 — Agent Insights
# ════════════════════════════════════════════════════════════════
with tab4:
    st.subheader("🤖 Agent Insights")
    st.caption("Auto-generated non-obvious conclusions from the data")

    rows = []
    for brand, info in filtered_brands.items():
        rows.append({
            "brand": brand,
            "sentiment": info["sentiment_score"],
            "price": info["avg_price"],
            "discount": info["avg_discount"],
            "rating": info["avg_rating"],
            "anomaly": info["anomaly"],
        })
    df_insights = pd.DataFrame(rows)

    insights = []

    best_value = df_insights.loc[
        (df_insights["sentiment"] / (df_insights["price"] / 1000)).idxmax(), "brand"
    ]
    insights.append(f"💡 **{best_value}** offers the best sentiment-per-rupee — strongest value-for-money brand.")

    high_discount = df_insights[df_insights["discount"] > df_insights["discount"].mean()]
    if not high_discount.empty:
        names = ", ".join(high_discount["brand"].tolist())
        insights.append(f"📉 **{names}** discount above average — may signal weaker organic demand or excess inventory.")

    corr = df_insights["discount"].corr(df_insights["rating"])
    if corr < -0.3:
        insights.append(f"📊 Negative correlation ({corr:.2f}) between discount % and rating — brands that discount more tend to rate lower.")

    premium = df_insights[df_insights["price"] > df_insights["price"].mean()]
    if not premium.empty:
        avg_sent_premium = premium["sentiment"].mean()
        avg_sent_value = df_insights[df_insights["price"] <= df_insights["price"].mean()]["sentiment"].mean()
        if avg_sent_premium > avg_sent_value:
            insights.append(f"💎 Premium-priced brands score higher sentiment ({avg_sent_premium:.1f}%) vs value brands ({avg_sent_value:.1f}%) — customers feel premium pricing is justified.")
        else:
            insights.append(f"⚠️ Premium-priced brands do NOT score higher sentiment — value brands are punching above their weight.")

    anomalies = [(b, i["anomaly"]) for b, i in filtered_brands.items() if i["anomaly"]]
    for brand, anomaly in anomalies:
        insights.append(f"🚨 **{brand}**: {anomaly}")

    winner = df_insights.loc[df_insights["sentiment"].idxmax(), "brand"]
    winner_discount = df_insights.loc[df_insights["sentiment"].idxmax(), "discount"]
    insights.append(f"🏆 **{winner}** leads on sentiment with only {winner_discount:.1f}% avg discount — winning on product quality, not price cuts.")

    for i, insight in enumerate(insights, 1):
        st.info(f"**Insight {i}:** {insight}")