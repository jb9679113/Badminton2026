# logic.py
import pandas as pd
from db_manager import DBManager

class ERP_Logic:
    def __init__(self):
        self.db = DBManager()

    def add_product(self, data):
        query = "INSERT INTO products (name, category, brand, spec, stock_quantity, cost_price, selling_price) VALUES (?,?,?,?,?,?,?)"
        self.db.execute_query(query, data)

    def update_product(self, p_id, data):
        query = "UPDATE products SET name=?, category=?, brand=?, spec=?, cost_price=?, selling_price=? WHERE id=?"
        self.db.execute_query(query, data + (p_id,))

    def delete_product(self, p_id):
        query = "DELETE FROM products WHERE id=?"
        self.db.execute_query(query, (p_id,))

    def process_purchase(self, p_id, supplier, qty, cost):
        total_cost = qty * cost
        # 1. 更新库存和最近采购价
        self.db.execute_query("UPDATE products SET stock_quantity = stock_quantity + ?, cost_price = ? WHERE id = ?", (qty, cost, p_id))
        # 2. 记入采购表，并获取ID
        purchase_id = self.db.execute_insert("INSERT INTO purchases (product_id, supplier, quantity, unit_cost, total_cost) VALUES (?,?,?,?,?)", (p_id, supplier, qty, cost, total_cost))
        # 3. 记入财务支出
        self.db.execute_query("INSERT INTO finance_logs (type, amount, related_id) VALUES (?,?,?)", ('EXPENSE', total_cost, purchase_id))

    def process_sale(self, p_id, customer, qty, price):
        # 检查库存
        res = self.db.execute_query("SELECT stock_quantity FROM products WHERE id = ?", (p_id,))
        if not res or res[0][0] < qty:
            return False, "库存不足！"
        
        total_revenue = qty * price
        # 1. 扣减库存
        self.db.execute_query("UPDATE products SET stock_quantity = stock_quantity - ? WHERE id = ?", (qty, p_id))
        # 2. 记入销售表，并获取ID
        sale_id = self.db.execute_insert("INSERT INTO sales (product_id, customer_name, quantity, unit_price, total_revenue) VALUES (?,?,?,?,?)", (p_id, customer, qty, price, total_revenue))
        # 3. 记入财务收入
        self.db.execute_query("INSERT INTO finance_logs (type, amount, related_id) VALUES (?,?,?)", ('INCOME', total_revenue, sale_id))
        return True, "销售成功！"

    def get_inventory(self, filter_text=""):
        query = "SELECT * FROM products WHERE name LIKE ? OR category LIKE ? OR brand LIKE ?"
        param = f'%{filter_text}%'
        return self.db.execute_query(query, (param, param, param))

    def get_product_by_id(self, p_id):
        query = "SELECT * FROM products WHERE id = ?"
        res = self.db.execute_query(query, (p_id,))
        return res[0] if res else None

    def get_finance_summary(self):
        total_income = self.db.execute_query("SELECT SUM(amount) FROM finance_logs WHERE type='INCOME'")[0][0] or 0
        total_expense = self.db.execute_query("SELECT SUM(amount) FROM finance_logs WHERE type='EXPENSE'")[0][0] or 0
        total_profit = total_income - total_expense
        return total_income, total_expense, total_profit

    def get_finance_logs(self):
        query = "SELECT id, type, amount, related_id, log_date FROM finance_logs ORDER BY log_date DESC"
        return self.db.execute_query(query)

    def export_inventory_to_csv(self, file_path):
        data = self.get_inventory()
        df = pd.DataFrame(data, columns=['ID', 'Name', 'Category', 'Brand', 'Spec', 'Stock', 'Cost', 'Selling'])
        df.to_csv(file_path, index=False)

    def import_inventory_from_csv(self, file_path):
        df = pd.read_csv(file_path)
        for _, row in df.iterrows():
            data = (row['Name'], row['Category'], row['Brand'], row['Spec'], int(row['Stock']), float(row['Cost']), float(row['Selling']))
            self.add_product(data)

    def export_finance_logs_to_csv(self, file_path):
        data = self.get_finance_logs()
        df = pd.DataFrame(data, columns=['ID', 'Type', 'Amount', 'Related_ID', 'Date'])
        df.to_csv(file_path, index=False)