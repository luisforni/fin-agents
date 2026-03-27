from pydantic import BaseModel


class ErrorDetail(BaseModel):
    field: str | None = None
    message: str


class ErrorResponse(BaseModel):
    error: str
    detail: list[ErrorDetail] | str | None = None
    correlation_id: str | None = None
