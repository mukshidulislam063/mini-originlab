import sys
import pandas as pd
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QFileDialog
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class OriginLike(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini-OriginLab - Step 1")
        self.setGeometry(100, 100, 800, 600)

        # Central widget
        self.widget = QWidget()
        self.setCentralWidget(self.widget)

        # Layout
        self.layout = QVBoxLayout()
        self.widget.setLayout(self.layout)

        # Table for data
        self.table = QTableWidget(10, 2)  # 10 rows, 2 columns (X, Y)
        self.table.setHorizontalHeaderLabels(["X", "Y"])
        self.layout.addWidget(self.table)

        # Button to plot
        self.plot_button = QPushButton("Plot Graph")
        self.plot_button.clicked.connect(self.plot_data)
        self.layout.addWidget(self.plot_button)

        # Matplotlib canvas
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.layout.addWidget(self.canvas)

    def plot_data(self):
        # Extract data from table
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
                    pass  # Ignore invalid entries

        if not data:
            return

        df = pd.DataFrame(data, columns=["X", "Y"])

        # Clear figure
        self.figure.clear()

        # Plot
        ax = self.figure.add_subplot(111)
        ax.plot(df["X"], df["Y"], marker="o", linestyle="-", color="b")
        ax.set_xlabel("X Axis")
        ax.set_ylabel("Y Axis")
        ax.set_title("Basic Plot")

        # Refresh canvas
        self.canvas.draw()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = OriginLike()
    window.show()
    sys.exit(app.exec_())