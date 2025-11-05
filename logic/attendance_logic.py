# --- START OF FILE logic/attendance_logic.py ---
from typing import List
from datetime import datetime, date
from data.database import Database
from logic import payment_logic, member_logic
from logic.exceptions import PaymentRequiredError, AttendanceError

db = Database()

def register_check_in(member_id: int):
    member = member_logic.get_member_by_id(member_id)
    if not member: raise ValueError("Miembro no encontrado")
    if not payment_logic.is_payment_active(member_id):
        raise PaymentRequiredError(member_name=f"{member.name} {member.lastname or ''}")
    existing_record = db.get_today_attendance(member_id)
    if existing_record and existing_record['hora_entrada']:
        raise AttendanceError("El miembro ya registró su entrada hoy.")
    if not db.register_check_in_db(member_id):
        raise Exception("Error de base de datos al registrar entrada.")
    return True

def register_check_out(member_id: int):
    if not db.register_check_out_db(member_id):
        raise AttendanceError("No se pudo registrar salida. Verifique si ya salió o si nunca registró entrada hoy.")
    return True

def get_attendance_records_for_date(selected_date: date) -> List[dict]:
    records = db.get_attendance_by_date_db(selected_date.isoformat())
    for record in records:
        total_time_str = ""
        h_in, h_out = record.get('hora_entrada'), record.get('hora_salida')
        if h_in and h_out:
            try:
                t_in, t_out = datetime.strptime(h_in, "%H:%M:%S"), datetime.strptime(h_out, "%H:%M:%S")
                seconds = (t_out - t_in).total_seconds()
                hours, minutes = int(seconds // 3600), int((seconds % 3600) // 60)
                total_time_str = f"{hours}h {minutes}m"
            except ValueError: total_time_str = "Error"
        record['total_time'] = total_time_str
    return records