import pandas as pd
import numpy as np
import json
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

ASPECT_KEYWORDS = {
    "wheels":    ["wheel", "wheels", "rolling", "rolls", "glides", "spinners"],
    "zipper":    ["zipper", "zip", "zippers", "zips"],
    "handle":    ["handle", "handles", "grip", "telescopic", "extends"],
    "material":  ["plastic", "polycarbonate", "abs", "material", "build", "quality", "sturdy", "cheap"],
    "durability":["durable", "durability", "broke", "cracked", "broken", "lasted", "survived"],
    "size":      ["spacious", "capacity", "fits", "size", "lightweight", "heavy", "weight"],
}

def get_sentiment_score(text):
    score = analyzer.polarity_scores(str(text))
    compound = score["compound"]
    normalized = round((compound + 1) / 2 * 100, 1)
    return compound, normalized

def get_aspect_sentiments(reviews_df):
    aspects = {a: {"positive": 0, "negative": 0, "total": 0} for a in ASPECT_KEYWORDS}
    for text in reviews_df["review_text"]:
        text_lower = str(text).lower()
        compound, _ = get_sentiment_score(text)
        for aspect, keywords in ASPECT_KEYWORDS.items():
            if any(kw in text_lower for kw in keywords):
                aspects[aspect]["total"] += 1
                if compound >= 0.05:
                    aspects[aspect]["positive"] += 1
                elif compound <= -0.05:
                    aspects[aspect]["negative"] += 1
    result = {}
    for aspect, counts in aspects.items():
        if counts["total"] > 0:
            result[aspect] = round(counts["positive"] / counts["total"] * 100, 1)
        else:
            result[aspect] = 50.0
    return result

def get_top_themes(reviews_df, sentiment="positive", n=3):
    if sentiment == "positive":
        subset = reviews_df[reviews_df["sentiment_label"] == "positive"]
    else:
        subset = reviews_df[reviews_df["sentiment_label"] == "negative"]

    all_text = " ".join(subset["review_text"].str.lower())
    theme_map = {
        "smooth wheels":    ["wheel", "rolling", "glides"],
        "good build":       ["sturdy", "durable", "build"],
        "lightweight":      ["lightweight", "light"],
        "spacious":         ["spacious", "capacity", "fits"],
        "great locks":      ["lock", "secure"],
        "zipper quality":   ["zipper", "zip"],
        "handle comfort":   ["handle", "grip"],
        "value for money":  ["value", "worth", "recommend"],
        "poor zipper":      ["zipper broke", "zipper quality", "poor zipper"],
        "wheel noise":      ["noise", "noisy"],
        "cheap plastic":    ["cheap", "plastic feels"],
        "handle issue":     ["handle got", "handle stuck"],
        "lock problem":     ["lock stopped", "lock broke"],
    }
    found = []
    for theme, keywords in theme_map.items():
        if any(kw in all_text for kw in keywords):
            found.append(theme)
        if len(found) == n:
            break
    return found

def analyze_all():
    products = pd.read_csv("data/products.csv")
    reviews = pd.read_csv("data/reviews.csv")

    print("Running sentiment analysis...")

    brand_data = {}
    for brand in products["brand"].unique():
        brand_reviews = reviews[reviews["brand"] == brand]
        brand_products = products[products["brand"] == brand]

        scores = brand_reviews["review_text"].apply(
            lambda x: get_sentiment_score(x)[1]
        )
        sentiment_score = round(scores.mean(), 1)

        aspect_scores = get_aspect_sentiments(brand_reviews)
        top_pros = get_top_themes(brand_reviews, "positive", 3)
        top_cons = get_top_themes(brand_reviews, "negative", 3)

        avg_price = round(brand_products["selling_price"].mean(), 0)
        avg_discount = round(brand_products["discount_pct"].mean(), 1)
        avg_rating = round(brand_products["rating"].mean(), 2)
        review_count = len(brand_reviews)

        anomaly = None
        if avg_rating >= 4.0 and sentiment_score < 55:
            anomaly = "High rating but low sentiment — possible fake reviews"
        elif avg_rating < 3.8 and sentiment_score > 65:
            anomaly = "Low rating but positive reviews — pricing issue likely"

        brand_data[brand] = {
            "sentiment_score": sentiment_score,
            "avg_price": int(avg_price),
            "avg_discount": avg_discount,
            "avg_rating": avg_rating,
            "review_count": review_count,
            "aspect_scores": aspect_scores,
            "top_pros": top_pros,
            "top_cons": top_cons,
            "anomaly": anomaly,
        }
        print(f"  {brand}: sentiment={sentiment_score}%")

    product_data = []
    for _, row in products.iterrows():
        p_reviews = reviews[reviews["product_id"] == row["product_id"]]
        if len(p_reviews) == 0:
            continue
        scores = p_reviews["review_text"].apply(lambda x: get_sentiment_score(x)[1])
        product_data.append({
            **row.to_dict(),
            "sentiment_score": round(scores.mean(), 1),
            "total_reviews": len(p_reviews),
            "top_pros": get_top_themes(p_reviews, "positive", 3),
            "top_cons": get_top_themes(p_reviews, "negative", 3),
        })

    output = {
        "brands": brand_data,
        "products": product_data,
    }

    with open("data/analyzed.json", "w") as f:
        json.dump(output, f, indent=2)

    print("Saved to data/analyzed.json")

if __name__ == "__main__":
    analyze_all()