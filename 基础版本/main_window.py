from PyQt6.QtWidgets import (QMainWindow, QTabWidget, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTableWidget, QTableWidgetItem, 
                             QLineEdit, QPushButton, QLabel, QMessageBox, QHeaderView)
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

        # 1. 仓库管理 Tab
        self.inventory_tab = QWidget()
        self.init_inventory_tab()
        self.tabs.addTab(self.inventory_tab, "仓库管理")

        # 2. 销售管理 Tab
        self.sales_tab = QWidget()
        self.init_sales_tab()
        self.tabs.addTab(self.sales_tab, "销售出库")

    def init_inventory_tab(self):
        layout = QVBoxLayout()
        
        # 搜索栏
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入商品名称筛选...")
        self.search_input.textChanged.connect(self.refresh_inventory)
        search_layout.addWidget(QLabel("搜索:"))
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        # 表格
        self.inv_table = QTableWidget()
        self.inv_table.setColumnCount(6)
        self.inv_table.setHorizontalHeaderLabels(["ID", "名称", "品牌", "规格", "库存", "单价"])
        self.inv_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.inv_table.setAlternatingRowColors(True) # 奇偶行交替色
        layout.addWidget(self.inv_table)

        self.inventory_tab.setLayout(layout)
        self.refresh_inventory()

    def refresh_inventory(self):
        text = self.search_input.text()
        data = self.logic.get_inventory(text)
        self.inv_table.setRowCount(len(data))
        for row, item in enumerate(data):
            # item 索引: 0:id, 1:name, 3:brand, 4:spec, 5:stock, 7:price
            self.inv_table.setItem(row, 0, QTableWidgetItem(str(item[0])))
            self.inv_table.setItem(row, 1, QTableWidgetItem(item[1]))
            self.inv_table.setItem(row, 2, QTableWidgetItem(item[3]))
            self.inv_table.setItem(row, 3, QTableWidgetItem(item[4]))
            
            stock_item = QTableWidgetItem(str(item[5]))
            if item[5] < 10: stock_item.setForeground(Qt.GlobalColor.red) # 库存预警
            self.inv_table.setItem(row, 4, stock_item)
            
            self.inv_table.setItem(row, 5, QTableWidgetItem(str(item[7])))

    def init_sales_tab(self):
        layout = QVBoxLayout()
        # 简化版销售表单
        self.sale_pid = QLineEdit(); self.sale_pid.setPlaceholderText("商品ID")
        self.sale_qty = QLineEdit(); self.sale_qty.setPlaceholderText("销售数量")
        self.sale_price = QLineEdit(); self.sale_price.setPlaceholderText("成交单价")
        
        btn_sale = QPushButton("确认出库")
        btn_sale.clicked.connect(self.handle_sale)
        
        layout.addWidget(QLabel("--- 快速销售登记 ---"))
        layout.addWidget(self.sale_pid); layout.addWidget(self.sale_qty); layout.addWidget(self.sale_price)
        layout.addWidget(btn_sale)
        layout.addStretch()
        self.sales_tab.setLayout(layout)

    def handle_sale(self):
        # 校验输入
        try:
            p_id = int(self.sale_pid.text())
            qty = int(self.sale_qty.text())
            price = float(self.sale_price.text())
        except ValueError:
            QMessageBox.warning(self, "错误", "请输入有效的数字！")
            return

        success, msg = self.logic.process_sale(p_id, "普通客户", qty, price)
        if success:
            QMessageBox.information(self, "成功", msg)
            self.refresh_inventory()
        else:
            QMessageBox.critical(self, "失败", msg)