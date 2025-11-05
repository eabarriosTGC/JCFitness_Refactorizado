# --- START OF FILE logic/payment_logic.py ---
from datetime import datetime, timedelta, date
from data.database import Database
from logic.exceptions import MembershipAlreadyActiveError

db = Database()

# CONSTANTES DE NEGOCIO
PRECIO_MENSUAL = 55000.0
PRECIO_DIARIO = 4000.0
PRECIO_SEMANAL = 20000.0
PRECIO_QUINCENAL = 30000.0
DIAS_MEMBRESIA = 31

def register_payment(member_id: int, payment_type: str) -> bool:
    # Verificar si ya tiene membresía activa (solo para pagos que generan membresía)
    if payment_type != 'Diario':
        if is_payment_active(member_id):
            # Obtener el miembro para el mensaje de error
            member = db.get_member_by_id(member_id)
            if member:
                # Calcular fecha de expiración aproximada
                recent_payments = db.get_recent_payments(member_id, days_limit=35)
                now = datetime.now()
                expiration_date = None
                for payment in recent_payments:
                    if payment.amount >= PRECIO_SEMANAL:
                        if payment.amount >= PRECIO_MENSUAL:
                            days_valid = DIAS_MEMBRESIA
                        elif payment.amount >= PRECIO_QUINCENAL:
                            days_valid = 15
                        else:
                            days_valid = 7
                        payment_date = payment.payment_timestamp.date()
                        exp_date = payment_date + timedelta(days=days_valid)
                        if exp_date >= now.date():
                            expiration_date = exp_date.strftime("%d/%m/%Y")
                            break
                if expiration_date:
                    raise MembershipAlreadyActiveError(member.name, expiration_date)
    # Para pago diario, verificar si ya pagó hoy
    elif payment_type == 'Diario':
        recent_payments = db.get_recent_payments(member_id, days_limit=1)
        now = datetime.now()
        for payment in recent_payments:
            if payment.amount >= PRECIO_DIARIO and payment.payment_timestamp.date() == now.date():
                member = db.get_member_by_id(member_id)
                if member:
                    raise MembershipAlreadyActiveError(member.name, "hoy (pago diario)")

    amount = 0.0
    if payment_type == 'Mensual': amount = PRECIO_MENSUAL
    elif payment_type == 'Diario': amount = PRECIO_DIARIO
    elif payment_type == 'Semanal': amount = PRECIO_SEMANAL
    elif payment_type == 'Quincenal': amount = PRECIO_QUINCENAL
    else: return False
    success = db.create_payment(member_id, amount, payment_type)
    if success and payment_type == 'Diario':
        # Registrar asistencia automáticamente para pagos diarios
        db.register_check_in_db(member_id)
    return success

def is_payment_active(member_id: int) -> bool:
    recent_payments = db.get_recent_payments(member_id, days_limit=35)
    now = datetime.now()
    for payment in recent_payments:
        if payment.amount >= PRECIO_DIARIO and payment.payment_timestamp.date() == now.date():
            return True
        if payment.amount >= PRECIO_SEMANAL:
            if (now - payment.payment_timestamp).days < 7:
                return True
        if payment.amount >= PRECIO_QUINCENAL:
            if (now - payment.payment_timestamp).days < 15:
                return True
        if payment.amount >= PRECIO_MENSUAL:
            if (now - payment.payment_timestamp).days < DIAS_MEMBRESIA:
                return True
    return False

def get_monthly_earnings_summary() -> list:
    return db.get_earnings_by_month()

def get_daily_earnings_details(selected_date: date) -> list:
    return db.get_daily_earnings(selected_date.isoformat())

def delete_payment(payment_id: int) -> bool:
    """Elimina un pago específico por su ID."""
    return db.delete_payment(payment_id)

def update_payment(payment_id: int, new_amount: float, new_datetime: str) -> bool:
    """Actualiza un pago específico por su ID."""
    return db.update_payment(payment_id, new_amount, new_datetime)

def find_payment_by_details(member_name: str, amount: float, payment_date: str, payment_time: str) -> int:
    """Busca el ID de un pago basado en detalles específicos."""
    # Convertir fecha y hora a formato datetime
    try:
        datetime_str = f"{payment_date} {payment_time}:00"
        payment_datetime = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None

    # Buscar en la base de datos pagos que coincidan
    # Nota: Esta es una búsqueda aproximada, en producción se debería usar índices
    cursor = db.conn.cursor()
    cursor.execute("""
        SELECT id_pago FROM PagosMensualidades p
        JOIN Miembros m ON p.id_miembro = m.id_miembro
        WHERE m.nombre || ' ' || COALESCE(m.apellido, '') = ?
        AND p.monto = ?
        AND date(p.fecha_pago) = date(?)
        AND strftime('%H:%M', p.fecha_pago) = ?
    """, (member_name.strip(), amount, payment_date, payment_time))

    result = cursor.fetchone()
    return result[0] if result else None
