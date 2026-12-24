from fastapi import FastAPI

app1 = FastAPI(
    title="My FastAPI Application",
    description="This is a sample FastAPI application.",
    version="1.0.0",
)


@app1.get(
    "/health",
    summary="Health Check",
    description="Check the health status of the application.",
)
def health_check():
    return {"application": "ShopAssist AI", "status": "UP"}
