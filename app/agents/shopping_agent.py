from app.mcp_client import call_mcp_tool


async def shopping_agent(product_name: str | None):

    if not product_name:
        return "Which product are you looking for?"

    try:
        result = await call_mcp_tool(
            "check_inventory",
            {"product_name": product_name}
        )

    except Exception:
        return "I cannot verify inventory at the moment."

    if not result["found"]:
        return "I could not find that product."

    products = result["products"]

    if len(products) != 1:
        names = ", ".join(p["name"] for p in products)
        return f"Which of these products do you mean: {names}?"

    product = products[0]

    if product["available"]:

        return (
            f'{product["name"]} is available. '
            f'Price: ₹{product["price"]:,}. '
            f'Stock: {product["stock"]}.'
        )

    return f'{product["name"]} is currently out of stock.'