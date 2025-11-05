# --- START OF FILE logic/dashboard_logic.py ---
from datetime import date, datetime, timedelta

from data.database import Database
from logic import membership_logic

db = Database()

def get_dashboard_summary() -> dict:
    """
    Calcula y devuelve todos los KPIs necesarios para el Dashboard,
    implementando la lógica de check-out automático de 2 horas.
    """
    today_str = date.today().isoformat()
    now = datetime.now()
    
    # 1. Ganancias de Hoy (sin cambios)
    daily_earnings = db.get_daily_earnings(today_str)
    todays_earnings = sum(item['monto'] for item in daily_earnings)
    
    # 2. Miembros Presentes Hoy (LÓGICA MEJORADA)
    todays_attendance_records = db.get_attendance_by_date_db(today_str)
    currently_present_count = 0
    
    # Iteramos sobre cada persona que vino hoy
    for record in todays_attendance_records:
        # Si no tiene hora de entrada, es un dato anómalo, no está presente.
        if not record['hora_entrada']:
            continue

        try:
            check_in_time_str = record['hora_entrada']
            check_in_datetime = datetime.combine(date.today(), datetime.strptime(check_in_time_str, "%H:%M:%S").time())

            # Si tiene hora de salida registrada, verificar si la hora actual está dentro del rango
            if record['hora_salida']:
                check_out_time_str = record['hora_salida']
                check_out_datetime = datetime.combine(date.today(), datetime.strptime(check_out_time_str, "%H:%M:%S").time())
                if check_in_datetime <= now <= check_out_datetime:
                    currently_present_count += 1
            else:
                # Si no tiene salida registrada (caso raro), aplicar regla de 2 horas
                time_difference = now - check_in_datetime
                if time_difference.total_seconds() < (2 * 3600):
                    currently_present_count += 1

        except (ValueError, TypeError):
            # Ignoramos registros con formato de hora incorrecto
            continue

    # 3. Membresías Activas (sin cambios, reutilizamos la lógica existente)
    active_memberships = membership_logic.get_active_memberships()
    active_memberships_count = len(active_memberships)
    
    # 4. Membresías por Vencer (sin cambios)
    expiring_count = sum(1 for m in active_memberships if m['days_left'] <= 7)
            
    # 5. Empaquetamos todo en el diccionario final
    return {
        "todays_earnings": todays_earnings,
        "present_members": currently_present_count, # Usamos el nuevo conteo "en vivo"
        "active_memberships": active_memberships_count,
        "expiring_memberships": expiring_count
    }