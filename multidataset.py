import sys
import pandas as pd
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QFileDialog, QHBoxLayout, QMessageBox
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class OriginLike(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini-OriginLab - Step 3 (Multiple Plots + Regression)")
        self.setGeometry(100, 100, 1000, 650)

        self.widget = QWidget()
        self.setCentralWidget(self.widget)

        self.layout = QVBoxLayout()
        self.widget.setLayout(self.layout)

        # Table
        self.table = QTableWidget(20, 2)  # X, Y
        self.table.setHorizontalHeaderLabels(["X", "Y"])
        self.layout.addWidget(self.table)

        # Buttons
        self.btn_layout = QHBoxLayout()

        self.plot_button = QPushButton("Plot Data")
        self.plot_button.clicked.connect(self.plot_data)

        self.add_plot_button = QPushButton("Add Another Plot")
        self.add_plot_button.clicked.connect(self.add_plot)

        self.regression_button = QPushButton("Linear Regression")
        self.regression_button.clicked.connect(self.linear_regression)

        self.import_button = QPushButton("Import CSV/Excel")
        self.import_button.clicked.connect(self.import_data)

        self.export_button = QPushButton("Export CSV")
        self.export_button.clicked.connect(self.export_data)

        # Add buttons
        for btn in [
            self.plot_button,
            self.add_plot_button,
            self.regression_button,
            self.import_button,
            self.export_button,
        ]:
            self.btn_layout.addWidget(btn)
        self.layout.addLayout(self.btn_layout)

        # Plot area
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.layout.addWidget(self.canvas)

        # Store multiple plots
        self.plots = []

    def get_table_data(self):
        """Extract table data into DataFrame"""
        data = []
        for row in range(self.table.rowCount()):
            x_item = self.table.item(row, 0)
            y_item = self.table.item(row, 1)
            if x_item and y_item:
                try:
                    x = float(x_item.text())
                    y = float(y_item.text())
                    data.append((x, y))
                except ValueError:
                    pass
        if not data:
            return None
        return pd.DataFrame(data, columns=["X", "Y"])

    def plot_data(self):
        df = self.get_table_data()
        if df is None:
            return

        # Clear figure for fresh plot
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        # Plot existing plots + new one
        self.plots = [df]  # reset with fresh plot
        for i, d in enumerate(self.plots):
            ax.plot(d["X"], d["Y"], marker="o", linestyle="-", label=f"Dataset {i+1}")

        ax.set_xlabel("X Axis")
        ax.set_ylabel("Y Axis")
        ax.set_title("Multiple Plots with Regression")
        ax.legend()
        self.canvas.draw()

    def add_plot(self):
        df = self.get_table_data()
        if df is None:
            return

        ax = self.figure.gca()
        self.plots.append(df)  # add new dataset
        i = len(self.plots)
        ax.plot(df["X"], df["Y"], marker="s", linestyle="--", label=f"Dataset {i}")
        ax.legend()
        self.canvas.draw()

    def linear_regression(self):
        df = self.get_table_data()
        if df is None:
            return

        x = df["X"].values
        y = df["Y"].values

        # Fit line y = m*x + c
        coeffs = np.polyfit(x, y, 1)
        m, c = coeffs
        y_fit = m * x + c

        # Plot fit line
        ax = self.figure.gca()
        ax.plot(x, y_fit, color="red", linewidth=2, label=f"Fit: y={m:.2f}x+{c:.2f}")
        ax.legend()
        self.canvas.draw()

        # Show result
        QMessageBox.information(
            self, "Linear Regression", f"Equation: y = {m:.4f}x + {c:.4f}"
        )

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