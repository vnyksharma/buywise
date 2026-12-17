
def score_deals(products):

    if not products:
        return []

    max_price = max(product["price"] for product in products)
    min_price = min(product["price"] for product in products)

    for product in products:

        # Price score: cheaper products get higher scores
        if max_price == min_price:
            price_score = 100
        else:
            price_score = (
                (max_price - product["price"])
                / (max_price - min_price)
            ) * 100

        # Rating score: convert 5-star rating to percentage
        rating_score = (product["rating"] / 5) * 100

        # Final weighted score
        final_score = (
            price_score * 0.60 +
            rating_score * 0.40
        )

        product["deal_score"] = round(final_score, 2)

    # Highest score first
    products.sort(
        key=lambda product: product["deal_score"],
        reverse=True
    )

    return products
