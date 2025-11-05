# --- START OF FILE logic/membership_logic.py ---
from datetime import datetime, timedelta
from typing import List, Dict, Any
from data.database import Database
from logic.payment_logic import PRECIO_MENSUAL, PRECIO_SEMANAL, PRECIO_QUINCENAL, DIAS_MEMBRESIA

db = Database()

def get_active_memberships() -> List[Dict[str, Any]]:
    all_members = db.get_all_members()
    active_memberships = []
    today = datetime.now().date()
    for member in all_members:
        recent_payments = db.get_recent_payments(member.id, days_limit=DIAS_MEMBRESIA + 5)
        for payment in recent_payments:
            payment_date = payment.payment_timestamp.date()
            days_valid = 0
            if payment.amount >= PRECIO_MENSUAL:
                days_valid = DIAS_MEMBRESIA
            elif payment.amount >= PRECIO_QUINCENAL:
                days_valid = 15
            elif payment.amount >= PRECIO_SEMANAL:
                days_valid = 7
            if days_valid > 0:
                expiration_date = payment_date + timedelta(days=days_valid)
                if expiration_date >= today:
                    days_left = (expiration_date - today).days
                    active_memberships.append({
                        "member_id": member.id, "name": member.name, "lastname": member.lastname,
                        "payment_date": payment_date, "expiration_date": expiration_date, "days_left": days_left
                    })
                    break
    return sorted(active_memberships, key=lambda x: x['days_left'])
