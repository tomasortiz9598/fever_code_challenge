from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from api.types import ErrorBody, Response

from .dependencies.db import start_db
from .exceptions import InvalidRequest
from .search.controller import router as search_router
from starlette.middleware.cors import CORSMiddleware

app = FastAPI()
app.include_router(
    search_router,
    prefix="/search",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content=Response(
            error=ErrorBody(
                code="internal_server_error",
                message="Unexpected error. Please try again later.",
            ),
        ).model_dump(),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content=Response(
            error=ErrorBody(
                code="invalid_request", message=str(exc.errors()[0]["msg"])
            ),
        ).model_dump(),
    )


@app.exception_handler(InvalidRequest)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content=Response(
            error=ErrorBody(code="invalid_request", message=exc.message),
        ).model_dump(),
    )


@app.get("/version")
async def get_version():
    return {"version": "1.0.0"}


@app.on_event("startup")
async def startup_event():
    print("startup_event")
    start_db()
