# --- START OF FILE logic/statistics_logic.py ---
from typing import List, Dict, Any, Tuple
from datetime import datetime, timedelta, date
from data.database import Database
from collections import defaultdict

db = Database()

def get_date_range(period: str) -> Tuple[date, date]:
    """Función auxiliar que convierte un string de período a fechas de inicio y fin."""
    today = date.today()
    if period == "Últimos 7 días":
        start_date = today - timedelta(days=6)
        return start_date, today
    if period == "Últimos 30 días":
        start_date = today - timedelta(days=29)
        return start_date, today
    if period == "Este Mes":
        start_date = today.replace(day=1)
        return start_date, today
    if period == "Mes Pasado":
        first_day_of_this_month = today.replace(day=1)
        end_date = first_day_of_this_month - timedelta(days=1)
        start_date = end_date.replace(day=1)
        return start_date, end_date
    # Por defecto, últimos 7 días si el período no es reconocido
    return today - timedelta(days=6), today

def get_top_attending_members(start_date: date, end_date: date, limit: int = 10) -> List[Dict[str, Any]]:
    """Obtiene los miembros más asistentes DENTRO de un rango de fechas."""
    all_attendances = db.get_attendance_in_date_range_db(start_date, end_date)

    member_counts = defaultdict(int)
    for record in all_attendances:
        member_name = f"{record['nombre']} {record['apellido'] or ''}".strip()
        member_counts[member_name] += 1

    sorted_members = sorted(member_counts.items(), key=lambda item: item[1], reverse=True)

    # Nos aseguramos de que el conteo es un entero
    return [{"full_name": name, "count": int(count)} for name, count in sorted_members[:limit]]

def get_attendance_trend(start_date: date, end_date: date) -> Dict[str, Any]:
    """Calcula el número de asistencias por día para un gráfico de tendencia."""
    all_attendances = db.get_attendance_in_date_range_db(start_date, end_date)

    daily_counts = defaultdict(int)
    for record in all_attendances:
        daily_counts[record['fecha']] += 1

    trend_data = {}
    delta = end_date - start_date
    for i in range(delta.days + 1):
        day = start_date + timedelta(days=i)
        day_str = day.isoformat()
        trend_data[day_str] = daily_counts.get(day_str, 0)

    sorted_labels = sorted(trend_data.keys())
    sorted_counts = [trend_data[key] for key in sorted_labels]

    return {"labels": [datetime.strptime(d, "%Y-%m-%d").strftime("%d %b") for d in sorted_labels], "counts": sorted_counts}

def get_financial_summary(start_date: date, end_date: date) -> Dict[str, Any]:
    """Obtiene el resumen financiero (detalle de pagos) para un rango de fechas."""
    payments = db.get_payments_in_date_range_db(start_date, end_date)

    payment_details = []
    for p in payments:
        payment_details.append({
            "date": p['fecha_pago'],
            "member_name": f"{p['nombre']} {p['apellido'] or ''}".strip(),
            "amount": p['monto']
        })
    return {"payment_details": payment_details}

def get_expense_breakdown(start_date: date, end_date: date) -> Dict[str, Any]:
    """Obtiene el desglose de gastos por categoría para un rango de fechas."""
    # Get expense summary from database
    expense_summary = db.get_expenses_by_month_db()

    # Filter expenses within date range
    filtered_expenses = []
    for exp in expense_summary:
        # Parse month string to date
        month_date = datetime.strptime(exp['month'], "%Y-%m").date()
        if start_date <= month_date.replace(day=1) <= end_date:
            filtered_expenses.append(exp)

    # Aggregate expenses by category
    total_admin = sum(exp['total_admin'] or 0 for exp in filtered_expenses)
    total_cleaning = sum(exp['total_aseo'] or 0 for exp in filtered_expenses)
    total_trainers = sum(exp['total_entrenadores'] or 0 for exp in filtered_expenses)
    total_otros = sum(exp['total_otros'] or 0 for exp in filtered_expenses)

    return {
        "categories": ["Administración", "Aseo", "Entrenadores", "Otros"],
        "amounts": [total_admin, total_cleaning, total_trainers, total_otros],
        "colors": ['#00d4ff', '#ff6b6b', '#4ecdc4', '#ffe66d']
    }

def get_profit_trend(start_date: date, end_date: date) -> Dict[str, Any]:
    """Calcula la tendencia de ganancias netas (ingresos - gastos) por mes."""
    earnings_data = db.get_earnings_by_month()
    expenses_data = db.get_expenses_by_month_db()

    # Create lookup dicts
    earnings_dict = {e['month']: e['total_earnings'] for e in earnings_data}
    expenses_dict = {e['month']: e['grand_total'] for e in expenses_data}

    # Get all months in range
    months = []
    current = start_date.replace(day=1)
    while current <= end_date:
        months.append(current.strftime("%Y-%m"))
        # Move to next month
        if current.month == 12:
            current = current.replace(year=current.year + 1, month=1)
        else:
            current = current.replace(month=current.month + 1)

    # Calculate net profit for each month
    labels = []
    earnings = []
    expenses = []
    net_profits = []

    for month in months:
        earning = earnings_dict.get(month, 0)
        expense = expenses_dict.get(month, 0)
        net_profit = earning - expense

        labels.append(month)
        earnings.append(earning)
        expenses.append(expense)
        net_profits.append(net_profit)

    return {
        "labels": labels,
        "earnings": earnings,
        "expenses": expenses,
        "net_profits": net_profits
    }

def get_membership_distribution() -> Dict[str, Any]:
    """Obtiene la distribución de tipos de membresías activas."""
    active_memberships = db.get_active_memberships_with_types()

    membership_types = defaultdict(int)
    for membership in active_memberships:
        tipo = membership['tipo_pago']
        membership_types[tipo] += 1

    return {
        "types": list(membership_types.keys()),
        "counts": [float(count) for count in membership_types.values()],
        "colors": ['#00d4ff', '#ff6b6b', '#4ecdc4', '#ffe66d']
    }
