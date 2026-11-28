
from pymongo import MongoClient

# Create MongoDB connection
client = MongoClient("mongodb://localhost:27017/")

# Select database
db = client["retailiq"]

# Select products collection
products_collection = db["products"]
orders_collection = db["orders"]
# Users collection for registration and login
users_collection = db["users"]

# Ensure each email address is unique
users_collection.create_index("email", unique=True)

# Check connection
try:
    client.admin.command("ping")
    print("MongoDB connected successfully!")

except Exception as e:
    print("MongoDB connection error:", e)


# Insert sample products if collection is empty
products = [
    {
        "id": 1,
        "name": "Wireless Headphones",
        "category": "Electronics",
        "price": 1499,
        "image": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400"
    },
    {
        "id": 2,
        "name": "Smart Watch",
        "category": "Electronics",
        "price": 1999,
        "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400"
    },
    {
        "id": 3,
        "name": "Running Shoes",
        "category": "Fashion",
        "price": 1299,
        "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400"
    },
    {
        "id": 4,
        "name": "Travel Backpack",
        "category": "Accessories",
        "price": 899,
        "image": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400"
    },
    {
        "id": 5,
        "name": "Bluetooth Speaker",
        "category": "Electronics",
        "price": 1099,
        "image": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400"
    },
    {
        "id": 6,
        "name": "Cotton T-Shirt",
        "category": "Fashion",
        "price": 499,
        "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400"
    }
]

if products_collection.count_documents({}) == 0:
    products_collection.insert_many(products)
    print("Products inserted successfully!")

    # Update existing product images
for product in products:
    products_collection.update_one(
        {"id": product["id"]},
        {"$set": {"image": product["image"]}}
    )

print("Product images updated successfully!")
