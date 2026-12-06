from pydantic import BaseModel
from typing import Generic, TypeVar, List, Optional

T = TypeVar("T")

class Result(BaseModel, Generic[T]):
    code: int = 200
    message: str = "success"
    data: Optional[T] = None

class PageResult(BaseModel, Generic[T]):
    total: int
    pages: int
    pageNum: int
    pageSize: int
    list: List[T]

class PageParams(BaseModel):
    pageNum: int = 1
    pageSize: int = 20
