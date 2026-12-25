from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class Policyholder(BaseModel):
    name: str = Field(min_length=2)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Coverage(BaseModel):
    kind: Literal["flood", "fire", "wind", "theft"]
    limit: float = Field(gt=0)
    deductible: float = Field(ge=0)


class Claim(BaseModel):
    claim_id: str = Field(pattern=r"^C-\d{4}$")
    policyholder: Policyholder
    coverage: Coverage
    loss_date: date
    amount: float = Field(gt=0)
    description: str = Field(min_length=5)

    @field_validator("loss_date")
    @classmethod
    def not_in_future(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("loss date is in the future")
        return value
