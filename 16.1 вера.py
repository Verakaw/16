# pip install PyQt5
import sys
import urllib.request
import json
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit,
    QComboBox, QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox
)
from PyQt5.QtCore import Qt
def get_rates():
    url = "https://open.er-api.com/v6/latest/USD"
    with urllib.request.urlopen(url, timeout=5) as resp:
        data = json.loads(resp.read())
    return data.get("rates", {})
CURRENCIES = ["USD", "EUR", "RUB", "JPY"]
class ConverterApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Конвертор валют")
        self.rates = get_rates()
        self._build_ui()
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.addWidget(QLabel("Сумма:"))
        self.amount_input = QLineEdit("100")
        layout.addWidget(self.amount_input)
        row = QHBoxLayout()
        self.from_combo = QComboBox()
        self.from_combo.addItems(CURRENCIES)
        self.from_combo.setCurrentText("USD")
        self.to_combo = QComboBox()
        self.to_combo.addItems(CURRENCIES)
        self.to_combo.setCurrentText("RUB")
        swap_btn = QPushButton("⇄")
        swap_btn.setFixedWidth(40)
        swap_btn.clicked.connect(self._swap)
        row.addWidget(self.from_combo)
        row.addWidget(swap_btn)
        row.addWidget(self.to_combo)
        layout.addLayout(row)
        btn = QPushButton("Конвертировать")
        btn.clicked.connect(self._convert)
        layout.addWidget(btn)
        self.result_label = QLabel("Результат: —")
        self.result_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.result_label)
    def _convert(self):
        try:
            amount = float(self.amount_input.text().replace(",", "."))
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Введите корректное число")
            return
        frm = self.from_combo.currentText()
        to  = self.to_combo.currentText()
        result = amount / self.rates[frm] * self.rates[to]
        self.result_label.setText(f"{amount:,.2f} {frm}  =  {result:,.2f} {to}")
    def _swap(self):
        a = self.from_combo.currentText()
        b = self.to_combo.currentText()
        self.from_combo.setCurrentText(b)
        self.to_combo.setCurrentText(a)
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ConverterApp()
    window.show()
    sys.exit(app.exec_())