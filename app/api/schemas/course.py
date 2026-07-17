from pydantic import BaseModel


class CourseOut(BaseModel):
    name: str
    lat: float | None = None
    lon: float | None = None
