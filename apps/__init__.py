from fastapi.middleware.cors import CORSMiddleware
from apps.routers.routes import api_router 
from config import get_config
from fastapi import FastAPI

APP = None


def create_app(config="dev"):
    global APP
    conf = get_config(config=config)

    app = FastAPI(
        title = "APIs",
        description = "APIs for various services",
        version = '1.0 Beta',
        docs_url = "/docs",
        redoc_url = "/",
        debug = conf.DEBUG
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=conf.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router)
    APP = app

    return app,conf
