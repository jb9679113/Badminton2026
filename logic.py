# logic.py
import pandas as pd
from db_manager import DBManager
from datetime import datetime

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
        queries = [
            ("UPDATE products SET stock_quantity = stock_quantity + ?, cost_price = ? WHERE id = ?", (qty, cost, p_id)),
            ("INSERT INTO purchases (product_id, supplier, quantity, unit_cost, total_cost) VALUES (?,?,?,?,?)", (p_id, supplier, qty, cost, total_cost))
        ]
        self.db.execute_transaction(queries)
        purchase_id = self.db.execute_query("SELECT last_insert_rowid()")[0][0]
        self.db.execute_query("INSERT INTO finance_logs (type, amount, related_id) VALUES (?,?,?)", ('EXPENSE', total_cost, purchase_id))

    def update_purchase(self, purchase_id, qty, cost):
        # 获取原记录
        old = self.db.execute_query("SELECT product_id, quantity, total_cost FROM purchases WHERE id=?", (purchase_id,))[0]
        p_id, old_qty, old_total = old[0], old[1], old[2]
        new_total = qty * cost

        queries = [
            ("UPDATE products SET stock_quantity = stock_quantity - ? + ? WHERE id = ?", (old_qty, qty, p_id)),
            ("UPDATE purchases SET quantity=?, unit_cost=?, total_cost=? WHERE id=?", (qty, cost, new_total, purchase_id)),
            ("UPDATE finance_logs SET amount=? WHERE related_id=? AND type='EXPENSE'", (new_total, purchase_id))
        ]
        self.db.execute_transaction(queries)

    def delete_purchase(self, purchase_id):
        # 获取原记录
        old = self.db.execute_query("SELECT product_id, quantity FROM purchases WHERE id=?", (purchase_id,))[0]
        p_id, qty = old[0], old[1]

        queries = [
            ("UPDATE products SET stock_quantity = stock_quantity - ? WHERE id = ?", (qty, p_id)),
            ("DELETE FROM purchases WHERE id=?", (purchase_id,)),
            ("DELETE FROM finance_logs WHERE related_id=? AND type='EXPENSE'", (purchase_id,))
        ]
        self.db.execute_transaction(queries)

    def get_purchases(self, filter_date=None):
        query = "SELECT pu.id, p.name, pu.supplier, pu.quantity, pu.unit_cost, pu.total_cost, pu.purchase_date FROM purchases pu JOIN products p ON pu.product_id = p.id"
        if filter_date:
            query += " WHERE DATE(pu.purchase_date) = ?"
            return self.db.execute_query(query, (filter_date,))
        return self.db.execute_query(query)

    def process_sale(self, p_id, customer, qty, price):
        res = self.db.execute_query("SELECT stock_quantity FROM products WHERE id = ?", (p_id,))
        if not res or res[0][0] < qty:
            return False, "库存不足！"
        
        total_revenue = qty * price
        queries = [
            ("UPDATE products SET stock_quantity = stock_quantity - ? WHERE id = ?", (qty, p_id)),
            ("INSERT INTO sales (product_id, customer_name, quantity, unit_price, total_revenue) VALUES (?,?,?,?,?)", (p_id, customer, qty, price, total_revenue))
        ]
        self.db.execute_transaction(queries)
        sale_id = self.db.execute_query("SELECT last_insert_rowid()")[0][0]
        self.db.execute_query("INSERT INTO finance_logs (type, amount, related_id) VALUES (?,?,?)", ('INCOME', total_revenue, sale_id))
        return True, "销售成功！"

    def update_sale(self, sale_id, qty, price):
        # 获取原记录
        old = self.db.execute_query("SELECT product_id, quantity, total_revenue FROM sales WHERE id=?", (sale_id,))[0]
        p_id, old_qty, old_total = old[0], old[1], old[2]
        new_total = qty * price

        queries = [
            ("UPDATE products SET stock_quantity = stock_quantity + ? - ? WHERE id = ?", (old_qty, qty, p_id)),
            ("UPDATE sales SET quantity=?, unit_price=?, total_revenue=? WHERE id=?", (qty, price, new_total, sale_id)),
            ("UPDATE finance_logs SET amount=? WHERE related_id=? AND type='INCOME'", (new_total, sale_id))
        ]
        self.db.execute_transaction(queries)

    def delete_sale(self, sale_id):
        # 获取原记录
        old = self.db.execute_query("SELECT product_id, quantity FROM sales WHERE id=?", (sale_id,))[0]
        p_id, qty = old[0], old[1]

        queries = [
            ("UPDATE products SET stock_quantity = stock_quantity + ? WHERE id = ?", (qty, p_id)),
            ("DELETE FROM sales WHERE id=?", (sale_id,)),
            ("DELETE FROM finance_logs WHERE related_id=? AND type='INCOME'", (sale_id,))
        ]
        self.db.execute_transaction(queries)

    def get_sales(self, filter_date=None):
        query = "SELECT s.id, p.name, s.customer_name, s.quantity, s.unit_price, s.total_revenue, s.sale_date FROM sales s JOIN products p ON s.product_id = p.id"
        if filter_date:
            query += " WHERE DATE(s.sale_date) = ?"
            return self.db.execute_query(query, (filter_date,))
        return self.db.execute_query(query)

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

    # Dashboard methods
    def get_today_sales(self):
        today = datetime.now().strftime('%Y-%m-%d')
        query = "SELECT COALESCE(SUM(total_revenue), 0) FROM sales WHERE DATE(sale_date) = ?"
        return self.db.execute_query(query, (today,))[0][0]

    def get_month_sales(self):
        month_start = datetime.now().strftime('%Y-%m-01')
        query = "SELECT COALESCE(SUM(total_revenue), 0) FROM sales WHERE sale_date >= ?"
        return self.db.execute_query(query, (month_start,))[0][0]

    def get_today_purchases(self):
        today = datetime.now().strftime('%Y-%m-%d')
        query = "SELECT COALESCE(SUM(total_cost), 0) FROM purchases WHERE DATE(purchase_date) = ?"
        return self.db.execute_query(query, (today,))[0][0]

    def get_month_purchases(self):
        month_start = datetime.now().strftime('%Y-%m-01')
        query = "SELECT COALESCE(SUM(total_cost), 0) FROM purchases WHERE purchase_date >= ?"
        return self.db.execute_query(query, (month_start,))[0][0]

    def get_low_stock_products(self, threshold=10, limit=5):
        query = "SELECT id, name, brand, spec, stock_quantity FROM products WHERE stock_quantity < ? ORDER BY stock_quantity ASC LIMIT ?"
        return self.db.execute_query(query, (threshold, limit))

    def get_recent_transactions(self, limit=5):
        query = """
        SELECT '销售' as type, s.id, p.name, s.total_revenue as amount, s.sale_date as date
        FROM sales s JOIN products p ON s.product_id = p.id
        UNION ALL
        SELECT '采购' as type, pu.id, p.name, pu.total_cost as amount, pu.purchase_date as date
        FROM purchases pu JOIN products p ON pu.product_id = p.id
        ORDER BY date DESC LIMIT ?
        """
        return self.db.execute_query(query, (limit,))