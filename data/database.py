# --- START OF FILE data/database.py ---
import sqlite3
import os
from datetime import date, datetime, timedelta, time
from typing import List, Optional, Any, Dict
from data.models import Member, Payment, Attendance, Trainer

def get_persistent_db_path(filename: str = 'jcfitness.db') -> str:
    """Calcula y devuelve la ruta absoluta y persistente al archivo de la base de datos."""
    try:
        app_data_path = os.path.join(os.environ['APPDATA'], 'JCFitness')
    except KeyError:
        app_data_path = os.path.join(os.path.expanduser('~'), '.config', 'JCFitness')
    os.makedirs(app_data_path, exist_ok=True)
    return os.path.join(app_data_path, filename)

def check_database_connection():
    """Intenta conectarse a la base de datos para verificar su estado."""
    db_path = get_persistent_db_path()
    try:
        conn = sqlite3.connect(db_path)
        conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='Miembros';").fetchone()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"ERROR CRÍTICO: No se pudo conectar a '{db_path}'. Error: {e}")
        return False

class Database:
    def __init__(self, db_filename: str = 'jcfitness.db'):
        self.db_path = get_persistent_db_path(db_filename)
        self.conn = self._connect()

    def _connect(self) -> sqlite3.Connection:
        try:
            conn = sqlite3.connect(self.db_path, check_same_thread=False); conn.execute("PRAGMA foreign_keys = 1;"); conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as e: print(f"Error connecting to database: {e}"); raise
    
    def close(self):
        if self.conn: self.conn.close()

    def create_member(self, name: str, lastname: Optional[str], gender: Optional[str]) -> Optional[Member]:
        try:
            cursor = self.conn.cursor(); today = date.today()
            cursor.execute("INSERT INTO Miembros (nombre, apellido, sexo, fecha_registro) VALUES (?, ?, ?, ?)", (name, lastname, gender, today.isoformat())); self.conn.commit()
            return Member(id=cursor.lastrowid, name=name, lastname=lastname, gender=gender, registration_date=today)
        except sqlite3.Error: self.conn.rollback(); return None
    def get_member_by_id(self, member_id: int) -> Optional[Member]:
        cursor = self.conn.cursor(); cursor.execute("SELECT * FROM Miembros WHERE id_miembro = ?", (member_id,)); row = cursor.fetchone()
        if row: return Member(id=row['id_miembro'], name=row['nombre'], lastname=row['apellido'], gender=row['sexo'], registration_date=date.fromisoformat(row['fecha_registro']))
        return None
    def get_all_members(self) -> List[Member]:
        cursor = self.conn.cursor(); cursor.execute("SELECT * FROM Miembros ORDER BY nombre, apellido"); rows = cursor.fetchall()
        return [Member(id=row['id_miembro'], name=row['nombre'], lastname=row['apellido'], gender=row['sexo'], registration_date=date.fromisoformat(row['fecha_registro'])) for row in rows]
    def update_member(self, member_id: int, name: str, lastname: Optional[str], gender: Optional[str]) -> bool:
        try:
            cursor = self.conn.cursor(); cursor.execute("UPDATE Miembros SET nombre = ?, apellido = ?, sexo = ? WHERE id_miembro = ?", (name, lastname, gender, member_id)); self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error: self.conn.rollback(); return False
    def delete_member(self, member_id: int) -> bool:
        try:
            cursor = self.conn.cursor(); cursor.execute("DELETE FROM Miembros WHERE id_miembro = ?", (member_id,)); self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error: self.conn.rollback(); return False

    def create_payment(self, member_id: int, amount: float, concept: str) -> bool:
        try:
            cursor = self.conn.cursor(); now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("INSERT INTO PagosMensualidades (id_miembro, monto, fecha_pago) VALUES (?, ?, ?)", (member_id, amount, now)); self.conn.commit()
            return True
        except sqlite3.Error as e: print(f"DB Error create_payment: {e}"); self.conn.rollback(); return False
    def get_recent_payments(self, member_id: int, days_limit: int = 35) -> List[Payment]:
        payments = []; cursor = self.conn.cursor()
        limit_date = datetime.now() - timedelta(days=days_limit); limit_date_str = limit_date.strftime("%Y-%m-%d 00:00:00")
        cursor.execute("SELECT * FROM PagosMensualidades WHERE id_miembro = ? AND fecha_pago >= ?", (member_id, limit_date_str))
        for row in cursor.fetchall(): payments.append(Payment(id=row['id_pago'], member_id=row['id_miembro'], amount=row['monto'], payment_timestamp=datetime.strptime(row['fecha_pago'], "%Y-%m-%d %H:%M:%S")))
        return payments
    def get_daily_earnings(self, date_str: str) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor(); cursor.execute("SELECT m.nombre, m.apellido, p.monto, p.fecha_pago, CASE WHEN p.monto >= 55000 THEN 'Mensual' WHEN p.monto >= 30000 THEN 'Quincenal' WHEN p.monto >= 20000 THEN 'Semanal' ELSE 'Diario' END as tipo_pago FROM PagosMensualidades p JOIN Miembros m ON p.id_miembro = m.id_miembro WHERE date(p.fecha_pago) = ? ORDER BY p.fecha_pago", (date_str,)); return [dict(row) for row in cursor.fetchall()]
    def get_earnings_by_month(self) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor(); cursor.execute("SELECT strftime('%Y-%m', fecha_pago) as month, SUM(monto) as total_earnings FROM PagosMensualidades GROUP BY month ORDER BY month DESC"); return [dict(row) for row in cursor.fetchall()]

    def get_today_attendance(self, member_id: int):
        cursor = self.conn.cursor(); today_str = date.today().isoformat()
        cursor.execute("SELECT * FROM Asistencias WHERE id_miembro = ? AND date(fecha) = date(?)", (member_id, today_str)); return cursor.fetchone()
    def register_check_in_db(self, member_id: int) -> bool:
        try:
            cursor = self.conn.cursor(); now = datetime.now(); fecha_str, hora_str = now.date().isoformat(), now.time().strftime("%H:%M:%S")
            # Calcular hora de salida automática: entrada + 2 horas, máximo 20:30
            check_in_dt = datetime.combine(now.date(), now.time())
            salida_dt = check_in_dt + timedelta(hours=2)
            closing_time = time(20, 30)
            if salida_dt.time() > closing_time:
                salida_dt = datetime.combine(now.date(), closing_time)
            salida_str = salida_dt.time().strftime("%H:%M:%S")
            cursor.execute("INSERT OR IGNORE INTO Asistencias (id_miembro, fecha) VALUES (?, ?)", (member_id, fecha_str))
            cursor.execute("UPDATE Asistencias SET hora_entrada = ?, hora_salida = ? WHERE id_miembro = ? AND fecha = ? AND hora_entrada IS NULL", (hora_str, salida_str, member_id, fecha_str)); self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error: self.conn.rollback(); return False
    def register_check_out_db(self, member_id: int) -> bool:
        try:
            cursor = self.conn.cursor(); now = datetime.now(); fecha_str, hora_str = now.date().isoformat(), now.time().strftime("%H:%M:%S")
            cursor.execute("UPDATE Asistencias SET hora_salida = ? WHERE id_miembro = ? AND fecha = ? AND hora_salida IS NULL AND hora_entrada IS NOT NULL", (hora_str, member_id, fecha_str)); self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error: self.conn.rollback(); return False
    def get_attendance_by_date_db(self, date_str: str) -> List[Dict[str, Any]]:
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT m.id_miembro, m.nombre, m.apellido, a.hora_entrada, a.hora_salida FROM Asistencias a JOIN Miembros m ON a.id_miembro = m.id_miembro WHERE date(a.fecha) = date(?) ORDER BY a.hora_entrada", (date_str,))
            return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e: print(f"Error en get_attendance_by_date_db: {e}"); return []
    def get_all_attendance_counts(self) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor(); cursor.execute("SELECT m.id_miembro, m.nombre, m.apellido, COUNT(a.id_asistencia) as attendance_count FROM Miembros m LEFT JOIN Asistencias a ON m.id_miembro = a.id_miembro GROUP BY m.id_miembro ORDER BY attendance_count DESC, m.nombre"); return [dict(row) for row in cursor.fetchall()]
    def get_recent_attendance_dates_db(self, days_limit: int = 30) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor(); limit_date = datetime.now() - timedelta(days=days_limit); limit_date_str = limit_date.strftime("%Y-%m-%d"); cursor.execute("SELECT fecha FROM Asistencias WHERE date(fecha) >= date(?)", (limit_date_str,)); return [dict(row) for row in cursor.fetchall()]
        
    def create_trainer(self, name: str, lastname: Optional[str]) -> Optional[Trainer]:
        try:
            cursor = self.conn.cursor(); cursor.execute("INSERT INTO Entrenadores (nombre, apellido) VALUES (?, ?)", (name, lastname)); self.conn.commit(); return Trainer(id=cursor.lastrowid, name=name, lastname=lastname)
        except sqlite3.Error: self.conn.rollback(); return None
    def get_all_trainers(self) -> List[Trainer]:
        cursor = self.conn.cursor(); cursor.execute("SELECT * FROM Entrenadores ORDER BY nombre"); rows = cursor.fetchall()
        return [Trainer(id=row['id_entrenador'], name=row['nombre'], lastname=row['apellido']) for row in rows]
    def register_trainer_payment_db(self, trainer_id: int, amount: float) -> bool:
        try:
            cursor = self.conn.cursor(); now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("INSERT INTO PagosDiariosEntrenadores (id_entrenador, monto, fecha_pago) VALUES (?, ?, ?)", (trainer_id, amount, now)); self.conn.commit(); return True
        except sqlite3.Error as e: print(f"Error de base de datos en register_trainer_payment_db: {e}"); self.conn.rollback(); return False
    def get_total_trainer_payments_for_date(self, date_str: str) -> float:
        cursor = self.conn.cursor(); cursor.execute("SELECT SUM(monto) FROM PagosDiariosEntrenadores WHERE date(fecha_pago) = date(?)", (date_str,)); result = cursor.fetchone()
        return result[0] if result and result[0] is not None else 0.0
    def get_trainer_payments_by_date_db(self, date_str: str) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor(); cursor.execute("SELECT p.*, e.nombre, e.apellido FROM PagosDiariosEntrenadores p JOIN Entrenadores e ON p.id_entrenador = e.id_entrenador WHERE date(p.fecha_pago) = date(?) ORDER BY p.fecha_pago", (date_str,)); return [dict(row) for row in cursor.fetchall()]
        
    def register_expenses_db(self, admin: float, cleaning: float, trainers_total: float, otros: float = 0.0, descripcion_otros: str = "") -> bool:
        try:
            cursor = self.conn.cursor(); now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("INSERT INTO Gastos (fecha, gasto_admin, gasto_aseo, total_entrenadores, gasto_otros, descripcion_otros) VALUES (?, ?, ?, ?, ?, ?)", (now, admin, cleaning, trainers_total, otros, descripcion_otros)); self.conn.commit()
            return True
        except sqlite3.Error: self.conn.rollback(); return False
    def get_expenses_by_month_db(self) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor(); cursor.execute("SELECT strftime('%Y-%m', fecha) as month, SUM(gasto_admin) as total_admin, SUM(gasto_aseo) as total_aseo, SUM(total_entrenadores) as total_entrenadores, SUM(gasto_otros) as total_otros, SUM(gasto_admin + gasto_aseo + total_entrenadores + gasto_otros) as grand_total FROM Gastos GROUP BY month ORDER BY month DESC"); return [dict(row) for row in cursor.fetchall()]
    def get_general_expenses_by_date_db(self, date_str: str) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor(); cursor.execute("SELECT * FROM Gastos WHERE date(fecha) = date(?)", (date_str,)); return [dict(row) for row in cursor.fetchall()]

    def update_payment(self, payment_id: int, new_amount: float, new_date: str) -> bool:
        try:
            cursor = self.conn.cursor(); cursor.execute("UPDATE PagosMensualidades SET monto = ?, fecha_pago = ? WHERE id_pago = ?", (new_amount, new_date, payment_id)); self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error: self.conn.rollback(); return False

    def update_expense(self, expense_id: int, admin: float, cleaning: float, trainers_total: float, otros: float = 0.0, descripcion_otros: str = "") -> bool:
        try:
            cursor = self.conn.cursor(); cursor.execute("UPDATE Gastos SET gasto_admin = ?, gasto_aseo = ?, total_entrenadores = ?, gasto_otros = ?, descripcion_otros = ? WHERE id_gasto = ?", (admin, cleaning, trainers_total, otros, descripcion_otros, expense_id)); self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error: self.conn.rollback(); return False

    def update_trainer(self, trainer_id: int, name: str, lastname: Optional[str]) -> bool:
        try:
            cursor = self.conn.cursor(); cursor.execute("UPDATE Entrenadores SET nombre = ?, apellido = ? WHERE id_entrenador = ?", (name, lastname, trainer_id)); self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error: self.conn.rollback(); return False

    def delete_payment(self, payment_id: int) -> bool:
        try:
            cursor = self.conn.cursor(); cursor.execute("DELETE FROM PagosMensualidades WHERE id_pago = ?", (payment_id,)); self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error: self.conn.rollback(); return False
        
    # --- NUEVAS FUNCIONES PARA FILTRADO DE ESTADÍSTICAS ---
    
    def get_attendance_in_date_range_db(self, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """Obtiene todos los registros de asistencia dentro de un rango de fechas."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT a.fecha, m.nombre, m.apellido FROM Asistencias a
            JOIN Miembros m ON a.id_miembro = m.id_miembro
            WHERE date(a.fecha) BETWEEN date(?) AND date(?)
        """, (start_date.isoformat(), end_date.isoformat()))
        return [dict(row) for row in cursor.fetchall()]

    def get_payments_in_date_range_db(self, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """Obtiene todos los pagos realizados dentro de un rango de fechas."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT p.fecha_pago, p.monto, m.nombre, m.apellido FROM PagosMensualidades p
            JOIN Miembros m ON p.id_miembro = m.id_miembro
            WHERE date(p.fecha_pago) BETWEEN date(?) AND date(?)
            ORDER BY p.fecha_pago DESC
        """, (start_date.isoformat(), end_date.isoformat()))
        return [dict(row) for row in cursor.fetchall()]

    def get_active_memberships_with_types(self) -> List[Dict[str, Any]]:
        """Obtiene membresías activas con su tipo basado en el último pago válido."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT m.id_miembro, m.nombre, m.apellido,
                   p.monto, p.fecha_pago,
                   CASE
                       WHEN p.monto >= 55000 THEN 'Mensual'
                       WHEN p.monto >= 30000 THEN 'Quincenal'
                       WHEN p.monto >= 20000 THEN 'Semanal'
                       ELSE 'Diario'
                   END as tipo_pago
            FROM Miembros m
            JOIN PagosMensualidades p ON m.id_miembro = p.id_miembro
            WHERE p.fecha_pago = (
                SELECT MAX(p2.fecha_pago)
                FROM PagosMensualidades p2
                WHERE p2.id_miembro = m.id_miembro
            )
            AND (
                (p.monto >= 55000 AND julianday('now') - julianday(p.fecha_pago) < 31) OR
                (p.monto >= 30000 AND p.monto < 55000 AND julianday('now') - julianday(p.fecha_pago) < 15) OR
                (p.monto >= 20000 AND p.monto < 30000 AND julianday('now') - julianday(p.fecha_pago) < 7) OR
                (p.monto >= 4000 AND p.monto < 20000 AND date(p.fecha_pago) = date('now'))
            )
        """)
        return [dict(row) for row in cursor.fetchall()]
