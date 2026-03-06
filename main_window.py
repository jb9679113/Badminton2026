# main_window.py
from PyQt6.QtWidgets import (QMainWindow, QTabWidget, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTableWidget, QTableWidgetItem, 
                             QLineEdit, QPushButton, QLabel, QMessageBox, QHeaderView,
                             QFormLayout, QComboBox, QDialog, QDialogButtonBox,
                             QFileDialog, QDateEdit, QColorDialog)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QColor
from logic import ERP_Logic

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.logic = ERP_Logic()
        self.setWindowTitle("山青浩然 ERP v1.0")
        self.resize(1000, 700)
        self.init_ui()

    def init_ui(self):
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        # 1. 仪表盘 Tab
        self.dashboard_tab = QWidget()
        self.init_dashboard_tab()
        self.tabs.addTab(self.dashboard_tab, "仪表盘")

        # 2. 仓库管理 Tab
        self.inventory_tab = QWidget()
        self.init_inventory_tab()
        self.tabs.addTab(self.inventory_tab, "仓库管理")

        # 3. 采购管理 Tab
        self.purchase_tab = QWidget()
        self.init_purchase_tab()
        self.tabs.addTab(self.purchase_tab, "采购入库")

        # 4. 销售管理 Tab
        self.sales_tab = QWidget()
        self.init_sales_tab()
        self.tabs.addTab(self.sales_tab, "销售出库")

        # 5. 财务管理 Tab
        self.finance_tab = QWidget()
        self.init_finance_tab()
        self.tabs.addTab(self.finance_tab, "财务统计")

    def init_dashboard_tab(self):
        layout = QVBoxLayout()
        
        # 关键指标
        stats_layout = QHBoxLayout()
        self.today_sales_label = QLabel("今日销售: 0")
        self.month_sales_label = QLabel("本月销售: 0")
        self.today_purchase_label = QLabel("今日采购: 0")
        self.month_purchase_label = QLabel("本月采购: 0")
        self.profit_label = QLabel("总利润: 0")
        stats_layout.addWidget(self.today_sales_label)
        stats_layout.addWidget(self.month_sales_label)
        stats_layout.addWidget(self.today_purchase_label)
        stats_layout.addWidget(self.month_purchase_label)
        stats_layout.addWidget(self.profit_label)
        layout.addLayout(stats_layout)

        # 低库存
        low_stock_label = QLabel("低库存商品")
        layout.addWidget(low_stock_label)
        self.low_stock_table = QTableWidget()
        self.low_stock_table.setColumnCount(5)
        self.low_stock_table.setHorizontalHeaderLabels(["ID", "名称", "品牌", "规格", "库存"])
        layout.addWidget(self.low_stock_table)

        # 最近交易
        recent_label = QLabel("最近交易")
        layout.addWidget(recent_label)
        self.recent_table = QTableWidget()
        self.recent_table.setColumnCount(5)
        self.recent_table.setHorizontalHeaderLabels(["类型", "ID", "商品", "金额", "日期"])
        layout.addWidget(self.recent_table)

        btn_refresh = QPushButton("刷新")
        btn_refresh.clicked.connect(self.refresh_dashboard)
        layout.addWidget(btn_refresh)

        self.dashboard_tab.setLayout(layout)
        self.refresh_dashboard()

    def refresh_dashboard(self):
        today_sales = self.logic.get_today_sales()
        month_sales = self.logic.get_month_sales()
        today_purchases = self.logic.get_today_purchases()
        month_purchases = self.logic.get_month_purchases()
        _, _, profit = self.logic.get_finance_summary()

        self.today_sales_label.setText(f"今日销售: {today_sales}")
        self.month_sales_label.setText(f"本月销售: {month_sales}")
        self.today_purchase_label.setText(f"今日采购: {today_purchases}")
        self.month_purchase_label.setText(f"本月采购: {month_purchases}")
        self.profit_label.setText(f"总利润: {profit}")

        low_stock = self.logic.get_low_stock_products()
        self.low_stock_table.setRowCount(len(low_stock))
        for row, item in enumerate(low_stock):
            for col, val in enumerate(item):
                self.low_stock_table.setItem(row, col, QTableWidgetItem(str(val)))

        recent = self.logic.get_recent_transactions()
        self.recent_table.setRowCount(len(recent))
        for row, item in enumerate(recent):
            for col, val in enumerate(item):
                self.recent_table.setItem(row, col, QTableWidgetItem(str(val)))

    def init_inventory_tab(self):
        layout = QVBoxLayout()
        
        btn_layout = QHBoxLayout()
        btn_add = QPushButton("新增商品")
        btn_add.clicked.connect(self.add_product_dialog)
        btn_edit = QPushButton("修改商品")
        btn_edit.clicked.connect(self.edit_product_dialog)
        btn_del = QPushButton("删除商品")
        btn_del.clicked.connect(self.delete_product)
        btn_export = QPushButton("导出CSV")
        btn_export.clicked.connect(self.export_inventory)
        btn_import = QPushButton("导入CSV")
        btn_import.clicked.connect(self.import_inventory)
        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_edit)
        btn_layout.addWidget(btn_del)
        btn_layout.addWidget(btn_export)
        btn_layout.addWidget(btn_import)
        layout.addLayout(btn_layout)

        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索...")
        self.search_input.textChanged.connect(self.refresh_inventory)
        search_layout.addWidget(QLabel("搜索:"))
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        self.inv_table = QTableWidget()
        self.inv_table.setColumnCount(8)
        self.inv_table.setHorizontalHeaderLabels(["ID", "名称", "分类", "品牌", "规格", "库存", "进价", "售价"])
        self.inv_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.inv_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.inv_table)

        self.status_label = QLabel("总记录: 0")
        layout.addWidget(self.status_label)

        self.inventory_tab.setLayout(layout)
        self.refresh_inventory()

    def refresh_inventory(self):
        text = self.search_input.text()
        data = self.logic.get_inventory(text)
        self.inv_table.setRowCount(len(data))
        for r, item in enumerate(data):
            for c in range(8):
                it = QTableWidgetItem(str(item[c]))
                if c == 5 and item[5] < 10:
                    it.setForeground(QColor("red"))
                self.inv_table.setItem(r, c, it)
        self.status_label.setText(f"总记录: {len(data)}")

    def add_product_dialog(self):
        dialog = ProductDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.logic.add_product(dialog.get_data())
            self.refresh_inventory()

    def edit_product_dialog(self):
        row = self.inv_table.currentRow()
        if row < 0:
            return QMessageBox.warning(self, "警告", "请选择记录")
        p_id = int(self.inv_table.item(row, 0).text())
        product = self.logic.get_product_by_id(p_id)
        dialog = ProductDialog(self, product[1:])
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.logic.update_product(p_id, dialog.get_data())
            self.refresh_inventory()

    def delete_product(self):
        row = self.inv_table.currentRow()
        if row < 0:
            return QMessageBox.warning(self, "警告", "请选择记录")
        p_id = int(self.inv_table.item(row, 0).text())
        if QMessageBox.question(self, "确认", "删除?") == QMessageBox.StandardButton.Yes:
            self.logic.delete_product(p_id)
            self.refresh_inventory()

    def export_inventory(self):
        path, _ = QFileDialog.getSaveFileName(self, "导出", "", "CSV (*.csv)")
        if path:
            self.logic.export_inventory_to_csv(path)

    def import_inventory(self):
        path, _ = QFileDialog.getOpenFileName(self, "导入", "", "CSV (*.csv)")
        if path:
            self.logic.import_inventory_from_csv(path)
            self.refresh_inventory()

    def init_purchase_tab(self):
        layout = QVBoxLayout()

        # 新增表单
        form_layout = QFormLayout()
        self.purchase_pid = QLineEdit(); self.purchase_pid.setPlaceholderText("商品ID")
        self.purchase_supplier = QLineEdit(); self.purchase_supplier.setPlaceholderText("供应商")
        self.purchase_qty = QLineEdit(); self.purchase_qty.setPlaceholderText("数量")
        self.purchase_cost = QLineEdit(); self.purchase_cost.setPlaceholderText("单价")
        form_layout.addRow("商品ID:", self.purchase_pid)
        form_layout.addRow("供应商:", self.purchase_supplier)
        form_layout.addRow("数量:", self.purchase_qty)
        form_layout.addRow("单价:", self.purchase_cost)
        btn_add = QPushButton("新增采购")
        btn_add.clicked.connect(self.handle_add_purchase)
        layout.addLayout(form_layout)
        layout.addWidget(btn_add)

        # 筛选
        filter_layout = QHBoxLayout()
        self.purchase_filter_date = QDateEdit(QDate.currentDate())
        btn_filter = QPushButton("按日期筛选")
        btn_filter.clicked.connect(self.refresh_purchases)
        filter_layout.addWidget(QLabel("日期:"))
        filter_layout.addWidget(self.purchase_filter_date)
        filter_layout.addWidget(btn_filter)
        layout.addLayout(filter_layout)

        # 列表
        self.purchase_table = QTableWidget()
        self.purchase_table.setColumnCount(7)
        self.purchase_table.setHorizontalHeaderLabels(["ID", "商品", "供应商", "数量", "单价", "总价", "日期"])
        self.purchase_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.purchase_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.purchase_table)

        # 操作按钮
        op_layout = QHBoxLayout()
        btn_edit = QPushButton("修改")
        btn_edit.clicked.connect(self.edit_purchase)
        btn_del = QPushButton("删除")
        btn_del.clicked.connect(self.delete_purchase)
        op_layout.addWidget(btn_edit)
        op_layout.addWidget(btn_del)
        layout.addLayout(op_layout)

        self.purchase_tab.setLayout(layout)
        self.refresh_purchases()

    def handle_add_purchase(self):
        try:
            p_id = int(self.purchase_pid.text())
            supplier = self.purchase_supplier.text()
            qty = int(self.purchase_qty.text())
            cost = float(self.purchase_cost.text())
            self.logic.process_purchase(p_id, supplier, qty, cost)
            self.refresh_purchases()
            self.refresh_inventory()
            self.refresh_dashboard()
            QMessageBox.information(self, "成功", "新增成功")
        except ValueError:
            QMessageBox.warning(self, "错误", "无效输入")

    def refresh_purchases(self):
        date = self.purchase_filter_date.date().toString("yyyy-MM-dd")
        data = self.logic.get_purchases(date)
        self.purchase_table.setRowCount(len(data))
        for r, item in enumerate(data):
            for c, val in enumerate(item):
                self.purchase_table.setItem(r, c, QTableWidgetItem(str(val)))

    def edit_purchase(self):
        row = self.purchase_table.currentRow()
        if row < 0:
            return QMessageBox.warning(self, "警告", "请选择记录")
        purchase_id = int(self.purchase_table.item(row, 0).text())
        dialog = PurchaseDialog(self, (self.purchase_table.item(row, 3).text(), self.purchase_table.item(row, 4).text()))
        if dialog.exec() == QDialog.DialogCode.Accepted:
            qty, cost = dialog.get_data()
            self.logic.update_purchase(purchase_id, qty, cost)
            self.refresh_purchases()
            self.refresh_inventory()
            self.refresh_dashboard()

    def delete_purchase(self):
        row = self.purchase_table.currentRow()
        if row < 0:
            return QMessageBox.warning(self, "警告", "请选择记录")
        purchase_id = int(self.purchase_table.item(row, 0).text())
        if QMessageBox.question(self, "确认", "删除?") == QMessageBox.StandardButton.Yes:
            self.logic.delete_purchase(purchase_id)
            self.refresh_purchases()
            self.refresh_inventory()
            self.refresh_dashboard()

    def init_sales_tab(self):
        layout = QVBoxLayout()

        # 新增表单
        form_layout = QFormLayout()
        self.sale_pid = QLineEdit(); self.sale_pid.setPlaceholderText("商品ID")
        self.sale_pid.textChanged.connect(self.auto_fill_price)
        self.sale_customer = QLineEdit(); self.sale_customer.setPlaceholderText("客户")
        self.sale_qty = QLineEdit(); self.sale_qty.setPlaceholderText("数量")
        self.sale_price = QLineEdit(); self.sale_price.setPlaceholderText("单价")
        form_layout.addRow("商品ID:", self.sale_pid)
        form_layout.addRow("客户:", self.sale_customer)
        form_layout.addRow("数量:", self.sale_qty)
        form_layout.addRow("单价:", self.sale_price)
        btn_add = QPushButton("新增销售")
        btn_add.clicked.connect(self.handle_add_sale)
        layout.addLayout(form_layout)
        layout.addWidget(btn_add)

        # 筛选
        filter_layout = QHBoxLayout()
        self.sale_filter_date = QDateEdit(QDate.currentDate())
        btn_filter = QPushButton("按日期筛选")
        btn_filter.clicked.connect(self.refresh_sales)
        filter_layout.addWidget(QLabel("日期:"))
        filter_layout.addWidget(self.sale_filter_date)
        filter_layout.addWidget(btn_filter)
        layout.addLayout(filter_layout)

        # 列表
        self.sale_table = QTableWidget()
        self.sale_table.setColumnCount(7)
        self.sale_table.setHorizontalHeaderLabels(["ID", "商品", "客户", "数量", "单价", "总价", "日期"])
        self.sale_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.sale_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.sale_table)

        # 操作按钮
        op_layout = QHBoxLayout()
        btn_edit = QPushButton("修改")
        btn_edit.clicked.connect(self.edit_sale)
        btn_del = QPushButton("删除")
        btn_del.clicked.connect(self.delete_sale)
        op_layout.addWidget(btn_edit)
        op_layout.addWidget(btn_del)
        layout.addLayout(op_layout)

        self.sales_tab.setLayout(layout)
        self.refresh_sales()

    def auto_fill_price(self):
        try:
            p_id = int(self.sale_pid.text())
            product = self.logic.get_product_by_id(p_id)
            if product:
                self.sale_price.setText(str(product[7]))
        except:
            pass

    def handle_add_sale(self):
        try:
            p_id = int(self.sale_pid.text())
            customer = self.sale_customer.text() or "普通客户"
            qty = int(self.sale_qty.text())
            price = float(self.sale_price.text())
            success, msg = self.logic.process_sale(p_id, customer, qty, price)
            if success:
                self.refresh_sales()
                self.refresh_inventory()
                self.refresh_dashboard()
                QMessageBox.information(self, "成功", msg)
            else:
                QMessageBox.warning(self, "错误", msg)
        except ValueError:
            QMessageBox.warning(self, "错误", "无效输入")

    def refresh_sales(self):
        date = self.sale_filter_date.date().toString("yyyy-MM-dd")
        data = self.logic.get_sales(date)
        self.sale_table.setRowCount(len(data))
        for r, item in enumerate(data):
            for c, val in enumerate(item):
                self.sale_table.setItem(r, c, QTableWidgetItem(str(val)))

    def edit_sale(self):
        row = self.sale_table.currentRow()
        if row < 0:
            return QMessageBox.warning(self, "警告", "请选择记录")
        sale_id = int(self.sale_table.item(row, 0).text())
        dialog = SaleDialog(self, (self.sale_table.item(row, 3).text(), self.sale_table.item(row, 4).text()))
        if dialog.exec() == QDialog.DialogCode.Accepted:
            qty, price = dialog.get_data()
            self.logic.update_sale(sale_id, qty, price)
            self.refresh_sales()
            self.refresh_inventory()
            self.refresh_dashboard()

    def delete_sale(self):
        row = self.sale_table.currentRow()
        if row < 0:
            return QMessageBox.warning(self, "警告", "请选择记录")
        sale_id = int(self.sale_table.item(row, 0).text())
        if QMessageBox.question(self, "确认", "删除?") == QMessageBox.StandardButton.Yes:
            self.logic.delete_sale(sale_id)
            self.refresh_sales()
            self.refresh_inventory()
            self.refresh_dashboard()

    def init_finance_tab(self):
        layout = QVBoxLayout()
        
        summary_layout = QHBoxLayout()
        self.income_label = QLabel("总收入: 0")
        self.expense_label = QLabel("总支出: 0")
        self.profit_label = QLabel("总利润: 0")
        summary_layout.addWidget(self.income_label)
        summary_layout.addWidget(self.expense_label)
        summary_layout.addWidget(self.profit_label)
        layout.addLayout(summary_layout)

        self.finance_table = QTableWidget()
        self.finance_table.setColumnCount(5)
        self.finance_table.setHorizontalHeaderLabels(["ID", "类型", "金额", "关联ID", "日期"])
        self.finance_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.finance_table)

        btn_refresh = QPushButton("刷新")
        btn_refresh.clicked.connect(self.refresh_finance)
        btn_export = QPushButton("导出CSV")
        btn_export.clicked.connect(self.export_finance)
        btn_layout = QHBoxLayout()
        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_export)
        layout.addLayout(btn_layout)

        self.finance_tab.setLayout(layout)
        self.refresh_finance()

    def refresh_finance(self):
        income, expense, profit = self.logic.get_finance_summary()
        self.income_label.setText(f"总收入: {income}")
        self.expense_label.setText(f"总支出: {expense}")
        self.profit_label.setText(f"总利润: {profit}")

        data = self.logic.get_finance_logs()
        self.finance_table.setRowCount(len(data))
        for r, item in enumerate(data):
            for c, val in enumerate(item):
                self.finance_table.setItem(r, c, QTableWidgetItem(str(val)))

    def export_finance(self):
        path, _ = QFileDialog.getSaveFileName(self, "导出", "", "CSV (*.csv)")
        if path:
            self.logic.export_finance_logs_to_csv(path)

class ProductDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("商品")
        layout = QFormLayout()
        self.name = QLineEdit()
        self.category = QComboBox(); self.category.addItems(["球拍", "羽毛球", "线", "鞋"])
        self.brand = QLineEdit()
        self.spec = QLineEdit()
        self.cost = QLineEdit()
        self.selling = QLineEdit()
        layout.addRow("名称:", self.name)
        layout.addRow("分类:", self.category)
        layout.addRow("品牌:", self.brand)
        layout.addRow("规格:", self.spec)
        layout.addRow("进价:", self.cost)
        layout.addRow("售价:", self.selling)
        if data:
            self.name.setText(data[0])
            self.category.setCurrentText(data[1])
            self.brand.setText(data[2])
            self.spec.setText(data[3])
            self.cost.setText(str(data[5]))
            self.selling.setText(str(data[6]))
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        self.setLayout(layout)

    def get_data(self):
        return (self.name.text(), self.category.currentText(), self.brand.text(), self.spec.text(), 0, float(self.cost.text()), float(self.selling.text()))

class PurchaseDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("修改采购")
        layout = QFormLayout()
        self.qty = QLineEdit()
        self.cost = QLineEdit()
        layout.addRow("数量:", self.qty)
        layout.addRow("单价:", self.cost)
        if data:
            self.qty.setText(data[0])
            self.cost.setText(data[1])
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        self.setLayout(layout)

    def get_data(self):
        return int(self.qty.text()), float(self.cost.text())

class SaleDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("修改销售")
        layout = QFormLayout()
        self.qty = QLineEdit()
        self.price = QLineEdit()
        layout.addRow("数量:", self.qty)
        layout.addRow("单价:", self.price)
        if data:
            self.qty.setText(data[0])
            self.price.setText(data[1])
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        self.setLayout(layout)

    def get_data(self):
        return int(self.qty.text()), float(self.price.text())