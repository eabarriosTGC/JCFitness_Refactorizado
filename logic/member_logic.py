# --- START OF FILE logic/member_logic.py ---

from typing import List, Optional
from data.database import Database
from data.models import Member

db = Database()

def add_member(name: str, lastname: Optional[str], gender: Optional[str]) -> Optional[Member]:
    """
    Añade un nuevo miembro, validando que el nombre no esté vacío.
    """
    if not name or not name.strip():
        raise ValueError("El nombre del miembro no puede estar vacío.")

    clean_name = name.strip()
    clean_lastname = lastname.strip() if lastname else None
    return db.create_member(clean_name, clean_lastname, gender)

def get_member_by_id(member_id: int) -> Optional[Member]:
    """
    Busca un miembro específico por su ID.
    """
    return db.get_member_by_id(member_id)

def get_all_members() -> List[Member]:
    """
    Obtiene una lista de todos los miembros registrados.
    """
    return db.get_all_members()

def find_members_by_name(search_term: str) -> List[Member]:
    """
    Busca miembros cuyo nombre o apellido contenga el término de búsqueda.
    """
    if not search_term or not search_term.strip():
        return get_all_members()
        
    all_members = db.get_all_members()
    search_term_lower = search_term.lower()
    
    return [
        member for member in all_members
        if search_term_lower in member.name.lower() or \
           (member.lastname and search_term_lower in member.lastname.lower())
    ]

def update_member_info(member_id: int, name: str, lastname: Optional[str], gender: Optional[str]) -> bool:
    """
    Actualiza la información de un miembro, validando que el nombre no esté vacío.
    """
    if not name or not name.strip():
        raise ValueError("El nombre para actualizar no puede estar vacío.")
        
    clean_name = name.strip()
    clean_lastname = lastname.strip() if lastname else None

    return db.update_member(member_id, clean_name, clean_lastname, gender)

def remove_member(member_id: int) -> bool:
    """
    Elimina un miembro del sistema.
    """
    return db.delete_member(member_id)