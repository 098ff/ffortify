from fastapi import FastAPI
from app.routes import router
from app.modules.scheduler import start_scheduler, shutdown_scheduler

app = FastAPI(
    title="FFortify Bot API",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

app.include_router(router)


@app.on_event("startup")
async def startup_event():
    try:
        from app.setup.database import ensure_indexes
        ensure_indexes()
    except Exception as e:
        print(f"⚠️ MongoDB index init error (non-critical): {e}")
    start_scheduler()
    # Initialize Rich Menus (version-aware: recreates if layout changed)
    try:
        from app.modules.rich_menu import initialize_rich_menus
        initialize_rich_menus()
    except Exception as e:
        print(f"⚠️ Rich Menu init error (non-critical): {e}")


@app.on_event("shutdown")
async def shutdown_event():
    shutdown_scheduler()