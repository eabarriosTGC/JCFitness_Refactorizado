# TODO: Mejorar Estética de JCFitness App

## Tareas Pendientes
- [x] Agregar funcionalidad de cambio de tema dinámico
- [x] Mejorar estilos CSS con sombras, bordes redondeados y efectos hover
- [x] Agregar botón de toggle de tema en el Dashboard
- [x] Actualizar estilos de botones, tablas y formularios para look moderno
- [x] Probar la interfaz en ambos temas
- [x] Corregir error NaN en gráficos circulares
- [x] Optimizar tamaño de gráficos para laptops
- [x] Reorganizar layout de pestaña Finanzas

## Información Recopilada
- La app usa PyQt6 con estilos CSS-like definidos en ui/interface.py
- Hay temas claro y oscuro disponibles, pero no dinámicos
- El dashboard es la página principal, ideal para el botón de tema
- Los gráficos usan tema oscuro por defecto y no necesitan cambio

## Plan de Cambios
- [x] Modificar ui/interface.py: Agregar función para cambiar tema, mejorar estilos con sombras y bordes redondeados
- [x] Modificar ui/main_window.py: Agregar método para aplicar tema dinámicamente
- [x] Modificar DashboardPage en ui/interface.py: Agregar botón de toggle de tema
- [x] Mejorar estilos generales: Botones con hover, tablas con mejor apariencia, etc.
