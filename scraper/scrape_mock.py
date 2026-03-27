import pandas as pd
import numpy as np
import json
import os

np.random.seed(42)

BRANDS = {
    "Safari": {"avg_price": 3800, "avg_rating": 4.2, "sentiment_bias": 0.65},
    "Skybags": {"avg_price": 2800, "avg_rating": 3.9, "sentiment_bias": 0.55},
    "American Tourister": {"avg_price": 4600, "avg_rating": 4.1, "sentiment_bias": 0.60},
    "VIP": {"avg_price": 3200, "avg_rating": 3.8, "sentiment_bias": 0.50},
    "Aristocrat": {"avg_price": 2400, "avg_rating": 3.7, "sentiment_bias": 0.48},
    "Nasher Miles": {"avg_price": 4200, "avg_rating": 4.4, "sentiment_bias": 0.75},
}

SIZES = ["Cabin (20\")", "Medium (24\")", "Large (28\")", "Set of 2", "Set of 3"]
COLORS = ["Black", "Navy Blue", "Red", "Grey", "Maroon", "Olive Green"]
MATERIALS = ["Polycarbonate", "ABS", "Polypropylene", "Nylon"]

POSITIVE_REVIEWS = [
    "Excellent build quality, very sturdy.",
    "Wheels are super smooth, glides effortlessly.",
    "Lightweight and spacious inside.",
    "Great locks, feels very secure.",
    "Beautiful design, got many compliments.",
    "Perfect for cabin travel, fits overhead bin.",
    "Very durable, survived rough handling at airport.",
    "Good value for money, highly recommend.",
    "Zippers are strong and smooth.",
    "Handle is comfortable and extends well.",
]

NEGATIVE_REVIEWS = [
    "Zipper broke after 3 trips, very disappointed.",
    "Wheels make a lot of noise on smooth floors.",
    "Handle got stuck after 2 months of use.",
    "The lock stopped working after first use.",
    "Plastic feels cheap, not worth the price.",
    "One wheel cracked after airport handling.",
    "Color faded quickly after washing.",
    "Too heavy even when empty.",
    "Zipper quality is poor, needs improvement.",
    "Build quality not matching the price.",
]

def generate_products():
    products = []
    pid = 1
    for brand, info in BRANDS.items():
        for i in range(12):
            size = np.random.choice(SIZES)
            color = np.random.choice(COLORS)
            material = np.random.choice(MATERIALS)
            list_price = int(info["avg_price"] * np.random.uniform(0.85, 1.3))
            discount = np.random.randint(10, 40)
            sell_price = int(list_price * (1 - discount / 100))
            rating = round(np.clip(np.random.normal(info["avg_rating"], 0.3), 1, 5), 1)
            review_count = np.random.randint(80, 3000)
            products.append({
                "product_id": f"P{pid:03d}",
                "brand": brand,
                "title": f"{brand} {material} {size} Trolley Bag - {color}",
                "size": size,
                "color": color,
                "material": material,
                "selling_price": sell_price,
                "list_price": list_price,
                "discount_pct": discount,
                "rating": rating,
                "review_count": review_count,
            })
            pid += 1
    return pd.DataFrame(products)

def generate_reviews(products_df):
    reviews = []
    rid = 1
    for _, product in products_df.iterrows():
        brand = product["brand"]
        bias = BRANDS[brand]["sentiment_bias"]
        n_reviews = np.random.randint(50, 80)
        for _ in range(n_reviews):
            is_positive = np.random.random() < bias
            if is_positive:
                text = np.random.choice(POSITIVE_REVIEWS)
                rating = np.random.randint(4, 6)
                sentiment = "positive"
            else:
                text = np.random.choice(NEGATIVE_REVIEWS)
                rating = np.random.randint(1, 4)
                sentiment = "negative"
            reviews.append({
                "review_id": f"R{rid:04d}",
                "product_id": product["product_id"],
                "brand": brand,
                "review_text": text,
                "review_rating": rating,
                "sentiment_label": sentiment,
            })
            rid += 1
    return pd.DataFrame(reviews)

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    print("Generating products...")
    products = generate_products()
    products.to_csv("data/products.csv", index=False)
    print(f"  {len(products)} products saved to data/products.csv")

    print("Generating reviews...")
    reviews = generate_reviews(products)
    reviews.to_csv("data/reviews.csv", index=False)
    print(f"  {len(reviews)} reviews saved to data/reviews.csv")
    print("Done!")