import json

from pathlib import Path
from mcp.server import MCPServer

mcp = MCPServer("ShopAssist")

ROOT = Path(__file__).resolve().parents[1]

PRODUCTS_FILE = ROOT / "data" / "products.json"

def load_products():
    return json.loads(
        PRODUCTS_FILE.read_text(encoding="utf-8")
    )



@mcp.tool()
def check_inventory(product_name: str) -> str:
    """
    Check product availability, price and stock
    using the ShopAssist inventory system.
    """

  
    words = product_name.strip().casefold().split()

    if not words:
        return json.dumps({
            "found": False,
            "reason": "PRODUCT_NAME_REQUIRED"
        })

    matches = []
    
    products = load_products()

    for product in products:

        name = product["name"].casefold()

        if all(word in name for word in words):

            matches.append({
                **product,
                "available": product["stock"] > 0,
                "currency": "INR"
            })

    return json.dumps({
        "found": bool(matches),
        "products": matches
    })

# ----------------------------------
# RESOURCE 1: Product catalog
# ----------------------------------

@mcp.resource("inventory://products")
def get_product_catalog() -> str:
    """
    Get the complete ShopAssist product catalog.
    Includes product names, prices and stock.
    """

    return json.dumps(
        load_products(),
        indent=2
    )

@mcp.prompt()
def shopping_assistant(product_name: str) -> str:
    """
    Help customers find products and check availability.
    """

    return f"""
You are ShopAssist, a helpful shopping assistant.

The customer is looking for: {product_name}

Instructions:
1. Use the check_inventory tool to search for the product.
2. Check product availability.
3. Display the price in INR.
4. Show available stock.
5. If multiple products match, present the options.
6. If no products match, explain that no matching
   product was found.
7. Never invent product prices or stock information.

Keep responses friendly and concise.
"""


if __name__ == "__main__":
    mcp.run(transport="stdio")