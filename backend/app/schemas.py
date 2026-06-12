from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

from .constants import VALID_STATUSES


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6)


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    role: str
    is_active: bool
    must_change_password: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    username: str
    full_name: str = ""
    password: str = Field(min_length=6)
    role: str = "viewer"
    is_active: bool = True


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class ResetPasswordRequest(BaseModel):
    new_password: str = Field(min_length=6)


class PersonBase(BaseModel):
    stt: Optional[int] = None
    name: str
    class_name: str
    tick_count: int = 0
    status: str = "Sẵn sàng"
    note: str = ""

    @field_validator("status")
    @classmethod
    def validate_status(cls, value):
        if value not in VALID_STATUSES:
            raise ValueError("Trạng thái không hợp lệ")
        return value


class PersonCreate(PersonBase):
    pass


class PersonUpdate(PersonBase):
    pass


class PersonOut(PersonBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PeopleList(BaseModel):
    items: List[PersonOut]
    total: int
    page: int
    page_size: int


class StatusPatch(BaseModel):
    status: str

    @field_validator("status")
    @classmethod
    def validate_status(cls, value):
        if value not in VALID_STATUSES:
            raise ValueError("Trạng thái không hợp lệ")
        return value


class TickPatch(BaseModel):
    tick_count: int = Field(ge=0)


class AssignmentPreviewRequest(BaseModel):
    mission_name: str = ""
    mission_type: str = "Công tác thường"
    number_of_people: int = Field(gt=0)
    tick_value: int = Field(default=1, gt=0)
    class_names: List[str] = ["Tất cả"]
    avoid_last_assigned: bool = True
    ignore_unavailable_notes: bool = True


class AssignmentConfirmRequest(BaseModel):
    mission_name: str
    mission_type: str
    tick_value: int = Field(default=1, gt=0)
    selected_person_ids: List[int]
    note: str = ""


class HistoryOut(BaseModel):
    assigned_at: datetime
    mission_name: str
    mission_type: str
    person_name: str
    class_name: str
    tick_before: int
    tick_after: int
    created_by_username: str = ""


class AdminPasswordRequest(BaseModel):
    password: str


class ClassStats(BaseModel):
    class_name: str
    total_people: int
    total_ticks: int
    avg_tick: float
    most_person: str
    least_person: str
