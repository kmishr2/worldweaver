from fastapi import FastAPI

app = FastAPI(
    title="WorldWeaver API",
    description="Backend API for the WorldWeaver AI world-building app.",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "worldweaver-api"}

