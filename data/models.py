# --- START OF FILE data/models.py ---
from dataclasses import dataclass
from typing import Optional
from datetime import date, datetime, time

@dataclass
class Member:
    id: int
    name: str
    lastname: Optional[str]
    gender: Optional[str]
    registration_date: date

@dataclass
class Attendance:
    id: int
    member_id: int
    date: date
    check_in_time: Optional[time]
    check_out_time: Optional[time]

@dataclass
class Payment:
    id: int
    member_id: int
    amount: float
    payment_timestamp: datetime

@dataclass
class Trainer:
    id: int
    name: str
    lastname: Optional[str]

@dataclass
class Expense:
    id: int
    admin_expense: float
    cleaning_expense: float
    trainer_expense_total: float
    expense_timestamp: datetime