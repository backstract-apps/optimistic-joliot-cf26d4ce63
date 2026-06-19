from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_contributions(
    request: Request,
    db: Session,
):

    query = db.query(models.Contributions)

    contributions_all = query.all()
    contributions_all = (
        [new_data.to_dict() for new_data in contributions_all]
        if contributions_all
        else contributions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contributions_all": contributions_all},
    }
    return res


async def get_employee_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.EmployeeProfiles)

    employee_profiles_all = query.all()
    employee_profiles_all = (
        [new_data.to_dict() for new_data in employee_profiles_all]
        if employee_profiles_all
        else employee_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employee_profiles_all": employee_profiles_all},
    }
    return res


async def get_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.Transactions)

    transactions_all = query.all()
    transactions_all = (
        [new_data.to_dict() for new_data in transactions_all]
        if transactions_all
        else transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_all": transactions_all},
    }
    return res


async def get_savings_goals(
    request: Request,
    db: Session,
):

    query = db.query(models.SavingsGoals)

    savings_goals_all = query.all()
    savings_goals_all = (
        [new_data.to_dict() for new_data in savings_goals_all]
        if savings_goals_all
        else savings_goals_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"savings_goals_all": savings_goals_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzYW5hc2FkaWsyMDA2QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjgwNGNlNzkyMWI3NDRlNjlhMGMyOWIwMDljNTc1ZmNjIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlNhZGlrQmFzaGEiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODI0NTc1MjUsICJleHBpcnlfdGltZSI6IDE3ODI0NTc1MjV9HDE8JME6p5O6v8BvYuaTWDi8VUWUPqWsLNCPeLO4_DrwFtJ-8FrRNsTVrvVl6IkFOP0CVepXf7Y0syu_lJISBA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_74d9607f04ef4ef09ffcbec050af05aa",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """MJ27sSENgVZBYTU_tSexTaW-B8zF-UNwdqkjP50x4fY="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """MJ27sSENgVZBYTU_tSexTaW-B8zF-UNwdqkjP50x4fY="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_contributions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Contributions)
    query = query.filter(and_(models.Contributions.id == id))

    contributions_one = query.first()

    contributions_one = (
        (
            contributions_one.to_dict()
            if hasattr(contributions_one, "to_dict")
            else vars(contributions_one)
        )
        if contributions_one
        else contributions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contributions_one": contributions_one},
    }
    return res


async def post_contributions(
    request: Request,
    db: Session,
    raw_data: schemas.PostContributions,
):
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    contribution_type: str = raw_data.contribution_type
    contribution_date_dt: str = convert_to_datetime(raw_data.contribution_date_dt)
    status: str = raw_data.status
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "amount": amount,
        "status": status,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "contribution_type": contribution_type,
        "contribution_date_dt": contribution_date_dt,
    }
    new_contributions = models.Contributions(**record_to_be_added)
    db.add(new_contributions)
    db.commit()
    db.refresh(new_contributions)
    contributions_inserted_record = new_contributions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contributions_inserted_record": contributions_inserted_record},
    }
    return res


async def put_contributions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContributionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    contribution_type: str = raw_data.contribution_type
    contribution_date_dt: str = convert_to_datetime(raw_data.contribution_date_dt)
    status: str = raw_data.status
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Contributions)
    query = query.filter(and_(models.Contributions.id == id))
    contributions_edited_record = query.first()

    if contributions_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "amount": amount,
            "status": status,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "contribution_type": contribution_type,
            "contribution_date_dt": contribution_date_dt,
        }.items():
            setattr(contributions_edited_record, key, value)

        db.commit()

        db.refresh(contributions_edited_record)

        contributions_edited_record = (
            contributions_edited_record.to_dict()
            if hasattr(contributions_edited_record, "to_dict")
            else vars(contributions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contributions_edited_record": contributions_edited_record},
    }
    return res


async def delete_contributions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Contributions)
    query = query.filter(and_(models.Contributions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        contributions_deleted = record_to_delete.to_dict()
    else:
        contributions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contributions_deleted": contributions_deleted},
    }
    return res


async def get_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Transactions)
    query = query.filter(and_(models.Transactions.id == id))

    transactions_one = query.first()

    transactions_one = (
        (
            transactions_one.to_dict()
            if hasattr(transactions_one, "to_dict")
            else vars(transactions_one)
        )
        if transactions_one
        else transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_one": transactions_one},
    }
    return res


async def post_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostTransactions,
):
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    transaction_type: str = raw_data.transaction_type
    reference_code: str = raw_data.reference_code
    transaction_date_dt: str = convert_to_datetime(raw_data.transaction_date_dt)
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "user_id": user_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "reference_code": reference_code,
        "transaction_type": transaction_type,
        "transaction_date_dt": transaction_date_dt,
    }
    new_transactions = models.Transactions(**record_to_be_added)
    db.add(new_transactions)
    db.commit()
    db.refresh(new_transactions)
    transactions_inserted_record = new_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_inserted_record": transactions_inserted_record},
    }
    return res


async def put_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTransactionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    amount: float = raw_data.amount
    transaction_type: str = raw_data.transaction_type
    reference_code: str = raw_data.reference_code
    transaction_date_dt: str = convert_to_datetime(raw_data.transaction_date_dt)
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Transactions)
    query = query.filter(and_(models.Transactions.id == id))
    transactions_edited_record = query.first()

    if transactions_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "user_id": user_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "reference_code": reference_code,
            "transaction_type": transaction_type,
            "transaction_date_dt": transaction_date_dt,
        }.items():
            setattr(transactions_edited_record, key, value)

        db.commit()

        db.refresh(transactions_edited_record)

        transactions_edited_record = (
            transactions_edited_record.to_dict()
            if hasattr(transactions_edited_record, "to_dict")
            else vars(transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_edited_record": transactions_edited_record},
    }
    return res


async def delete_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Transactions)
    query = query.filter(and_(models.Transactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        transactions_deleted = record_to_delete.to_dict()
    else:
        transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_deleted": transactions_deleted},
    }
    return res


async def get_employee_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EmployeeProfiles)
    query = query.filter(and_(models.EmployeeProfiles.id == id))

    employee_profiles_one = query.first()

    employee_profiles_one = (
        (
            employee_profiles_one.to_dict()
            if hasattr(employee_profiles_one, "to_dict")
            else vars(employee_profiles_one)
        )
        if employee_profiles_one
        else employee_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employee_profiles_one": employee_profiles_one},
    }
    return res


async def post_employee_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostEmployeeProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    department: str = raw_data.department
    employee_code: str = raw_data.employee_code
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "full_name": full_name,
        "department": department,
        "created_at_dt": created_at_dt,
        "employee_code": employee_code,
        "updated_at_dt": updated_at_dt,
    }
    new_employee_profiles = models.EmployeeProfiles(**record_to_be_added)
    db.add(new_employee_profiles)
    db.commit()
    db.refresh(new_employee_profiles)
    employee_profiles_inserted_record = new_employee_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "employee_profiles_inserted_record": employee_profiles_inserted_record
        },
    }
    return res


async def put_employee_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEmployeeProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    department: str = raw_data.department
    employee_code: str = raw_data.employee_code
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.EmployeeProfiles)
    query = query.filter(and_(models.EmployeeProfiles.id == id))
    employee_profiles_edited_record = query.first()

    if employee_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "full_name": full_name,
            "department": department,
            "created_at_dt": created_at_dt,
            "employee_code": employee_code,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(employee_profiles_edited_record, key, value)

        db.commit()

        db.refresh(employee_profiles_edited_record)

        employee_profiles_edited_record = (
            employee_profiles_edited_record.to_dict()
            if hasattr(employee_profiles_edited_record, "to_dict")
            else vars(employee_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employee_profiles_edited_record": employee_profiles_edited_record},
    }
    return res


async def delete_employee_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EmployeeProfiles)
    query = query.filter(and_(models.EmployeeProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        employee_profiles_deleted = record_to_delete.to_dict()
    else:
        employee_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employee_profiles_deleted": employee_profiles_deleted},
    }
    return res


async def get_savings_goals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavingsGoals)
    query = query.filter(and_(models.SavingsGoals.id == id))

    savings_goals_one = query.first()

    savings_goals_one = (
        (
            savings_goals_one.to_dict()
            if hasattr(savings_goals_one, "to_dict")
            else vars(savings_goals_one)
        )
        if savings_goals_one
        else savings_goals_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"savings_goals_one": savings_goals_one},
    }
    return res


async def post_savings_goals(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavingsGoals,
):
    user_id: Union[int, float] = raw_data.user_id
    target_amount: float = raw_data.target_amount
    current_amount: float = raw_data.current_amount
    deadline_dt: str = convert_to_datetime(raw_data.deadline_dt)
    goal_label: str = raw_data.goal_label
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "goal_label": goal_label,
        "deadline_dt": deadline_dt,
        "created_at_dt": created_at_dt,
        "target_amount": target_amount,
        "updated_at_dt": updated_at_dt,
        "current_amount": current_amount,
    }
    new_savings_goals = models.SavingsGoals(**record_to_be_added)
    db.add(new_savings_goals)
    db.commit()
    db.refresh(new_savings_goals)
    savings_goals_inserted_record = new_savings_goals.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"savings_goals_inserted_record": savings_goals_inserted_record},
    }
    return res


async def put_savings_goals_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSavingsGoalsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    target_amount: float = raw_data.target_amount
    current_amount: float = raw_data.current_amount
    deadline_dt: str = convert_to_datetime(raw_data.deadline_dt)
    goal_label: str = raw_data.goal_label
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SavingsGoals)
    query = query.filter(and_(models.SavingsGoals.id == id))
    savings_goals_edited_record = query.first()

    if savings_goals_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "goal_label": goal_label,
            "deadline_dt": deadline_dt,
            "created_at_dt": created_at_dt,
            "target_amount": target_amount,
            "updated_at_dt": updated_at_dt,
            "current_amount": current_amount,
        }.items():
            setattr(savings_goals_edited_record, key, value)

        db.commit()

        db.refresh(savings_goals_edited_record)

        savings_goals_edited_record = (
            savings_goals_edited_record.to_dict()
            if hasattr(savings_goals_edited_record, "to_dict")
            else vars(savings_goals_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"savings_goals_edited_record": savings_goals_edited_record},
    }
    return res


async def delete_savings_goals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavingsGoals)
    query = query.filter(and_(models.SavingsGoals.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        savings_goals_deleted = record_to_delete.to_dict()
    else:
        savings_goals_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"savings_goals_deleted": savings_goals_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """MJ27sSENgVZBYTU_tSexTaW-B8zF-UNwdqkjP50x4fY=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
