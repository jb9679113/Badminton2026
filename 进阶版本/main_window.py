# main_window.py
from PyQt6.QtWidgets import (QMainWindow, QTabWidget, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTableWidget, QTableWidgetItem, 
                             QLineEdit, QPushButton, QLabel, QMessageBox, QHeaderView,
                             QFormLayout, QComboBox, QDialog, QDialogButtonBox,
                             QFileDialog)
from PyQt6.QtCore import Qt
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

        # 1. 仪表盘 Tab (Dashboard)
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
        label = QLabel("欢迎使用山青浩然 ERP 系统！\n这里可以放置关键指标概览。")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        self.dashboard_tab.setLayout(layout)

    def init_inventory_tab(self):
        layout = QVBoxLayout()
        
        # 按钮栏
        btn_layout = QHBoxLayout()
        btn_add = QPushButton("新增商品")
        btn_add.clicked.connect(self.add_product_dialog)
        btn_edit = QPushButton("修改商品")
        btn_edit.clicked.connect(self.edit_product_dialog)
        btn_del = QPushButton("删除商品")
        btn_del.clicked.connect(self.delete_product)
        btn_export = QPushButton("导出库存CSV")
        btn_export.clicked.connect(self.export_inventory)
        btn_import = QPushButton("导入库存CSV")
        btn_import.clicked.connect(self.import_inventory)
        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_edit)
        btn_layout.addWidget(btn_del)
        btn_layout.addWidget(btn_export)
        btn_layout.addWidget(btn_import)
        layout.addLayout(btn_layout)

        # 搜索栏
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入商品名称/分类/品牌筛选...")
        self.search_input.textChanged.connect(self.refresh_inventory)
        search_layout.addWidget(QLabel("搜索:"))
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        # 表格
        self.inv_table = QTableWidget()
        self.inv_table.setColumnCount(8)
        self.inv_table.setHorizontalHeaderLabels(["ID", "名称", "分类", "品牌", "规格", "库存", "进价", "售价"])
        self.inv_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.inv_table.setAlternatingRowColors(True)
        self.inv_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.inv_table)

        # 状态栏
        self.status_label = QLabel("总记录数: 0")
        layout.addWidget(self.status_label)

        self.inventory_tab.setLayout(layout)
        self.refresh_inventory()

    def refresh_inventory(self):
        text = self.search_input.text()
        data = self.logic.get_inventory(text)
        self.inv_table.setRowCount(len(data))
        for row, item in enumerate(data):
            # item: 0:id,1:name,2:category,3:brand,4:spec,5:stock,6:cost,7:selling
            self.inv_table.setItem(row, 0, QTableWidgetItem(str(item[0])))
            self.inv_table.setItem(row, 1, QTableWidgetItem(item[1]))
            self.inv_table.setItem(row, 2, QTableWidgetItem(item[2]))
            self.inv_table.setItem(row, 3, QTableWidgetItem(item[3]))
            self.inv_table.setItem(row, 4, QTableWidgetItem(item[4]))
            stock_item = QTableWidgetItem(str(item[5]))
            self.inv_table.setItem(row, 5, stock_item)
            self.inv_table.setItem(row, 6, QTableWidgetItem(str(item[6])))
            self.inv_table.setItem(row, 7, QTableWidgetItem(str(item[7])))

            if item[5] < 10:
                for col in range(8):
                    self.inv_table.item(row, col).setForeground(Qt.GlobalColor.red)

        self.status_label.setText(f"总记录数: {len(data)}")

    def add_product_dialog(self):
        dialog = ProductDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            self.logic.add_product(data)
            self.refresh_inventory()

    def edit_product_dialog(self):
        row = self.inv_table.currentRow()
        if row == -1:
            QMessageBox.warning(self, "提示", "请选择一行！")
            return
        p_id = int(self.inv_table.item(row, 0).text())
        product = self.logic.get_product_by_id(p_id)
        if not product:
            return

        dialog = ProductDialog(self, product[1:])
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            self.logic.update_product(p_id, data)
            self.refresh_inventory()

    def delete_product(self):
        row = self.inv_table.currentRow()
        if row == -1:
            QMessageBox.warning(self, "提示", "请选择一行！")
            return
        p_id = int(self.inv_table.item(row, 0).text())
        reply = QMessageBox.question(self, "确认", "确定删除此商品？", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.logic.delete_product(p_id)
            self.refresh_inventory()

    def export_inventory(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "导出CSV", "", "CSV Files (*.csv)")
        if file_path:
            self.logic.export_inventory_to_csv(file_path)
            QMessageBox.information(self, "成功", "导出成功！")

    def import_inventory(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "导入CSV", "", "CSV Files (*.csv)")
        if file_path:
            try:
                self.logic.import_inventory_from_csv(file_path)
                self.refresh_inventory()
                QMessageBox.information(self, "成功", "导入成功！")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导入失败: {str(e)}")

    def init_purchase_tab(self):
        layout = QVBoxLayout()
        form_layout = QFormLayout()
        
        self.purchase_pid = QLineEdit()
        self.purchase_pid.setPlaceholderText("商品ID")
        self.purchase_supplier = QLineEdit()
        self.purchase_supplier.setPlaceholderText("供应商")
        self.purchase_qty = QLineEdit()
        self.purchase_qty.setPlaceholderText("采购数量")
        self.purchase_cost = QLineEdit()
        self.purchase_cost.setPlaceholderText("进价")

        form_layout.addRow("商品ID:", self.purchase_pid)
        form_layout.addRow("供应商:", self.purchase_supplier)
        form_layout.addRow("数量:", self.purchase_qty)
        form_layout.addRow("单价:", self.purchase_cost)

        btn_purchase = QPushButton("确认入库")
        btn_purchase.clicked.connect(self.handle_purchase)
        
        layout.addLayout(form_layout)
        layout.addWidget(btn_purchase)
        layout.addStretch()
        self.purchase_tab.setLayout(layout)

    def handle_purchase(self):
        try:
            p_id = int(self.purchase_pid.text())
            supplier = self.purchase_supplier.text()
            qty = int(self.purchase_qty.text())
            cost = float(self.purchase_cost.text())
        except ValueError:
            QMessageBox.warning(self, "错误", "请输入有效的输入！")
            return

        self.logic.process_purchase(p_id, supplier, qty, cost)
        QMessageBox.information(self, "成功", "采购入库成功！")
        self.refresh_inventory()

    def init_sales_tab(self):
        layout = QVBoxLayout()
        form_layout = QFormLayout()
        
        self.sale_pid = QLineEdit()
        self.sale_pid.setPlaceholderText("商品ID")
        self.sale_pid.textChanged.connect(self.auto_fill_price)
        self.sale_customer = QLineEdit()
        self.sale_customer.setPlaceholderText("客户名称")
        self.sale_qty = QLineEdit()
        self.sale_qty.setPlaceholderText("销售数量")
        self.sale_price = QLineEdit()
        self.sale_price.setPlaceholderText("成交单价 (默认零售价)")

        form_layout.addRow("商品ID:", self.sale_pid)
        form_layout.addRow("客户:", self.sale_customer)
        form_layout.addRow("数量:", self.sale_qty)
        form_layout.addRow("单价:", self.sale_price)

        btn_sale = QPushButton("确认出库")
        btn_sale.clicked.connect(self.handle_sale)
        
        layout.addLayout(form_layout)
        layout.addWidget(btn_sale)
        layout.addStretch()
        self.sales_tab.setLayout(layout)

    def auto_fill_price(self):
        try:
            p_id = int(self.sale_pid.text())
            product = self.logic.get_product_by_id(p_id)
            if product:
                self.sale_price.setText(str(product[7]))
        except ValueError:
            pass

    def handle_sale(self):
        try:
            p_id = int(self.sale_pid.text())
            customer = self.sale_customer.text() or "普通客户"
            qty = int(self.sale_qty.text())
            price = float(self.sale_price.text())
        except ValueError:
            QMessageBox.warning(self, "错误", "请输入有效的数字！")
            return

        success, msg = self.logic.process_sale(p_id, customer, qty, price)
        if success:
            QMessageBox.information(self, "成功", msg)
            self.refresh_inventory()
        else:
            QMessageBox.critical(self, "失败", msg)

    def init_finance_tab(self):
        layout = QVBoxLayout()
        
        # 收支看板
        summary_layout = QHBoxLayout()
        self.income_label = QLabel("总收入: 0")
        self.expense_label = QLabel("总支出: 0")
        self.profit_label = QLabel("总利润: 0")
        summary_layout.addWidget(self.income_label)
        summary_layout.addWidget(self.expense_label)
        summary_layout.addWidget(self.profit_label)
        layout.addLayout(summary_layout)

        # 流水清单
        self.finance_table = QTableWidget()
        self.finance_table.setColumnCount(5)
        self.finance_table.setHorizontalHeaderLabels(["ID", "类型", "金额", "关联ID", "日期"])
        self.finance_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.finance_table)

        btn_refresh = QPushButton("刷新")
        btn_refresh.clicked.connect(self.refresh_finance)
        btn_export_finance = QPushButton("导出财务CSV")
        btn_export_finance.clicked.connect(self.export_finance_logs)
        btn_layout = QHBoxLayout()
        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_export_finance)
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
        for row, item in enumerate(data):
            self.finance_table.setItem(row, 0, QTableWidgetItem(str(item[0])))
            self.finance_table.setItem(row, 1, QTableWidgetItem(item[1]))
            self.finance_table.setItem(row, 2, QTableWidgetItem(str(item[2])))
            self.finance_table.setItem(row, 3, QTableWidgetItem(str(item[3])))
            self.finance_table.setItem(row, 4, QTableWidgetItem(str(item[4])))

    def export_finance_logs(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "导出CSV", "", "CSV Files (*.csv)")
        if file_path:
            self.logic.export_finance_logs_to_csv(file_path)
            QMessageBox.information(self, "成功", "导出成功！")

class ProductDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("商品信息")
        layout = QFormLayout()

        self.name = QLineEdit()
        self.category = QComboBox()
        self.category.addItems(["球拍", "羽毛球", "线", "鞋"])
        self.brand = QLineEdit()
        self.spec = QLineEdit()
        self.cost = QLineEdit()
        self.selling = QLineEdit()
        self.stock = QLineEdit("0")  # 默认0，但编辑时不改

        layout.addRow("名称:", self.name)
        layout.addRow("分类:", self.category)
        layout.addRow("品牌:", self.brand)
        layout.addRow("规格:", self.spec)
        layout.addRow("进价:", self.cost)
        layout.addRow("售价:", self.selling)

        if data:
            # data: name,category,brand,spec,stock,cost,selling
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
        return (
            self.name.text(),
            self.category.currentText(),
            self.brand.text(),
            self.spec.text(),
            0,  # stock_quantity 默认0
            float(self.cost.text()),
            float(self.selling.text())
        )