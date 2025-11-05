# --- START OF FILE ui/widgets/graph_widget.py ---
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
from matplotlib.patches import FancyBboxPatch
from matplotlib import cm
import matplotlib.patches as mpatches

class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=4, height=3, dpi=80):  # Tamaño más pequeño para laptops
        # Modern dark theme with gradients
        plt.style.use('dark_background')
        fig = Figure(figsize=(width, height), dpi=dpi, facecolor='#1a1a2e')
        self.axes = fig.add_subplot(111)
        self.axes.set_facecolor('#16213e')

        # Modern styling con fuente más pequeña
        self.axes.tick_params(axis='x', colors='#a8dadc', labelsize=8)
        self.axes.tick_params(axis='y', colors='#a8dadc', labelsize=8)
        self.axes.xaxis.label.set_color('#f1faee')
        self.axes.yaxis.label.set_color('#f1faee')
        self.axes.title.set_color('#f1faee')

        # Remove spines for cleaner look
        for spine in self.axes.spines.values():
            spine.set_edgecolor('#a8dadc')
            spine.set_linewidth(0.5)

        # Grid styling
        self.axes.grid(True, alpha=0.3, color='#a8dadc', linestyle='--', linewidth=0.5)

        super(MplCanvas, self).__init__(fig)

class GraphWidget(QWidget):
    def __init__(self, *args, **kwargs):
        super(GraphWidget, self).__init__(*args, **kwargs)
        layout = QVBoxLayout()
        self.canvas = MplCanvas(self, width=6, height=4, dpi=80)  # Tamaño más pequeño para laptops
        layout.addWidget(self.canvas)
        self.setLayout(layout)

    def plot_bar_chart(self, x_data: list, y_data: list, title: str = "", x_label: str = "", y_label: str = "", color_palette='Blues'):
        """Modern bar chart with gradients and improved styling"""
        try:
            self.canvas.axes.clear()
            self._reset_axes_style()

            # Create gradient colors
            cmap = cm.get_cmap(color_palette)
            colors = [cmap(0.4 + 0.4 * i / len(x_data)) for i in range(len(x_data))]

            # Create bars with rounded edges effect
            bars = self.canvas.axes.bar(x_data, y_data, color=colors, alpha=0.8,
                                      edgecolor='#a8dadc', linewidth=1)

            # Add value labels on bars (solo si no hay demasiadas barras)
            if len(bars) <= 10:
                for bar, value in zip(bars, y_data):
                    height = bar.get_height()
                    if height > 0:
                        self.canvas.axes.text(bar.get_x() + bar.get_width()/2., height + max(y_data)*0.01,
                                            f'{int(value)}', ha='center', va='bottom',
                                            fontsize=8, color='#f1faee', fontweight='bold')

            self.canvas.axes.set_title(f"📊 {title}", fontsize=12, weight='bold',
                                     color='#f1faee', pad=15)
            self.canvas.axes.set_xlabel(x_label, fontsize=10, color='#f1faee', labelpad=8)
            self.canvas.axes.set_ylabel(y_label, fontsize=10, color='#f1faee', labelpad=8)

            # Integer ticks for Y axis
            max_y = max(y_data) if y_data else 1
            self.canvas.axes.yaxis.set_major_locator(MaxNLocator(integer=True))
            self.canvas.axes.set_ylim(0, max(1, np.ceil(max_y * 1.15)))

            # Rotate x labels if too many
            if len(x_data) > 7:
                self.canvas.axes.tick_params(axis='x', rotation=45, ha='right')

            self.canvas.figure.tight_layout()
            self.canvas.draw()
        except Exception as e:
            print(f"Error al dibujar el gráfico de barras: {e}")

    def plot_line_chart(self, x_data: list, y_data: list, title: str = "", x_label: str = "",
                       y_label: str = "", color='#00d4ff', marker='o'):
        """Modern line chart with smooth curves and markers"""
        try:
            self.canvas.axes.clear()
            self._reset_axes_style()

            # Smooth line with markers
            line = self.canvas.axes.plot(x_data, y_data, color=color, linewidth=3,
                                       marker=marker, markersize=8, markerfacecolor=color,
                                       markeredgecolor='#f1faee', markeredgewidth=2,
                                       alpha=0.9)[0]

            # Add subtle fill under the line
            self.canvas.axes.fill_between(x_data, y_data, alpha=0.1, color=color)

            # Add data points with values
            for i, (x, y) in enumerate(zip(x_data, y_data)):
                if i % max(1, len(x_data)//10) == 0:  # Show every nth label to avoid crowding
                    self.canvas.axes.annotate(f'{int(y)}', (x, y),
                                            xytext=(0, 10), textcoords='offset points',
                                            ha='center', fontsize=9, color='#f1faee',
                                            bbox=dict(boxstyle='round,pad=0.3',
                                                     facecolor='#16213e', alpha=0.8))

            self.canvas.axes.set_title(f"📈 {title}", fontsize=12, weight='bold',
                                     color='#f1faee', pad=15)
            self.canvas.axes.set_xlabel(x_label, fontsize=10, color='#f1faee', labelpad=8)
            self.canvas.axes.set_ylabel(y_label, fontsize=10, color='#f1faee', labelpad=8)

            # Integer ticks for Y axis
            max_y = max(y_data) if y_data else 1
            self.canvas.axes.yaxis.set_major_locator(MaxNLocator(integer=True))
            self.canvas.axes.set_ylim(0, max(1, np.ceil(max_y * 1.2)))

            self.canvas.figure.tight_layout()
            self.canvas.draw()
        except Exception as e:
            print(f"Error al dibujar el gráfico de líneas: {e}")

    def plot_pie_chart(self, labels: list, sizes: list, title: str = "", colors=None):
        """Modern pie chart with custom colors and styling"""
        try:
            self.canvas.axes.clear()
            self._reset_axes_style()

            # Validar datos de entrada
            if not labels or not sizes:
                print("No hay datos para mostrar en el gráfico circular")
                return

            # Filtrar valores NaN e inválidos
            valid_data = [(label, size) for label, size in zip(labels, sizes)
                         if size is not None and size > 0 and not (isinstance(size, float) and np.isnan(size))]

            if not valid_data:
                print("No hay datos válidos para mostrar en el gráfico circular")
                return

            labels, sizes = zip(*valid_data)

            # Convertir a listas para asegurar compatibilidad
            labels = list(labels)
            sizes = [int(s) for s in sizes]

            # Convert to numpy array
            sizes = np.array(sizes)

            if colors is None:
                # Modern color palette
                colors = ['#00d4ff', '#ff6b6b', '#4ecdc4', '#ffe66d', '#a8dadc', '#ff9ff3']

            # Asegurar que tenemos suficientes colores
            while len(colors) < len(sizes):
                colors.extend(colors)

            colors = colors[:len(sizes)]

            # Create pie chart
            wedges, texts, autotexts = self.canvas.axes.pie(sizes, labels=labels, colors=colors,
                                                          autopct='%1.1f%%', startangle=90,
                                                          pctdistance=0.85, labeldistance=1.1)

            # Style the percentage text
            for autotext in autotexts:
                autotext.set_color('#16213e')
                autotext.set_fontsize(10)
                autotext.set_fontweight('bold')

            # Style the labels
            for text in texts:
                text.set_color('#f1faee')
                text.set_fontsize(11)
                text.set_fontweight('bold')

            # Add center circle for donut effect
            centre_circle = plt.Circle((0,0), 0.70, fc='#16213e')
            self.canvas.axes.add_artist(centre_circle)

            # Equal aspect ratio ensures that pie is drawn as a circle
            self.canvas.axes.axis('equal')

            self.canvas.axes.set_title(f"🥧 {title}", fontsize=12, weight='bold',
                                     color='#f1faee', pad=15)

            self.canvas.figure.tight_layout()
            self.canvas.draw()
        except Exception as e:
            print(f"Error al dibujar el gráfico circular: {e}")

    def plot_dual_axis_chart(self, x_data: list, y1_data: list, y2_data: list,
                           title: str = "", y1_label: str = "", y2_label: str = "",
                           y1_color='#00d4ff', y2_color='#ff6b6b'):
        """Dual axis chart for comparing two metrics"""
        try:
            self.canvas.axes.clear()
            self._reset_axes_style()

            # Create twin axes
            ax2 = self.canvas.axes.twinx()

            # Plot first dataset
            line1 = self.canvas.axes.plot(x_data, y1_data, color=y1_color, linewidth=3,
                                        marker='o', markersize=6, label=y1_label)[0]

            # Plot second dataset on twin axis
            line2 = ax2.plot(x_data, y2_data, color=y2_color, linewidth=3,
                           marker='s', markersize=6, label=y2_label)[0]

            # Style axes
            self.canvas.axes.tick_params(axis='y', colors=y1_color)
            ax2.tick_params(axis='y', colors=y2_color)
            ax2.yaxis.label.set_color(y2_color)

            # Add subtle fills
            self.canvas.axes.fill_between(x_data, y1_data, alpha=0.1, color=y1_color)
            ax2.fill_between(x_data, y2_data, alpha=0.1, color=y2_color)

            self.canvas.axes.set_title(f"📊 {title}", fontsize=12, weight='bold',
                                     color='#f1faee', pad=15)
            self.canvas.axes.set_xlabel("Período", fontsize=10, color='#f1faee', labelpad=8)
            self.canvas.axes.set_ylabel(y1_label, fontsize=10, color=y1_color, labelpad=8)
            ax2.set_ylabel(y2_label, fontsize=10, color=y2_color, labelpad=8)

            # Integer ticks
            self.canvas.axes.yaxis.set_major_locator(MaxNLocator(integer=True))
            ax2.yaxis.set_major_locator(MaxNLocator(integer=True))

            # Combined legend
            lines = [line1, line2]
            labels = [y1_label, y2_label]
            self.canvas.axes.legend(lines, labels, loc='upper left',
                                  facecolor='#16213e', edgecolor='#a8dadc')

            self.canvas.figure.tight_layout()
            self.canvas.draw()
        except Exception as e:
            print(f"Error al dibujar el gráfico dual: {e}")

    def _reset_axes_style(self):
        """Reset axes to modern styling"""
        self.canvas.axes.set_facecolor('#16213e')
        self.canvas.axes.tick_params(axis='x', colors='#a8dadc', labelsize=10)
        self.canvas.axes.tick_params(axis='y', colors='#a8dadc', labelsize=10)
        self.canvas.axes.xaxis.label.set_color('#f1faee')
        self.canvas.axes.yaxis.label.set_color('#f1faee')
        self.canvas.axes.title.set_color('#f1faee')

        # Grid styling
        self.canvas.axes.grid(True, alpha=0.3, color='#a8dadc', linestyle='--', linewidth=0.5)

        # Spines
        for spine in self.canvas.axes.spines.values():
            spine.set_edgecolor('#a8dadc')
            spine.set_linewidth(0.5)
