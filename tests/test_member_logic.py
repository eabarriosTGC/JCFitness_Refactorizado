from logic import member_logic
from data.database import Database
import os

# Test para asegurar que podemos añadir y luego encontrar un miembro.
def test_add_and_get_member():
    # Usamos una BD de prueba en memoria para no tocar la real
    db = Database(db_path=":memory:") 
    # Necesitas una función para crear las tablas en la BD de prueba
    # db.create_tables() 

    # 1. Acción
    new_member = member_logic.add_member("Test", "User", "Masculino")
    
    # 2. Verificación
    assert new_member is not None
    assert new_member.name == "Test"
    
    all_members = member_logic.get_all_members()
    assert len(all_members) == 1
    assert all_members[0].name == "Test"