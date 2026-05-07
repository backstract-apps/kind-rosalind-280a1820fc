from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Businesses(BaseModel):
    user_id: int
    business_name: str
    owner_name: str
    phone_number: str
    upi_id: Optional[str]=None
    logo_url: Optional[str]=None
    language_preference: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBusinesses(BaseModel):
    user_id: int
    business_name: str
    owner_name: str
    phone_number: str
    upi_id: Optional[str]=None
    logo_url: Optional[str]=None
    language_preference: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Customers(BaseModel):
    business_id: int
    name: str
    phone_number: Optional[str]=None
    address: Optional[str]=None
    profile_photo_url: Optional[str]=None
    current_balance: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCustomers(BaseModel):
    business_id: int
    name: str
    phone_number: Optional[str]=None
    address: Optional[str]=None
    profile_photo_url: Optional[str]=None
    current_balance: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationPreferences(BaseModel):
    business_id: int
    whatsapp_enabled: int
    sms_enabled: int
    in_app_enabled: int
    reminder_frequency_days: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNotificationPreferences(BaseModel):
    business_id: int
    whatsapp_enabled: int
    sms_enabled: int
    in_app_enabled: int
    reminder_frequency_days: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OtpVerifications(BaseModel):
    phone_number: str
    otp_code: str
    is_used: int
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None


class ReadOtpVerifications(BaseModel):
    phone_number: str
    otp_code: str
    is_used: int
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReminderLogs(BaseModel):
    customer_id: int
    channel: str
    message_text: str
    status: str
    sent_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadReminderLogs(BaseModel):
    customer_id: int
    channel: str
    message_text: str
    status: str
    sent_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReportExports(BaseModel):
    business_id: int
    customer_id: Optional[Union[int, float]]=None
    export_type: str
    date_from: Optional[str]=None
    date_to: Optional[str]=None
    file_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadReportExports(BaseModel):
    business_id: int
    customer_id: Optional[Union[int, float]]=None
    export_type: str
    date_from: Optional[str]=None
    date_to: Optional[str]=None
    file_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SyncQueue(BaseModel):
    business_id: int
    entity_type: str
    entity_id: int
    operation: str
    payload: str
    retry_count: int
    last_attempted_at_dt: Optional[Any]=None
    synced_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSyncQueue(BaseModel):
    business_id: int
    entity_type: str
    entity_id: int
    operation: str
    payload: str
    retry_count: int
    last_attempted_at_dt: Optional[Any]=None
    synced_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Transactions(BaseModel):
    customer_id: int
    type: str
    amount: float
    note: Optional[str]=None
    photo_url: Optional[str]=None
    transaction_date: str
    is_synced: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTransactions(BaseModel):
    customer_id: int
    type: str
    amount: float
    note: Optional[str]=None
    photo_url: Optional[str]=None
    transaction_date: str
    is_synced: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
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




class PostCustomers(BaseModel):
    business_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    phone_number: Optional[str]=None
    address: Optional[str]=None
    profile_photo_url: Optional[str]=None
    current_balance: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCustomersId(BaseModel):
    id: str = Field(..., max_length=100)
    business_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    phone_number: Optional[str]=None
    address: Optional[str]=None
    profile_photo_url: Optional[str]=None
    current_balance: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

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



class PostOtpVerifications(BaseModel):
    phone_number: str = Field(..., max_length=20)
    otp_code: str = Field(..., max_length=10)
    is_used: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOtpVerificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    phone_number: str = Field(..., max_length=20)
    otp_code: str = Field(..., max_length=10)
    is_used: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBusinesses(BaseModel):
    user_id: Union[int, float] = Field(...)
    business_name: str = Field(..., max_length=255)
    owner_name: str = Field(..., max_length=150)
    phone_number: str = Field(..., max_length=20)
    upi_id: Optional[str]=None
    logo_url: Optional[str]=None
    language_preference: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBusinessesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    business_name: str = Field(..., max_length=255)
    owner_name: str = Field(..., max_length=150)
    phone_number: str = Field(..., max_length=20)
    upi_id: Optional[str]=None
    logo_url: Optional[str]=None
    language_preference: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTransactions(BaseModel):
    customer_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=10)
    amount: Any = Field(...)
    note: Optional[str]=None
    photo_url: Optional[str]=None
    transaction_date: str = Field(..., max_length=100)
    is_synced: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    customer_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=10)
    amount: Any = Field(...)
    note: Optional[str]=None
    photo_url: Optional[str]=None
    transaction_date: str = Field(..., max_length=100)
    is_synced: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationPreferences(BaseModel):
    business_id: Union[int, float] = Field(...)
    whatsapp_enabled: Union[int, float] = Field(...)
    sms_enabled: Union[int, float] = Field(...)
    in_app_enabled: Union[int, float] = Field(...)
    reminder_frequency_days: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    business_id: Union[int, float] = Field(...)
    whatsapp_enabled: Union[int, float] = Field(...)
    sms_enabled: Union[int, float] = Field(...)
    in_app_enabled: Union[int, float] = Field(...)
    reminder_frequency_days: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReminderLogs(BaseModel):
    customer_id: Union[int, float] = Field(...)
    channel: str = Field(..., max_length=20)
    message_text: str = Field(..., max_length=100)
    status: str = Field(..., max_length=10)
    sent_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReminderLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    customer_id: Union[int, float] = Field(...)
    channel: str = Field(..., max_length=20)
    message_text: str = Field(..., max_length=100)
    status: str = Field(..., max_length=10)
    sent_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSyncQueue(BaseModel):
    business_id: Union[int, float] = Field(...)
    entity_type: str = Field(..., max_length=50)
    entity_id: Union[int, float] = Field(...)
    operation: str = Field(..., max_length=10)
    payload: str = Field(..., max_length=100)
    retry_count: Union[int, float] = Field(...)
    last_attempted_at_dt: Optional[str]=None
    synced_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSyncQueueId(BaseModel):
    id: str = Field(..., max_length=100)
    business_id: Union[int, float] = Field(...)
    entity_type: str = Field(..., max_length=50)
    entity_id: Union[int, float] = Field(...)
    operation: str = Field(..., max_length=10)
    payload: str = Field(..., max_length=100)
    retry_count: Union[int, float] = Field(...)
    last_attempted_at_dt: Optional[str]=None
    synced_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReportExports(BaseModel):
    business_id: Union[int, float] = Field(...)
    customer_id: Optional[Union[int, float]]=None
    export_type: str = Field(..., max_length=10)
    date_from: Optional[str]=None
    date_to: Optional[str]=None
    file_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReportExportsId(BaseModel):
    id: str = Field(..., max_length=100)
    business_id: Union[int, float] = Field(...)
    customer_id: Optional[Union[int, float]]=None
    export_type: str = Field(..., max_length=10)
    date_from: Optional[str]=None
    date_to: Optional[str]=None
    file_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetCustomersIdQueryParams(BaseModel):
    """Query parameter validation for get_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCustomersIdQueryParams(BaseModel):
    """Query parameter validation for delete_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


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


class GetOtpVerificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_otp_verifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOtpVerificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_otp_verifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBusinessesIdQueryParams(BaseModel):
    """Query parameter validation for get_businesses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBusinessesIdQueryParams(BaseModel):
    """Query parameter validation for delete_businesses_id"""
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


class GetNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReminderLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_reminder_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReminderLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reminder_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSyncQueueIdQueryParams(BaseModel):
    """Query parameter validation for get_sync_queue_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSyncQueueIdQueryParams(BaseModel):
    """Query parameter validation for delete_sync_queue_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReportExportsIdQueryParams(BaseModel):
    """Query parameter validation for get_report_exports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReportExportsIdQueryParams(BaseModel):
    """Query parameter validation for delete_report_exports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
