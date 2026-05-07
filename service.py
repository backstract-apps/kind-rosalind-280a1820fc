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


async def get_customers(
    request: Request,
    db: Session,
):

    query = db.query(models.Customers)

    customers_all = query.all()
    customers_all = (
        [new_data.to_dict() for new_data in customers_all]
        if customers_all
        else customers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_all": customers_all},
    }
    return res


async def get_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    customers_one = query.first()

    customers_one = (
        (
            customers_one.to_dict()
            if hasattr(customers_one, "to_dict")
            else vars(customers_one)
        )
        if customers_one
        else customers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_one": customers_one},
    }
    return res


async def post_customers(
    request: Request,
    db: Session,
    raw_data: schemas.PostCustomers,
):
    business_id: Union[int, float] = raw_data.business_id
    name: str = raw_data.name
    phone_number: str = raw_data.phone_number
    address: str = raw_data.address
    profile_photo_url: str = raw_data.profile_photo_url
    current_balance: float = raw_data.current_balance
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "address": address,
        "business_id": business_id,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "current_balance": current_balance,
        "profile_photo_url": profile_photo_url,
    }
    new_customers = models.Customers(**record_to_be_added)
    db.add(new_customers)
    db.commit()
    db.refresh(new_customers)
    customers_inserted_record = new_customers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_inserted_record": customers_inserted_record},
    }
    return res


async def put_customers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCustomersId,
):
    id: str = raw_data.id
    business_id: Union[int, float] = raw_data.business_id
    name: str = raw_data.name
    phone_number: str = raw_data.phone_number
    address: str = raw_data.address
    profile_photo_url: str = raw_data.profile_photo_url
    current_balance: float = raw_data.current_balance
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))
    customers_edited_record = query.first()

    if customers_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "address": address,
            "business_id": business_id,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "current_balance": current_balance,
            "profile_photo_url": profile_photo_url,
        }.items():
            setattr(customers_edited_record, key, value)

        db.commit()

        db.refresh(customers_edited_record)

        customers_edited_record = (
            customers_edited_record.to_dict()
            if hasattr(customers_edited_record, "to_dict")
            else vars(customers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_edited_record": customers_edited_record},
    }
    return res


async def delete_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        customers_deleted = record_to_delete.to_dict()
    else:
        customers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_deleted": customers_deleted},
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


async def get_otp_verifications(
    request: Request,
    db: Session,
):

    query = db.query(models.OtpVerifications)

    otp_verifications_all = query.all()
    otp_verifications_all = (
        [new_data.to_dict() for new_data in otp_verifications_all]
        if otp_verifications_all
        else otp_verifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_all": otp_verifications_all},
    }
    return res


async def get_otp_verifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OtpVerifications)
    query = query.filter(and_(models.OtpVerifications.id == id))

    otp_verifications_one = query.first()

    otp_verifications_one = (
        (
            otp_verifications_one.to_dict()
            if hasattr(otp_verifications_one, "to_dict")
            else vars(otp_verifications_one)
        )
        if otp_verifications_one
        else otp_verifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_one": otp_verifications_one},
    }
    return res


async def post_otp_verifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostOtpVerifications,
):
    phone_number: str = raw_data.phone_number
    otp_code: str = raw_data.otp_code
    is_used: Union[int, float] = raw_data.is_used
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_used": is_used,
        "otp_code": otp_code,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_otp_verifications = models.OtpVerifications(**record_to_be_added)
    db.add(new_otp_verifications)
    db.commit()
    db.refresh(new_otp_verifications)
    otp_verifications_inserted_record = new_otp_verifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "otp_verifications_inserted_record": otp_verifications_inserted_record
        },
    }
    return res


async def put_otp_verifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOtpVerificationsId,
):
    id: str = raw_data.id
    phone_number: str = raw_data.phone_number
    otp_code: str = raw_data.otp_code
    is_used: Union[int, float] = raw_data.is_used
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.OtpVerifications)
    query = query.filter(and_(models.OtpVerifications.id == id))
    otp_verifications_edited_record = query.first()

    if otp_verifications_edited_record:
        for key, value in {
            "id": id,
            "is_used": is_used,
            "otp_code": otp_code,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(otp_verifications_edited_record, key, value)

        db.commit()

        db.refresh(otp_verifications_edited_record)

        otp_verifications_edited_record = (
            otp_verifications_edited_record.to_dict()
            if hasattr(otp_verifications_edited_record, "to_dict")
            else vars(otp_verifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_edited_record": otp_verifications_edited_record},
    }
    return res


async def delete_otp_verifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OtpVerifications)
    query = query.filter(and_(models.OtpVerifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        otp_verifications_deleted = record_to_delete.to_dict()
    else:
        otp_verifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_deleted": otp_verifications_deleted},
    }
    return res


async def get_businesses(
    request: Request,
    db: Session,
):

    query = db.query(models.Businesses)

    businesses_all = query.all()
    businesses_all = (
        [new_data.to_dict() for new_data in businesses_all]
        if businesses_all
        else businesses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"businesses_all": businesses_all},
    }
    return res


async def get_businesses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Businesses)
    query = query.filter(and_(models.Businesses.id == id))

    businesses_one = query.first()

    businesses_one = (
        (
            businesses_one.to_dict()
            if hasattr(businesses_one, "to_dict")
            else vars(businesses_one)
        )
        if businesses_one
        else businesses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"businesses_one": businesses_one},
    }
    return res


async def post_businesses(
    request: Request,
    db: Session,
    raw_data: schemas.PostBusinesses,
):
    user_id: Union[int, float] = raw_data.user_id
    business_name: str = raw_data.business_name
    owner_name: str = raw_data.owner_name
    phone_number: str = raw_data.phone_number
    upi_id: str = raw_data.upi_id
    logo_url: str = raw_data.logo_url
    language_preference: str = raw_data.language_preference
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "upi_id": upi_id,
        "user_id": user_id,
        "logo_url": logo_url,
        "owner_name": owner_name,
        "phone_number": phone_number,
        "business_name": business_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "language_preference": language_preference,
    }
    new_businesses = models.Businesses(**record_to_be_added)
    db.add(new_businesses)
    db.commit()
    db.refresh(new_businesses)
    businesses_inserted_record = new_businesses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"businesses_inserted_record": businesses_inserted_record},
    }
    return res


async def put_businesses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBusinessesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    business_name: str = raw_data.business_name
    owner_name: str = raw_data.owner_name
    phone_number: str = raw_data.phone_number
    upi_id: str = raw_data.upi_id
    logo_url: str = raw_data.logo_url
    language_preference: str = raw_data.language_preference
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Businesses)
    query = query.filter(and_(models.Businesses.id == id))
    businesses_edited_record = query.first()

    if businesses_edited_record:
        for key, value in {
            "id": id,
            "upi_id": upi_id,
            "user_id": user_id,
            "logo_url": logo_url,
            "owner_name": owner_name,
            "phone_number": phone_number,
            "business_name": business_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "language_preference": language_preference,
        }.items():
            setattr(businesses_edited_record, key, value)

        db.commit()

        db.refresh(businesses_edited_record)

        businesses_edited_record = (
            businesses_edited_record.to_dict()
            if hasattr(businesses_edited_record, "to_dict")
            else vars(businesses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"businesses_edited_record": businesses_edited_record},
    }
    return res


async def delete_businesses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Businesses)
    query = query.filter(and_(models.Businesses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        businesses_deleted = record_to_delete.to_dict()
    else:
        businesses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"businesses_deleted": businesses_deleted},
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
    customer_id: Union[int, float] = raw_data.customer_id
    type: str = raw_data.type
    amount: float = raw_data.amount
    note: str = raw_data.note
    photo_url: str = raw_data.photo_url
    transaction_date: str = convert_to_datetime(raw_data.transaction_date)
    is_synced: Union[int, float] = raw_data.is_synced
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "note": note,
        "type": type,
        "amount": amount,
        "is_synced": is_synced,
        "photo_url": photo_url,
        "customer_id": customer_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "transaction_date": transaction_date,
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
    customer_id: Union[int, float] = raw_data.customer_id
    type: str = raw_data.type
    amount: float = raw_data.amount
    note: str = raw_data.note
    photo_url: str = raw_data.photo_url
    transaction_date: str = convert_to_datetime(raw_data.transaction_date)
    is_synced: Union[int, float] = raw_data.is_synced
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Transactions)
    query = query.filter(and_(models.Transactions.id == id))
    transactions_edited_record = query.first()

    if transactions_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "type": type,
            "amount": amount,
            "is_synced": is_synced,
            "photo_url": photo_url,
            "customer_id": customer_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "transaction_date": transaction_date,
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


async def get_notification_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationPreferences)

    notification_preferences_all = query.all()
    notification_preferences_all = (
        [new_data.to_dict() for new_data in notification_preferences_all]
        if notification_preferences_all
        else notification_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_all": notification_preferences_all},
    }
    return res


async def get_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    notification_preferences_one = query.first()

    notification_preferences_one = (
        (
            notification_preferences_one.to_dict()
            if hasattr(notification_preferences_one, "to_dict")
            else vars(notification_preferences_one)
        )
        if notification_preferences_one
        else notification_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_one": notification_preferences_one},
    }
    return res


async def post_notification_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationPreferences,
):
    business_id: Union[int, float] = raw_data.business_id
    whatsapp_enabled: Union[int, float] = raw_data.whatsapp_enabled
    sms_enabled: Union[int, float] = raw_data.sms_enabled
    in_app_enabled: Union[int, float] = raw_data.in_app_enabled
    reminder_frequency_days: Union[int, float] = raw_data.reminder_frequency_days
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "business_id": business_id,
        "sms_enabled": sms_enabled,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "in_app_enabled": in_app_enabled,
        "whatsapp_enabled": whatsapp_enabled,
        "reminder_frequency_days": reminder_frequency_days,
    }
    new_notification_preferences = models.NotificationPreferences(**record_to_be_added)
    db.add(new_notification_preferences)
    db.commit()
    db.refresh(new_notification_preferences)
    notification_preferences_inserted_record = new_notification_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_inserted_record": notification_preferences_inserted_record
        },
    }
    return res


async def put_notification_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationPreferencesId,
):
    id: str = raw_data.id
    business_id: Union[int, float] = raw_data.business_id
    whatsapp_enabled: Union[int, float] = raw_data.whatsapp_enabled
    sms_enabled: Union[int, float] = raw_data.sms_enabled
    in_app_enabled: Union[int, float] = raw_data.in_app_enabled
    reminder_frequency_days: Union[int, float] = raw_data.reminder_frequency_days
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))
    notification_preferences_edited_record = query.first()

    if notification_preferences_edited_record:
        for key, value in {
            "id": id,
            "business_id": business_id,
            "sms_enabled": sms_enabled,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "in_app_enabled": in_app_enabled,
            "whatsapp_enabled": whatsapp_enabled,
            "reminder_frequency_days": reminder_frequency_days,
        }.items():
            setattr(notification_preferences_edited_record, key, value)

        db.commit()

        db.refresh(notification_preferences_edited_record)

        notification_preferences_edited_record = (
            notification_preferences_edited_record.to_dict()
            if hasattr(notification_preferences_edited_record, "to_dict")
            else vars(notification_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_edited_record": notification_preferences_edited_record
        },
    }
    return res


async def get_reminder_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.ReminderLogs)

    reminder_logs_all = query.all()
    reminder_logs_all = (
        [new_data.to_dict() for new_data in reminder_logs_all]
        if reminder_logs_all
        else reminder_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminder_logs_all": reminder_logs_all},
    }
    return res


async def get_reminder_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReminderLogs)
    query = query.filter(and_(models.ReminderLogs.id == id))

    reminder_logs_one = query.first()

    reminder_logs_one = (
        (
            reminder_logs_one.to_dict()
            if hasattr(reminder_logs_one, "to_dict")
            else vars(reminder_logs_one)
        )
        if reminder_logs_one
        else reminder_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminder_logs_one": reminder_logs_one},
    }
    return res


async def post_reminder_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostReminderLogs,
):
    customer_id: Union[int, float] = raw_data.customer_id
    channel: str = raw_data.channel
    message_text: str = raw_data.message_text
    status: str = raw_data.status
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "channel": channel,
        "sent_at_dt": sent_at_dt,
        "customer_id": customer_id,
        "message_text": message_text,
        "created_at_dt": created_at_dt,
    }
    new_reminder_logs = models.ReminderLogs(**record_to_be_added)
    db.add(new_reminder_logs)
    db.commit()
    db.refresh(new_reminder_logs)
    reminder_logs_inserted_record = new_reminder_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminder_logs_inserted_record": reminder_logs_inserted_record},
    }
    return res


async def put_reminder_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReminderLogsId,
):
    id: str = raw_data.id
    customer_id: Union[int, float] = raw_data.customer_id
    channel: str = raw_data.channel
    message_text: str = raw_data.message_text
    status: str = raw_data.status
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ReminderLogs)
    query = query.filter(and_(models.ReminderLogs.id == id))
    reminder_logs_edited_record = query.first()

    if reminder_logs_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "channel": channel,
            "sent_at_dt": sent_at_dt,
            "customer_id": customer_id,
            "message_text": message_text,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(reminder_logs_edited_record, key, value)

        db.commit()

        db.refresh(reminder_logs_edited_record)

        reminder_logs_edited_record = (
            reminder_logs_edited_record.to_dict()
            if hasattr(reminder_logs_edited_record, "to_dict")
            else vars(reminder_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminder_logs_edited_record": reminder_logs_edited_record},
    }
    return res


async def delete_reminder_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReminderLogs)
    query = query.filter(and_(models.ReminderLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reminder_logs_deleted = record_to_delete.to_dict()
    else:
        reminder_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminder_logs_deleted": reminder_logs_deleted},
    }
    return res


async def get_sync_queue(
    request: Request,
    db: Session,
):

    query = db.query(models.SyncQueue)

    sync_queue_all = query.all()
    sync_queue_all = (
        [new_data.to_dict() for new_data in sync_queue_all]
        if sync_queue_all
        else sync_queue_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_queue_all": sync_queue_all},
    }
    return res


async def get_sync_queue_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SyncQueue)
    query = query.filter(and_(models.SyncQueue.id == id))

    sync_queue_one = query.first()

    sync_queue_one = (
        (
            sync_queue_one.to_dict()
            if hasattr(sync_queue_one, "to_dict")
            else vars(sync_queue_one)
        )
        if sync_queue_one
        else sync_queue_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_queue_one": sync_queue_one},
    }
    return res


async def post_sync_queue(
    request: Request,
    db: Session,
    raw_data: schemas.PostSyncQueue,
):
    business_id: Union[int, float] = raw_data.business_id
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    operation: str = raw_data.operation
    payload: str = raw_data.payload
    retry_count: Union[int, float] = raw_data.retry_count
    last_attempted_at_dt: str = convert_to_datetime(raw_data.last_attempted_at_dt)
    synced_at_dt: str = convert_to_datetime(raw_data.synced_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "payload": payload,
        "entity_id": entity_id,
        "operation": operation,
        "business_id": business_id,
        "entity_type": entity_type,
        "retry_count": retry_count,
        "synced_at_dt": synced_at_dt,
        "created_at_dt": created_at_dt,
        "last_attempted_at_dt": last_attempted_at_dt,
    }
    new_sync_queue = models.SyncQueue(**record_to_be_added)
    db.add(new_sync_queue)
    db.commit()
    db.refresh(new_sync_queue)
    sync_queue_inserted_record = new_sync_queue.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_queue_inserted_record": sync_queue_inserted_record},
    }
    return res


async def put_sync_queue_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSyncQueueId,
):
    id: str = raw_data.id
    business_id: Union[int, float] = raw_data.business_id
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    operation: str = raw_data.operation
    payload: str = raw_data.payload
    retry_count: Union[int, float] = raw_data.retry_count
    last_attempted_at_dt: str = convert_to_datetime(raw_data.last_attempted_at_dt)
    synced_at_dt: str = convert_to_datetime(raw_data.synced_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SyncQueue)
    query = query.filter(and_(models.SyncQueue.id == id))
    sync_queue_edited_record = query.first()

    if sync_queue_edited_record:
        for key, value in {
            "id": id,
            "payload": payload,
            "entity_id": entity_id,
            "operation": operation,
            "business_id": business_id,
            "entity_type": entity_type,
            "retry_count": retry_count,
            "synced_at_dt": synced_at_dt,
            "created_at_dt": created_at_dt,
            "last_attempted_at_dt": last_attempted_at_dt,
        }.items():
            setattr(sync_queue_edited_record, key, value)

        db.commit()

        db.refresh(sync_queue_edited_record)

        sync_queue_edited_record = (
            sync_queue_edited_record.to_dict()
            if hasattr(sync_queue_edited_record, "to_dict")
            else vars(sync_queue_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_queue_edited_record": sync_queue_edited_record},
    }
    return res


async def delete_sync_queue_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SyncQueue)
    query = query.filter(and_(models.SyncQueue.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sync_queue_deleted = record_to_delete.to_dict()
    else:
        sync_queue_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_queue_deleted": sync_queue_deleted},
    }
    return res


async def get_report_exports(
    request: Request,
    db: Session,
):

    query = db.query(models.ReportExports)

    report_exports_all = query.all()
    report_exports_all = (
        [new_data.to_dict() for new_data in report_exports_all]
        if report_exports_all
        else report_exports_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_exports_all": report_exports_all},
    }
    return res


async def get_report_exports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReportExports)
    query = query.filter(and_(models.ReportExports.id == id))

    report_exports_one = query.first()

    report_exports_one = (
        (
            report_exports_one.to_dict()
            if hasattr(report_exports_one, "to_dict")
            else vars(report_exports_one)
        )
        if report_exports_one
        else report_exports_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_exports_one": report_exports_one},
    }
    return res


async def post_report_exports(
    request: Request,
    db: Session,
    raw_data: schemas.PostReportExports,
):
    business_id: Union[int, float] = raw_data.business_id
    customer_id: Union[int, float] = raw_data.customer_id
    export_type: str = raw_data.export_type
    date_from: str = raw_data.date_from
    date_to: str = raw_data.date_to
    file_url: str = raw_data.file_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "date_to": date_to,
        "file_url": file_url,
        "date_from": date_from,
        "business_id": business_id,
        "customer_id": customer_id,
        "export_type": export_type,
        "created_at_dt": created_at_dt,
    }
    new_report_exports = models.ReportExports(**record_to_be_added)
    db.add(new_report_exports)
    db.commit()
    db.refresh(new_report_exports)
    report_exports_inserted_record = new_report_exports.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_exports_inserted_record": report_exports_inserted_record},
    }
    return res


async def put_report_exports_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReportExportsId,
):
    id: str = raw_data.id
    business_id: Union[int, float] = raw_data.business_id
    customer_id: Union[int, float] = raw_data.customer_id
    export_type: str = raw_data.export_type
    date_from: str = raw_data.date_from
    date_to: str = raw_data.date_to
    file_url: str = raw_data.file_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ReportExports)
    query = query.filter(and_(models.ReportExports.id == id))
    report_exports_edited_record = query.first()

    if report_exports_edited_record:
        for key, value in {
            "id": id,
            "date_to": date_to,
            "file_url": file_url,
            "date_from": date_from,
            "business_id": business_id,
            "customer_id": customer_id,
            "export_type": export_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(report_exports_edited_record, key, value)

        db.commit()

        db.refresh(report_exports_edited_record)

        report_exports_edited_record = (
            report_exports_edited_record.to_dict()
            if hasattr(report_exports_edited_record, "to_dict")
            else vars(report_exports_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_exports_edited_record": report_exports_edited_record},
    }
    return res


async def delete_report_exports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReportExports)
    query = query.filter(and_(models.ReportExports.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        report_exports_deleted = record_to_delete.to_dict()
    else:
        report_exports_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_exports_deleted": report_exports_deleted},
    }
    return res


async def delete_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_preferences_deleted = record_to_delete.to_dict()
    else:
        notification_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_deleted": notification_preferences_deleted},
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


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization").replace("Bearer ", "")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """J8H_sZRj6dFvKf3DeHM8rYyBIe4iguCsBF9t7KHI5r0=""",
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

    secret_key = """J8H_sZRj6dFvKf3DeHM8rYyBIe4iguCsBF9t7KHI5r0="""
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0uc3JpdmFzdGF2YSsyQG5vdm9zdGFjay5jb20iLCAidXNlcl9pZCI6ICJhNjNhMjg3NDM5ZGI0OWIxYjVmYjBmOTI2MjYyYTdkZiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIxIiwgInVzZXJfbmFtZSI6ICJzaGl2YW0wMDkzNTg2NyIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc3ODczODQ5MSwgImV4cGlyeV90aW1lIjogMTc3ODczODQ5MX1p5xE5bznyWi_7GOOtjaBNyeumK2mQ-rdHDf69gjqkJRFo_oqztEBFwlK5xkN4HHBeFyOZd_bqi7DctV7wfAIF",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_c75bf5a9a1e64a9b853dbdf3bc9990d6",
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

    secret_key = """J8H_sZRj6dFvKf3DeHM8rYyBIe4iguCsBF9t7KHI5r0="""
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
