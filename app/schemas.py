from pydantic import BaseModel, field_validator


class UserCreate(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Name must be a non-empty string")
        return v.strip()


class UserResponse(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class GroupCreate(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Group name must be a non-empty string")
        return v.strip()


class GroupResponse(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class AddMemberRequest(BaseModel):
    user_id: int


class MemberResponse(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class ExpenseCreate(BaseModel):
    group_id: int
    paid_by: int
    amount: float
    description: str

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Amount must be greater than 0")
        return v

    @field_validator("description")
    @classmethod
    def description_must_not_be_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Description must be a non-empty string")
        return v.strip()


class ExpenseResponse(BaseModel):
    id: int
    group_id: int
    paid_by: int
    paid_by_name: str
    amount: float
    description: str
    created_at: str

    model_config = {"from_attributes": True}
