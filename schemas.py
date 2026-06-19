from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Contributions(BaseModel):
    user_id: int
    amount: float
    contribution_type: str
    contribution_date_dt: Any
    status: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadContributions(BaseModel):
    user_id: int
    amount: float
    contribution_type: str
    contribution_date_dt: Any
    status: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EmployeeProfiles(BaseModel):
    user_id: int
    full_name: str
    department: Optional[str]=None
    employee_code: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEmployeeProfiles(BaseModel):
    user_id: int
    full_name: str
    department: Optional[str]=None
    employee_code: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SavingsGoals(BaseModel):
    user_id: int
    target_amount: float
    current_amount: Optional[float]=None
    deadline_dt: Optional[Any]=None
    goal_label: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSavingsGoals(BaseModel):
    user_id: int
    target_amount: float
    current_amount: Optional[float]=None
    deadline_dt: Optional[Any]=None
    goal_label: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Transactions(BaseModel):
    user_id: int
    amount: float
    transaction_type: str
    reference_code: Optional[str]=None
    transaction_date_dt: Any
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadTransactions(BaseModel):
    user_id: int
    amount: float
    transaction_type: str
    reference_code: Optional[str]=None
    transaction_date_dt: Any
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostContributions(BaseModel):
    user_id: int = Field(...)
    amount: Any = Field(...)
    contribution_type: str = Field(..., max_length=50)
    contribution_date_dt: str = Field(..., max_length=100)
    status: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContributionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    amount: Any = Field(...)
    contribution_type: str = Field(..., max_length=50)
    contribution_date_dt: str = Field(..., max_length=100)
    status: Optional[str]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTransactions(BaseModel):
    user_id: int = Field(...)
    amount: Any = Field(...)
    transaction_type: str = Field(..., max_length=50)
    reference_code: Optional[str]=None
    transaction_date_dt: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    amount: Any = Field(...)
    transaction_type: str = Field(..., max_length=50)
    reference_code: Optional[str]=None
    transaction_date_dt: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEmployeeProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=255)
    department: Optional[str]=None
    employee_code: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEmployeeProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=255)
    department: Optional[str]=None
    employee_code: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSavingsGoals(BaseModel):
    user_id: Union[int, float] = Field(...)
    target_amount: Any = Field(...)
    current_amount: Optional[Any]=None
    deadline_dt: Optional[str]=None
    goal_label: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSavingsGoalsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    target_amount: Any = Field(...)
    current_amount: Optional[Any]=None
    deadline_dt: Optional[str]=None
    goal_label: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContributionsIdQueryParams(BaseModel):
    """Query parameter validation for get_contributions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContributionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_contributions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEmployeeProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_employee_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEmployeeProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_employee_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSavingsGoalsIdQueryParams(BaseModel):
    """Query parameter validation for get_savings_goals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSavingsGoalsIdQueryParams(BaseModel):
    """Query parameter validation for delete_savings_goals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
