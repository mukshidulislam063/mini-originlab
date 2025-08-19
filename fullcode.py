"""
Mini-OriginLab - Step 7
Features:
 - Tabbed UI: multiple worksheets/plots
 - Data table per tab (works like workbooks)
 - Embedded script console to run Python automation (has access to `app_api`)
 - Advanced analysis: one-way ANOVA, correlation matrix + heatmap
 - All previous features: import/export, save/load project, polyfit, FFT, 3D plots, export graphs
"""

import sys
import json
import numpy as np
import pandas as pd
from scipy import stats
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox,
    QTabWidget, QTextEdit, QLabel, QSplitter, QSizePolicy, QInputDialog
)
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# ---------- Helper widget: a sheet containing table + canvas ----------
class SheetWidget(QWidget):
    def __init__(self, name="Sheet"):
        super().__init__()
        self.name = name
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        # Table (start with 30 rows, 3 columns)
        self.table = QTableWidget(30, 3)
        self.table.setHorizontalHeaderLabels(["X", "Y", "Z"])
        self.layout.addWidget(self.table)

        # Buttons row for this sheet
        btn_row = QHBoxLayout()
        self.plot2d_btn = QPushButton("Plot 2D")
        self.plot3d_btn = QPushButton("3D Scatter")
        self.surface_btn = QPushButton("3D Surface")
        self.polyfit_btn = QPushButton("Poly Fit")
        self.fft_btn = QPushButton("FFT")
        self.stats_btn = QPushButton("Stats")
        for b in [self.plot2d_btn, self.plot3d_btn, self.surface_btn,
                  self.polyfit_btn, self.fft_btn, self.stats_btn]:
            btn_row.addWidget(b)
        self.layout.addLayout(btn_row)

        # Plot canvas
        self.figure = Figure(figsize=(5, 4))
        self.canvas = FigureCanvas(self.figure)
        self.layout.addWidget(self.canvas, stretch=1)

    def get_dataframe(self):
        data = []
        cols = self.table.columnCount()
        for r in range(self.table.rowCount()):
            items = [self.table.item(r, c) for c in range(cols)]
            if items and items[0] and items[1]:  # need X and Y at least
                try:
                    vals = [float(it.text()) if it else np.nan for it in items]
                    data.append(vals)
                except ValueError:
                    pass
        if not data:
            return None
        # Make sure columns exist and named
        cols_names = []
        for c in range(self.table.columnCount()):
            hdr = self.table.horizontalHeaderItem(c)
            cols_names.append(hdr.text() if hdr else f"col{c}")
        df = pd.DataFrame(data, columns=cols_names)
        return df

# ---------- Main application ----------
class OriginLikeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini-OriginLab - Step 7 (Automation + Advanced Analysis)")
        self.setGeometry(80, 80, 1200, 800)

        # Central splitter: left = tabs, right = script console & logs
        central = QWidget()
        central_layout = QHBoxLayout()
        central.setLayout(central_layout)
        self.setCentralWidget(central)

        # Left side: Tab widget (multiple sheets)
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_widget.setLayout(left_layout)

        # Top control buttons (sheet-level)
        top_btns = QHBoxLayout()
        self.new_sheet_btn = QPushButton("New Sheet")
        self.close_sheet_btn = QPushButton("Close Sheet")
        self.import_btn = QPushButton("Import CSV/Excel")
        self.export_btn = QPushButton("Export CSV")
        self.save_project_btn = QPushButton("Save Project")
        self.load_project_btn = QPushButton("Load Project")
        self.export_graph_btn = QPushButton("Export Current Graph")
        for b in [self.new_sheet_btn, self.close_sheet_btn, self.import_btn,
                  self.export_btn, self.save_project_btn, self.load_project_btn,
                  self.export_graph_btn]:
            top_btns.addWidget(b)
        left_layout.addLayout(top_btns)

        # Tab widget
        self.tabs = QTabWidget()
        left_layout.addWidget(self.tabs, stretch=1)

        # Add initial sheet
        self.add_sheet("Sheet1")

        # Connect top-level buttons
        self.new_sheet_btn.clicked.connect(self.handle_new_sheet)
        self.close_sheet_btn.clicked.connect(self.handle_close_sheet)
        self.import_btn.clicked.connect(self.handle_import)
        self.export_btn.clicked.connect(self.handle_export)
        self.save_project_btn.clicked.connect(self.handle_save_project)
        self.load_project_btn.clicked.connect(self.handle_load_project)
        self.export_graph_btn.clicked.connect(self.handle_export_graph)

        # Right side: script console and output/log
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        right_widget.setLayout(right_layout)

        right_layout.addWidget(QLabel("Script Console (write Python, then press Run):"))
        self.script_edit = QTextEdit()
        self.script_edit.setPlainText("# Example:\n# df = app_api['active_sheet'].get_dataframe()\n# print(df.head())\n")
        right_layout.addWidget(self.script_edit, stretch=1)

        run_row = QHBoxLayout()
        self.run_script_btn = QPushButton("Run Script")
        self.clear_log_btn = QPushButton("Clear Log")
        run_row.addWidget(self.run_script_btn)
        run_row.addWidget(self.clear_log_btn)
        right_layout.addLayout(run_row)

        right_layout.addWidget(QLabel("Console Output:"))
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        right_layout.addWidget(self.log_output, stretch=1)

        # Connect script buttons
        self.run_script_btn.clicked.connect(self.run_script)
        self.clear_log_btn.clicked.connect(lambda: self.log_output.clear())

        # Put left/right in central layout (splitter)
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        central_layout.addWidget(splitter)

        # App-level API available inside script console (careful: local execution)
        self.app_api = {
            'app': self,
            'sheets': self.tabs,
            'active_sheet': self.current_sheet(),
            # helper functions will be updated dynamically before running a script
        }

        # Wire sheet-level buttons when sheets are created
        self.tabs.currentChanged.connect(self.on_tab_changed)

    # ---------- Sheet management ----------
    def add_sheet(self, name=None):
        if name is None:
            name = f"Sheet{self.tabs.count()+1}"
        sheet = SheetWidget(name)
        index = self.tabs.addTab(sheet, name)
        self.tabs.setCurrentIndex(index)

        # Connect sheet's own button actions
        sheet.plot2d_btn.clicked.connect(lambda _, s=sheet: self.plot_2d(s))
        sheet.plot3d_btn.clicked.connect(lambda _, s=sheet: self.plot_3d_scatter(s))
        sheet.surface_btn.clicked.connect(lambda _, s=sheet: self.plot_3d_surface(s))
        sheet.polyfit_btn.clicked.connect(lambda _, s=sheet: self.poly_fit_dialog(s))
        sheet.fft_btn.clicked.connect(lambda _, s=sheet: self.do_fft(s))
        sheet.stats_btn.clicked.connect(lambda _, s=sheet: self.basic_stats(s))

    def handle_new_sheet(self):
        self.add_sheet()

    def handle_close_sheet(self):
        idx = self.tabs.currentIndex()
        if idx >= 0:
            self.tabs.removeTab(idx)

    def current_sheet(self):
        w = self.tabs.currentWidget()
        return w

    def on_tab_changed(self, idx):
        # update app_api active_sheet pointer
        self.app_api['active_sheet'] = self.current_sheet()

    # ---------- I/O: import/export CSV/Excel per sheet ----------
    def handle_import(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open File", "", "CSV Files (*.csv);;Excel Files (*.xlsx)")
        if not path:
            return
        try:
            if path.endswith(".csv"):
                df = pd.read_csv(path)
            else:
                df = pd.read_excel(path)
        except Exception as e:
            QMessageBox.warning(self, "Import Error", f"Could not read file:\n{e}")
            return
        # load into current sheet table
        sheet = self.current_sheet()
        sheet.table.setRowCount(len(df))
        sheet.table.setColumnCount(len(df.columns))
        sheet.table.setHorizontalHeaderLabels(df.columns.tolist())
        for i in range(len(df)):
            for j in range(len(df.columns)):
                sheet.table.setItem(i, j, QTableWidgetItem(str(df.iat[i, j])))

    def handle_export(self):
        sheet = self.current_sheet()
        if sheet is None:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save CSV", "", "CSV Files (*.csv)")
        if not path:
            return
        df = sheet.get_dataframe()
        if df is None:
            QMessageBox.information(self, "Export", "No data found in table.")
            return
        try:
            df.to_csv(path, index=False)
            QMessageBox.information(self, "Export", f"Saved CSV to {path}")
        except Exception as e:
            QMessageBox.warning(self, "Export Error", str(e))

    # ---------- Project save/load (all sheets) ----------
    def handle_save_project(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Project", "", "Project File (*.json)")
        if not path:
            return
        project = {'sheets': []}
        for i in range(self.tabs.count()):
            sheet = self.tabs.widget(i)
            # capture table headers and data as strings
            cols = sheet.table.columnCount()
            headers = [sheet.table.horizontalHeaderItem(c).text() for c in range(cols)]
            rows = sheet.table.rowCount()
            data = []
            for r in range(rows):
                row_data = []
                for c in range(cols):
                    item = sheet.table.item(r, c)
                    row_data.append(item.text() if item else "")
                data.append(row_data)
            project['sheets'].append({'name': self.tabs.tabText(i), 'headers': headers, 'data': data})
        try:
            with open(path, 'w') as f:
                json.dump(project, f)
            QMessageBox.information(self, "Project Saved", f"Saved project to {path}")
        except Exception as e:
            QMessageBox.warning(self, "Save Error", str(e))

    def handle_load_project(self):
        path, _ = QFileDialog.getOpenFileName(self, "Load Project", "", "Project File (*.json)")
        if not path:
            return
        try:
            with open(path, 'r') as f:
                project = json.load(f)
        except Exception as e:
            QMessageBox.warning(self, "Load Error", str(e))
            return
        # clear existing tabs and recreate
        self.tabs.clear()
        for sheet_obj in project.get('sheets', []):
            name = sheet_obj.get('name', f"Sheet{self.tabs.count()+1}")
            headers = sheet_obj.get('headers', ["X", "Y", "Z"])
            data = sheet_obj.get('data', [])
            self.add_sheet(name)
            sheet = self.current_sheet()
            sheet.table.setColumnCount(len(headers))
            sheet.table.setRowCount(len(data))
            sheet.table.setHorizontalHeaderLabels(headers)
            for r in range(len(data)):
                for c in range(len(headers)):
                    sheet.table.setItem(r, c, QTableWidgetItem(str(data[r][c])))
        QMessageBox.information(self, "Project Loaded", f"Loaded project from {path}")

    # ---------- Export graph for current sheet ----------
    def handle_export_graph(self):
        sheet = self.current_sheet()
        if not sheet:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export Graph", "", "PNG Image (*.png);;PDF File (*.pdf)")
        if not path:
            return
        try:
            sheet.figure.savefig(path)
            QMessageBox.information(self, "Export", f"Graph saved to {path}")
        except Exception as e:
            QMessageBox.warning(self, "Export Error", str(e))

    # ---------- Plotting & Analysis functions ----------
    def plot_2d(self, sheet: SheetWidget):
        df = sheet.get_dataframe()
        if df is None:
            QMessageBox.information(self, "Plot", "No data available.")
            return
        x = df.iloc[:, 0]
        y = df.iloc[:, 1]
        sheet.figure.clear()
        ax = sheet.figure.add_subplot(111)
        ax.plot(x, y, marker='o', linestyle='-')
        ax.set_xlabel(sheet.table.horizontalHeaderItem(0).text())
        ax.set_ylabel(sheet.table.horizontalHeaderItem(1).text())
        ax.set_title(f"2D Plot - {self.tabs.tabText(self.tabs.currentIndex())}")
        sheet.canvas.draw()

    def plot_3d_scatter(self, sheet: SheetWidget):
        df = sheet.get_dataframe()
        if df is None or df.shape[1] < 3:
            QMessageBox.information(self, "3D Scatter", "Need X,Y,Z columns for 3D scatter.")
            return
        x = df.iloc[:, 0]
        y = df.iloc[:, 1]
        z = df.iloc[:, 2]
        sheet.figure.clear()
        ax = sheet.figure.add_subplot(111, projection='3d')
        sc = ax.scatter(x, y, z, c=z)
        ax.set_xlabel(sheet.table.horizontalHeaderItem(0).text())
        ax.set_ylabel(sheet.table.horizontalHeaderItem(1).text())
        ax.set_zlabel(sheet.table.horizontalHeaderItem(2).text())
        sheet.figure.colorbar(sc, ax=ax)
        sheet.canvas.draw()

    def plot_3d_surface(self, sheet: SheetWidget):
        df = sheet.get_dataframe()
        if df is None or df.shape[1] < 3:
            QMessageBox.information(self, "3D Surface", "Need grid-like X,Y,Z data.")
            return
        try:
            pivot = df.pivot_table(index=df.columns[0], columns=df.columns[1], values=df.columns[2])
            X, Y = np.meshgrid(pivot.index.values, pivot.columns.values)
            Z = pivot.values.T
        except Exception:
            QMessageBox.information(self, "3D Surface", "Data must form a grid (unique X,Y pairs).")
            return
        sheet.figure.clear()
        ax = sheet.figure.add_subplot(111, projection='3d')
        ax.plot_surface(X, Y, Z, cmap='viridis')
        ax.set_xlabel(df.columns[0])
        ax.set_ylabel(df.columns[1])
        ax.set_zlabel(df.columns[2])
        sheet.canvas.draw()

    def poly_fit_dialog(self, sheet: SheetWidget):
        df = sheet.get_dataframe()
        if df is None:
            QMessageBox.information(self, "Poly Fit", "No data.")
            return
        degree, ok = QInputDialog.getInt(self, "Polynomial Fit", "Degree (1..10):", 2, 1, 10)
        if not ok:
            return
        x = df.iloc[:, 0].values
        y = df.iloc[:, 1].values
        coeffs = np.polyfit(x, y, degree)
        p = np.poly1d(coeffs)
        yfit = p(x)
        sheet.figure.clear()
        ax = sheet.figure.add_subplot(111)
        ax.plot(x, y, 'o', label='data')
        ax.plot(x, yfit, '-', label=f'poly deg {degree}')
        ax.legend()
        sheet.canvas.draw()
        QMessageBox.information(self, "Poly Fit", f"Coefficients:\n{coeffs}")

    def do_fft(self, sheet: SheetWidget):
        df = sheet.get_dataframe()
        if df is None:
            QMessageBox.information(self, "FFT", "No data.")
            return
        y = df.iloc[:, 1].values
        n = len(y)
        fft_vals = np.fft.fft(y)
        freqs = np.fft.fftfreq(n, d=1)  # user can change sampling later via script
        sheet.figure.clear()
        ax = sheet.figure.add_subplot(111)
        ax.plot(freqs[:n//2], np.abs(fft_vals)[:n//2])
        ax.set_xlabel("Frequency")
        ax.set_ylabel("Amplitude")
        sheet.canvas.draw()

    def basic_stats(self, sheet: SheetWidget):
        df = sheet.get_dataframe()
        if df is None:
            QMessageBox.information(self, "Stats", "No data.")
            return
        y = df.iloc[:, 1].dropna()
        mean = y.mean()
        std = y.std()
        mn = y.min()
        mx = y.max()
        corr = df.iloc[:, 0].corr(df.iloc[:, 1])
        msg = f"Mean={mean:.4f}\nStd={std:.4f}\nMin={mn:.4f}\nMax={mx:.4f}\nCorrelation(X,Y)={corr:.4f}"
        QMessageBox.information(self, "Statistics", msg)

    # ---------- Advanced analysis: ANOVA and correlation matrix ----------
    def anova_one_way(self, groups):
        """
        groups: list of arrays or sequences (e.g., [group1_values, group2_values, ...])
        Returns F-statistic and p-value using scipy.stats.f_oneway
        """
        try:
            f, p = stats.f_oneway(*groups)
            return f, p
        except Exception as e:
            raise

    def show_correlation_matrix(self, sheet: SheetWidget):
        df = sheet.get_dataframe()
        if df is None:
            QMessageBox.information(self, "Correlation", "No data.")
            return
        corr = df.corr()
        # show correlation matrix in a simple popup table window
        dlg = QWidget()
        dlg.setWindowTitle("Correlation Matrix")
        layout = QVBoxLayout()
        dlg.setLayout(layout)
        table = QTableWidget(corr.shape[0], corr.shape[1])
        table.setHorizontalHeaderLabels(corr.columns.tolist())
        table.setVerticalHeaderLabels(corr.index.tolist())
        for i in range(corr.shape[0]):
            for j in range(corr.shape[1]):
                table.setItem(i, j, QTableWidgetItem(f"{corr.iat[i, j]:.4f}"))
        layout.addWidget(table)
        # also show heatmap plot
        fig = Figure(figsize=(5, 4))
        canvas = FigureCanvas(fig)
        ax = fig.add_subplot(111)
        cax = ax.imshow(corr.values, interpolation='nearest', aspect='auto')
        fig.colorbar(cax, ax=ax)
        ax.set_xticks(range(len(corr.columns))); ax.set_xticklabels(corr.columns, rotation=45)
        ax.set_yticks(range(len(corr.index))); ax.set_yticklabels(corr.index)
        layout.addWidget(canvas)
        dlg.resize(600, 500)
        dlg.show()

    # ---------- Scripting console ----------
    def run_script(self):
        # prepare a safe-ish namespace exposing `app_api` and helper functions
        self.app_api['active_sheet'] = self.current_sheet()
        namespace = {
            'app_api': self.app_api,
            'np': np,
            'pd': pd,
            'stats': stats,
            'np_random': np.random
        }
        # Add nice shortcuts
        namespace['active_sheet'] = self.app_api['active_sheet']
        namespace['sheets'] = self.tabs

        code = self.script_edit.toPlainText()
        try:
            # capture stdout/stderr to log_output
            import io, contextlib
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                exec(code, namespace)
            out = buf.getvalue()
            if not out:
                out = "<Script finished without output>\n"
            self.log_output.append(out)
        except Exception as e:
            self.log_output.append(f"Script Error: {e}\n")

# ---------- Launch ----------
def main():
    app = QApplication(sys.argv)
    win = OriginLikeApp()
    win.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()