# --- START OF FILE logic/trainer_logic.py ---
from typing import List, Optional
from data.database import Database
from data.models import Trainer

db = Database()

def add_trainer(name: str, lastname: Optional[str]) -> Optional[Trainer]:
    if not name or not name.strip():
        raise ValueError("El nombre del entrenador no puede estar vacío.")
    return db.create_trainer(name.strip(), lastname.strip() if lastname else None)

def get_all_trainers() -> List[Trainer]:
    return db.get_all_trainers()

def pay_trainer(trainer_id: int, amount: float) -> bool:
    if amount <= 0: raise ValueError("El monto del pago debe ser positivo.")
    if not trainer_id: raise ValueError("Debe seleccionar un entrenador.")
    return db.register_trainer_payment_db(trainer_id, amount)

def update_trainer_info(trainer_id: int, name: str, lastname: Optional[str]) -> bool:
    if not name or not name.strip():
        raise ValueError("El nombre del entrenador no puede estar vacío.")
    return db.update_trainer(trainer_id, name.strip(), lastname.strip() if lastname else None)

def update_trainer_payment(trainer_id: int, new_amount: float, original_date: str, new_date: str) -> bool:
    """Actualiza un pago de entrenador específico."""
    # Buscar el pago original y actualizarlo
    cursor = db.conn.cursor()
    cursor.execute("""
        UPDATE PagosDiariosEntrenadores
        SET monto = ?, fecha_pago = ?
        WHERE id_entrenador = ? AND date(fecha_pago) = date(?)
    """, (new_amount, new_date, trainer_id, original_date))

    db.conn.commit()
    return cursor.rowcount > 0

def delete_trainer_payment(trainer_id: int, payment_date: str, amount: float) -> bool:
    """Elimina un pago de entrenador específico."""
    try:
        cursor = db.conn.cursor()
        cursor.execute("""
            DELETE FROM PagosDiariosEntrenadores
            WHERE id_entrenador = ? AND date(fecha_pago) = date(?) AND monto = ?
        """, (trainer_id, payment_date, amount))
        db.conn.commit()
        return cursor.rowcount > 0
    except Exception:
        db.conn.rollback()
        return False
