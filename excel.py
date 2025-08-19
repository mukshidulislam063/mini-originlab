import sys
import pandas as pd
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QFileDialog, QHBoxLayout
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class OriginLike(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini-OriginLab - Step 2 (Import/Export)")
        self.setGeometry(100, 100, 900, 600)

        # Central widget
        self.widget = QWidget()
        self.setCentralWidget(self.widget)

        # Layout
        self.layout = QVBoxLayout()
        self.widget.setLayout(self.layout)

        # Table
        self.table = QTableWidget(20, 2)  # 20 rows, 2 columns (X, Y)
        self.table.setHorizontalHeaderLabels(["X", "Y"])
        self.layout.addWidget(self.table)

        # Buttons layout
        self.btn_layout = QHBoxLayout()

        # Buttons
        self.plot_button = QPushButton("Plot Graph")
        self.plot_button.clicked.connect(self.plot_data)

        self.import_button = QPushButton("Import CSV/Excel")
        self.import_button.clicked.connect(self.import_data)

        self.export_button = QPushButton("Export CSV")
        self.export_button.clicked.connect(self.export_data)

        # Add buttons to layout
        self.btn_layout.addWidget(self.plot_button)
        self.btn_layout.addWidget(self.import_button)
        self.btn_layout.addWidget(self.export_button)
        self.layout.addLayout(self.btn_layout)

        # Matplotlib canvas
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.layout.addWidget(self.canvas)

    def plot_data(self):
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
            return

        df = pd.DataFrame(data, columns=["X", "Y"])

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.plot(df["X"], df["Y"], marker="o", linestyle="-", color="b")
        ax.set_xlabel("X Axis")
        ax.set_ylabel("Y Axis")
        ax.set_title("Plot from Table/CSV")
        self.canvas.draw()

    def import_data(self):
        # File dialog
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open File", "", "CSV Files (*.csv);;Excel Files (*.xlsx)"
        )
        if not file_path:
            return

        # Read file
        if file_path.endswith(".csv"):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)

        # Show in table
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

        # Extract data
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