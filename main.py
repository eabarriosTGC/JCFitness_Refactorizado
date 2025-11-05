# --- START OF FILE main.py ---
import sys
import os
from PyQt6.QtWidgets import QApplication, QMessageBox

# Añade la raíz del proyecto al path para que las importaciones funcionen
try:
    base_path = sys._MEIPASS
except AttributeError:
    base_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, base_path)

from data.database import check_database_connection
from ui.main_window import GymApp

def main():
    """Punto de entrada principal de la aplicación JCFitness."""
    app = QApplication(sys.argv)
    
    if not check_database_connection():
        QMessageBox.critical(
            None, 
            "Error Crítico de Base de Datos", 
            "No se pudo establecer conexión con la base de datos.\n"
            "Verifique los permisos de la carpeta ~/.config/JCFitness o ejecute 'python data/database_setup.py' de nuevo.\n\n"
            "La aplicación se cerrará."
        )
        sys.exit(1)

    window = GymApp()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()