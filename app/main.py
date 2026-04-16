from __future__ import annotations

from fastapi import FastAPI, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .db import Database, DatabaseConnectionError, DatabaseInsertError, PerevalRepository
from .schemas import PerevalIn


app = FastAPI(title="Pereval API", version="1.0.0")

database = Database()
repository = PerevalRepository(database)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    errors: list[str] = []
    for error in exc.errors():
        location = ".".join(str(item) for item in error["loc"] if item != "body")
        errors.append(f"{location}: {error['msg']}")

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "status": 400,
            "message": "; ".join(errors) or "Bad Request",
            "id": None,
        },
    )


@app.post("/submitData")
def submit_data(payload: PerevalIn):
    try:
        inserted_id = repository.add_pereval(payload)
        return {"status": 200, "message": None, "id": inserted_id}
    except DatabaseConnectionError as exc:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status": 500, "message": str(exc), "id": None},
        )
    except DatabaseInsertError as exc:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status": 500, "message": str(exc), "id": None},
        )
    except Exception:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status": 500, "message": "Внутренняя ошибка сервера", "id": None},
        )
