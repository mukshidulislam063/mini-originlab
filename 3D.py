import sys
import pandas as pd
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QFileDialog, QHBoxLayout, QMessageBox, QComboBox
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class OriginLike(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini-OriginLab - Step 4 (3D Plots)")
        self.setGeometry(100, 100, 1000, 700)

        self.widget = QWidget()
        self.setCentralWidget(self.widget)

        self.layout = QVBoxLayout()
        self.widget.setLayout(self.layout)

        # Table
        self.table = QTableWidget(30, 3)  # X, Y, Z
        self.table.setHorizontalHeaderLabels(["X", "Y", "Z"])
        self.layout.addWidget(self.table)

        # Buttons
        self.btn_layout = QHBoxLayout()

        self.plot_button = QPushButton("2D Plot")
        self.plot_button.clicked.connect(self.plot_data)

        self.plot3d_button = QPushButton("3D Scatter")
        self.plot3d_button.clicked.connect(self.plot_3d_scatter)

        self.surface_button = QPushButton("3D Surface")
        self.surface_button.clicked.connect(self.plot_3d_surface)

        self.contour_button = QPushButton("Contour Plot")
        self.contour_button.clicked.connect(self.plot_contour)

        self.import_button = QPushButton("Import CSV/Excel")
        self.import_button.clicked.connect(self.import_data)

        self.export_button = QPushButton("Export CSV")
        self.export_button.clicked.connect(self.export_data)

        for btn in [
            self.plot_button, self.plot3d_button,
            self.surface_button, self.contour_button,
            self.import_button, self.export_button
        ]:
            self.btn_layout.addWidget(btn)

        self.layout.addLayout(self.btn_layout)

        # Plot area
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.layout.addWidget(self.canvas)

    def get_table_data(self):
        """Extract table data into DataFrame"""
        data = []
        for row in range(self.table.rowCount()):
            items = [self.table.item(row, c) for c in range(self.table.columnCount())]
            if items[0] and items[1]:  # need at least X, Y
                try:
                    vals = [float(it.text()) if it else np.nan for it in items]
                    data.append(vals)
                except ValueError:
                    pass
        if not data:
            return None
        return pd.DataFrame(data, columns=["X", "Y", "Z"])

    def plot_data(self):
        df = self.get_table_data()
        if df is None:
            return
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.plot(df["X"], df["Y"], marker="o", linestyle="-", color="b")
        ax.set_xlabel("X Axis")
        ax.set_ylabel("Y Axis")
        ax.set_title("2D Plot")
        self.canvas.draw()

    def plot_3d_scatter(self):
        df = self.get_table_data()
        if df is None or "Z" not in df:
            QMessageBox.warning(self, "Warning", "Need X, Y, Z data for 3D Scatter")
            return
        self.figure.clear()
        ax = self.figure.add_subplot(111, projection="3d")
        ax.scatter(df["X"], df["Y"], df["Z"], c=df["Z"], cmap="viridis")
        ax.set_xlabel("X Axis")
        ax.set_ylabel("Y Axis")
        ax.set_zlabel("Z Axis")
        ax.set_title("3D Scatter Plot")
        self.canvas.draw()

    def plot_3d_surface(self):
        df = self.get_table_data()
        if df is None or "Z" not in df:
            QMessageBox.warning(self, "Warning", "Need X, Y, Z data for Surface Plot")
            return

        # Pivot into grid for surface
        try:
            pivot = df.pivot_table(index="X", columns="Y", values="Z")
            X, Y = np.meshgrid(pivot.index, pivot.columns)
            Z = pivot.values.T
        except Exception:
            QMessageBox.warning(self, "Error", "Data must form a grid for surface plot.")
            return

        self.figure.clear()
        ax = self.figure.add_subplot(111, projection="3d")
        ax.plot_surface(X, Y, Z, cmap="viridis")
        ax.set_xlabel("X Axis")
        ax.set_ylabel("Y Axis")
        ax.set_zlabel("Z Axis")
        ax.set_title("3D Surface Plot")
        self.canvas.draw()

    def plot_contour(self):
        df = self.get_table_data()
        if df is None or "Z" not in df:
            QMessageBox.warning(self, "Warning", "Need X, Y, Z data for Contour Plot")
            return

        try:
            pivot = df.pivot_table(index="X", columns="Y", values="Z")
            X, Y = np.meshgrid(pivot.index, pivot.columns)
            Z = pivot.values.T
        except Exception:
            QMessageBox.warning(self, "Error", "Data must form a grid for contour plot.")
            return

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        contour = ax.contourf(X, Y, Z, cmap="viridis")
        self.figure.colorbar(contour, ax=ax)
        ax.set_xlabel("X Axis")
        ax.set_ylabel("Y Axis")
        ax.set_title("Contour Plot")
        self.canvas.draw()

    def import_data(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open File", "", "CSV Files (*.csv);;Excel Files (*.xlsx)"
        )
        if not file_path:
            return
        if file_path.endswith(".csv"):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)
        self.table.setRowCount(len(df))
        self.table.setColumnCount(len(df.columns))
        self.table.setHorizontalHeaderLabels(df.columns)
        for i in range(len(df)):
            for j in range(len(df.columns)):
                self.table.setItem(i, j, QTableWidgetItem(str(df.iat[i, j])))

    def export_data(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save File", "", "CSV Files (*.csv)"
        )
        if not file_path:
            return
        rows = self.table.rowCount()
        cols = self.table.columnCount()
        data = []
        headers = [self.table.horizontalHeaderItem(c).text() for c in range(cols)]
        for i in range(rows):
            row_data = []
            for j in range(cols):
                item = self.table.item(i, j)
                row_data.append(item.text() if item else "")
            data.append(row_data)
        df = pd.DataFrame(data, columns=headers)
        df.to_csv(file_path, index=False)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = OriginLike()
    window.show()
    sys.exit(app.exec_())