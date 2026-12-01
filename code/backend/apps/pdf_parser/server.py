from fastapi import FastAPI, APIRouter, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware import Middleware
from fastapi import UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from apps.pdf_parser.pdf_parse_handler import pdf_parsing_flow
from typing import List
import logging
from core.config import config

env = config.env


def process_pdf_in_background(data: dict):
    # Runs after the 202 reply has been sent. Errors cannot reach the caller any more, so they are logged here.
    try:
        pdf_parsing_flow(data)
    except Exception:
        logging.exception("PDF background processing failed: file_id=%s", data.get("file_id"))


def init_routers(app_: FastAPI) -> None:
    @app_.post(f"/{env}/parse/pdf")
    # plain def (not async): the background work waits on SAP Document AI with time.sleep. FastAPI runs
    # background tasks of a plain def endpoint in a worker thread, so the reply goes out first and other requests are not blocked
    def upload_pdf(data: dict, background_tasks: BackgroundTasks):
        file_id = data.get("file_id")
        if not file_id:
            return JSONResponse(status_code=400, content={"message": "file_id is required", "data": None})
        background_tasks.add_task(process_pdf_in_background, data)
        logging.info("PDF accepted for background processing: file_id=%s", file_id)
        return JSONResponse(
            status_code=202,
            content={"message": "File accepted for processing", "data": {"file_id": file_id}},
        )
    
    
def make_middleware() -> list[Middleware]:
    middleware = [
        Middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        ),
    ]
    return middleware  

def create_app() -> FastAPI:
    app_ = FastAPI(
        title="PDF Parsing",
        description="Parse PDF PO templates",
        version="1.0.0",
        dependencies=[],
        middleware=make_middleware(),
    )
    
    init_routers(app_=app_)
    return app_


app = create_app()  
        