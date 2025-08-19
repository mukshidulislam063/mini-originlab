import sys
import pandas as pd
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QFileDialog, QHBoxLayout, QMessageBox, QInputDialog
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class OriginLike(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini-OriginLab - Step 5 (Analysis Tools)")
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

        self.polyfit_button = QPushButton("Polynomial Fit")
        self.polyfit_button.clicked.connect(self.poly_fit)

        self.fft_button = QPushButton("Fourier Transform")
        self.fft_button.clicked.connect(self.do_fft)

        self.stats_button = QPushButton("Statistics")
        self.stats_button.clicked.connect(self.basic_stats)

        self.import_button = QPushButton("Import CSV/Excel")
        self.import_button.clicked.connect(self.import_data)

        self.export_button = QPushButton("Export CSV")
        self.export_button.clicked.connect(self.export_data)

        for btn in [
            self.plot_button, self.polyfit_button,
            self.fft_button, self.stats_button,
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
            if items[0] and items[1]:  # need X, Y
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

    def poly_fit(self):
        df = self.get_table_data()
        if df is None:
            return

        degree, ok = QInputDialog.getInt(
            self, "Polynomial Fit", "Enter polynomial degree:", 2, 1, 10
        )
        if not ok:
            return

        x = df["X"].values
        y = df["Y"].values

        coeffs = np.polyfit(x, y, degree)
        poly_eq = np.poly1d(coeffs)
        y_fit = poly_eq(x)

        ax = self.figure.gca()
        ax.plot(x, y_fit, color="red", linewidth=2,
                label=f"Poly deg {degree}: {np.array2string(coeffs, precision=2)}")
        ax.legend()
        self.canvas.draw()

        QMessageBox.information(self, "Polynomial Fit", f"Equation:\n{poly_eq}")

    def do_fft(self):
        df = self.get_table_data()
        if df is None:
            return

        y = df["Y"].values
        N = len(y)
        fft_vals = np.fft.fft(y)
        freqs = np.fft.fftfreq(N, d=1)  # assumes step=1

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.plot(freqs[:N // 2], np.abs(fft_vals)[:N // 2], color="purple")
        ax.set_xlabel("Frequency")
        ax.set_ylabel("Amplitude")
        ax.set_title("Fourier Transform (FFT)")
        self.canvas.draw()

    def basic_stats(self):
        df = self.get_table_data()
        if df is None:
            return

        y = df["Y"].dropna()
        mean = y.mean()
        std = y.std()
        minimum = y.min()
        maximum = y.max()
        corr = df["X"].corr(df["Y"])

        msg = (f"Statistics for Y:\n"
               f"Mean = {mean:.4f}\n"
               f"Std Dev = {std:.4f}\n"
               f"Min = {minimum:.4f}\n"
               f"Max = {maximum:.4f}\n\n"
               f"Correlation(X,Y) = {corr:.4f}")
        QMessageBox.information(self, "Statistics", msg)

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