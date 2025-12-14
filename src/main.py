from fastapi import FastAPI

app = FastAPI(
    title="Solvista Climate API",
    description="API for Climate Logging",
    version="1.0.0"
)


@app.get("/")
async def root():
    """Root endpoint - health check"""
    return {
        "status": "running",
        "message": "Solvista Climate API is operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
