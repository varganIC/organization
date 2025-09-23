import uvicorn
from fastapi import Depends, FastAPI

from app import __version__
from app.api.routes.v1 import organizations
from app.api.security import require_api_key
from app.core.config import settings


app = FastAPI(title=settings.APP_NAME, version=__version__)

app.include_router(organizations.router, dependencies=[Depends(require_api_key)])


if __name__ == "__main__":
    uvicorn.run(app, host=settings.APP_HOST, port=settings.APP_PORT)
