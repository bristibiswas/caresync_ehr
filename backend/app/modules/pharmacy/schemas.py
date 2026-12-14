from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]


class MedicineCreate(BaseModel):
    name: Text
    strength: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
    form: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=30)]


class MedicineRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    strength: str
    form: str


class MedicinePage(BaseModel):
    items: list[MedicineRead]
    total: int
    page: int
    page_size: int