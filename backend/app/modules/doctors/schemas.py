from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class DoctorCreate(BaseModel):
    email: EmailStr
    password: Annotated[str, StringConstraints(min_length=8, max_length=128)]
    first_name: Name
    last_name: Name
    specialization: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    license_number: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=50)]


class DoctorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    specialization: str
    license_number: str


class DoctorPage(BaseModel):
    items: list[DoctorRead]
    total: int
    page: int
    page_size: int