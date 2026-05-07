from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Businesses(Base):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    business_name = Column(String)
    owner_name = Column(String)
    phone_number = Column(String)
    upi_id = Column(String, nullable=True)
    logo_url = Column(String, nullable=True)
    language_preference = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Customers(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    business_id = Column(Integer)
    name = Column(String)
    phone_number = Column(String, nullable=True)
    address = Column(String, nullable=True)
    profile_photo_url = Column(String, nullable=True)
    current_balance = Column(Float)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationPreferences(Base):
    __tablename__ = "notification_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    business_id = Column(Integer)
    whatsapp_enabled = Column(Integer)
    sms_enabled = Column(Integer)
    in_app_enabled = Column(Integer)
    reminder_frequency_days = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OtpVerifications(Base):
    __tablename__ = "otp_verifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    phone_number = Column(String)
    otp_code = Column(String)
    is_used = Column(Integer)
    expires_at_dt = Column(DateTime, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ReminderLogs(Base):
    __tablename__ = "reminder_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer)
    channel = Column(String)
    message_text = Column(String)
    status = Column(String)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ReportExports(Base):
    __tablename__ = "report_exports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    business_id = Column(Integer)
    customer_id = Column(Integer, nullable=True)
    export_type = Column(String)
    date_from = Column(String, nullable=True)
    date_to = Column(String, nullable=True)
    file_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SyncQueue(Base):
    __tablename__ = "sync_queue"

    id = Column(Integer, primary_key=True, autoincrement=True)
    business_id = Column(Integer)
    entity_type = Column(String)
    entity_id = Column(Integer)
    operation = Column(String)
    payload = Column(String)
    retry_count = Column(Integer)
    last_attempted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    synced_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Transactions(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer)
    type = Column(String)
    amount = Column(Float)
    note = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)
    transaction_date = Column(String)
    is_synced = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


