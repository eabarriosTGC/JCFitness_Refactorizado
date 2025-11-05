# --- START OF FILE logic/expense_logic.py ---
from datetime import date
from data.database import Database

db = Database()

def get_today_trainer_payment_total() -> float:
    return db.get_total_trainer_payments_for_date(date.today().isoformat())

def register_daily_expenses(admin_expense: float, cleaning_expense: float, otros_expense: float = 0.0, descripcion_otros: str = "") -> bool:
    if admin_expense < 0 or cleaning_expense < 0 or otros_expense < 0:
        raise ValueError("Los montos de los gastos no pueden ser negativos.")
    trainers_total = get_today_trainer_payment_total()
    return db.register_expenses_db(admin_expense, cleaning_expense, trainers_total, otros_expense, descripcion_otros)

def get_monthly_expenses_summary() -> list:
    return db.get_expenses_by_month_db()

def get_daily_expenses_details(selected_date: date) -> dict:
    date_str = selected_date.isoformat()
    return {"general": db.get_general_expenses_by_date_db(date_str), "trainers": db.get_trainer_payments_by_date_db(date_str)}

def update_expense(expense_id: int, admin: float, cleaning: float, trainers_total: float, otros: float = 0.0, descripcion_otros: str = "") -> bool:
    """Actualiza un gasto específico por su ID."""
    return db.update_expense(expense_id, admin, cleaning, trainers_total, otros, descripcion_otros)

def find_expense_by_details(admin: float, cleaning: float, trainers_total: float, otros: float = 0.0, descripcion_otros: str = "", expense_date: str = "") -> int:
    """Busca el ID de un gasto basado en detalles específicos."""
    # Buscar en la base de datos gastos que coincidan
    cursor = db.conn.cursor()
    cursor.execute("""
        SELECT id_gasto FROM Gastos
        WHERE gasto_admin = ?
        AND gasto_aseo = ?
        AND total_entrenadores = ?
        AND gasto_otros = ?
        AND descripcion_otros = ?
        AND date(fecha) = date(?)
    """, (admin, cleaning, otros, descripcion_otros, expense_date))

    result = cursor.fetchone()
    return result[0] if result else None

def delete_expense(expense_id: int) -> bool:
    """Elimina un gasto específico por su ID."""
    try:
        cursor = db.conn.cursor()
        cursor.execute("DELETE FROM Gastos WHERE id_gasto = ?", (expense_id,))
        db.conn.commit()
        return cursor.rowcount > 0
    except Exception:
        db.conn.rollback()
        return False
