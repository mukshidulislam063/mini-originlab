import sys
import pandas as pd
import numpy as np
import json
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QFileDialog, QHBoxLayout, QMessageBox
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class OriginLike(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini-OriginLab - Step 6 (Projects + Export Graphs)")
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

        self.save_project_button = QPushButton("Save Project")
        self.save_project_button.clicked.connect(self.save_project)

        self.load_project_button = QPushButton("Load Project")
        self.load_project_button.clicked.connect(self.load_project)

        self.export_graph_button = QPushButton("Export Graph")
        self.export_graph_button.clicked.connect(self.export_graph)

        self.import_button = QPushButton("Import CSV/Excel")
        self.import_button.clicked.connect(self.import_data)

        self.export_button = QPushButton("Export CSV")
        self.export_button.clicked.connect(self.export_data)

        for btn in [
            self.plot_button,
            self.save_project_button,
            self.load_project_button,
            self.export_graph_button,
            self.import_button,
            self.export_button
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
            if items[0] and items[1]:  # need at least X,Y
                try:
                    vals = [float(it.text()) if it else None for it in items]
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

    def save_project(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Project", "", "Project Files (*.json)"
        )
        if not file_path:
            return

        # Extract table data
        rows = self.table.rowCount()
        cols = self.table.columnCount()
        headers = [self.table.horizontalHeaderItem(c).text() for c in range(cols)]
        data = []
        for i in range(rows):
            row_data = []
            for j in range(cols):
                item = self.table.item(i, j)
                row_data.append(item.text() if item else "")
            data.append(row_data)

        project = {"headers": headers, "data": data}
        with open(file_path, "w") as f:
            json.dump(project, f)

        QMessageBox.information(self, "Project Saved", f"Saved to {file_path}")

    def load_project(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Load Project", "", "Project Files (*.json)"
        )
        if not file_path:
            return

        with open(file_path, "r") as f:
            project = json.load(f)

        headers = project["headers"]
        data = project["data"]

        self.table.setRowCount(len(data))
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)

        for i in range(len(data)):
            for j in range(len(headers)):
                self.table.setItem(i, j, QTableWidgetItem(str(data[i][j])))

        QMessageBox.information(self, "Project Loaded", f"Loaded from {file_path}")

    def export_graph(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Graph", "", "PNG Image (*.png);;PDF File (*.pdf)"
        )
        if not file_path:
            return
        self.figure.savefig(file_path)
        QMessageBox.information(self, "Export Graph", f"Graph exported to {file_path}")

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