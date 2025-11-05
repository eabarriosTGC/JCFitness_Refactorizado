# --- START OF FILE logic/exceptions.py ---

class JCFitnessError(Exception):
    """
    Clase base para todas las excepciones personalizadas de la aplicación.
    Esto permite atrapar todos nuestros errores de negocio con un solo 'except'.
    """
    pass

class PaymentRequiredError(JCFitnessError):
    """
    Se lanza cuando un miembro intenta realizar una acción (como registrar asistencia)
    sin tener una forma de pago activa.
    """
    def __init__(self, member_name: str):
        self.message = f"El miembro {member_name} no tiene una membresía activa ni ha pagado el día de hoy."
        super().__init__(self.message)

class AttendanceError(JCFitnessError):
    """
    Se lanza si hay un problema lógico al registrar una asistencia,
    como intentar entrar dos veces o salir sin haber entrado.
    """
    pass

class MembershipAlreadyActiveError(JCFitnessError):
    """
    Se lanza cuando se intenta registrar un pago para un miembro que ya tiene una membresía activa.
    """
    def __init__(self, member_name: str, expiration_date: str):
        self.message = f"El miembro {member_name} ya tiene una membresía activa hasta {expiration_date}."
        super().__init__(self.message)
