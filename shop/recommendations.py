

from database import products_collection, orders_collection


# -----------------------------------
# 1. GENERAL POPULAR PRODUCTS
# -----------------------------------

def get_recommended_products(top_n=4):

    pipeline = [
        {"$unwind": "$items"},
        {
            "$group": {
                "_id": "$items.product_id",
                "total_quantity": {
                    "$sum": "$items.quantity"
                }
            }
        },
        {"$sort": {"total_quantity": -1}},
        {"$limit": top_n}
    ]

    popular_products = list(
        orders_collection.aggregate(pipeline)
    )

    recommended_products = []

    for item in popular_products:

        product = products_collection.find_one(
            {"id": item["_id"]},
            {"_id": 0}
        )

        if product:
            product["total_quantity"] = item["total_quantity"]
            recommended_products.append(product)

    if not recommended_products:
        recommended_products = list(
            products_collection.find(
                {},
                {"_id": 0}
            ).limit(top_n)
        )

    return recommended_products


# -----------------------------------
# 2. PERSONALIZED RECOMMENDATIONS
# -----------------------------------

def get_personalized_products(customer_email, top_n=4):

    if not customer_email:
        return get_recommended_products(top_n)

    # Find customer's previous orders
    customer_orders = list(
        orders_collection.find({"email": customer_email})
    )

    if not customer_orders:
        return get_recommended_products(top_n)

    purchased_ids = set()
    purchased_categories = set()

    # Identify purchased products and categories
    for order in customer_orders:

        for item in order.get("items", []):

            purchased_ids.add(item.get("product_id"))

            if item.get("category"):
                purchased_categories.add(item["category"])

    if not purchased_categories:
        return get_recommended_products(top_n)

    # Find products from previously purchased categories
    candidates = list(
        products_collection.find(
            {
                "category": {"$in": list(purchased_categories)},
                "id": {"$nin": list(purchased_ids)}
            },
            {"_id": 0}
        )
    )

    if not candidates:
        return get_recommended_products(top_n)

    # Calculate purchase popularity
    pipeline = [
        {"$unwind": "$items"},
        {
            "$group": {
                "_id": "$items.product_id",
                "total_quantity": {
                    "$sum": "$items.quantity"
                }
            }
        }
    ]

    popularity = {
        item["_id"]: item["total_quantity"]
        for item in orders_collection.aggregate(pipeline)
    }

    # Rank candidates by popularity
    for product in candidates:
        product["total_quantity"] = popularity.get(
            product["id"], 0
        )

    candidates.sort(
        key=lambda product: product["total_quantity"],
        reverse=True
    )

    return candidates[:top_n]
