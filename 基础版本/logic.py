from db_manager import DBManager

class ERP_Logic:
    def __init__(self):
        self.db = DBManager()

    def add_product(self, data):
        query = "INSERT INTO products (name, category, brand, spec, stock_quantity, cost_price, selling_price) VALUES (?,?,?,?,?,?,?)"
        self.db.execute_query(query, data)

    def process_purchase(self, p_id, supplier, qty, cost):
        # 1. 更新库存
        self.db.execute_query("UPDATE products SET stock_quantity = stock_quantity + ?, cost_price = ? WHERE id = ?", (qty, cost, p_id))
        # 2. 记入采购表
        self.db.execute_query("INSERT INTO purchases (product_id, supplier, quantity, unit_cost) VALUES (?,?,?,?)", (p_id, supplier, qty, cost))
        # 3. 记入财务支出
        self.db.execute_query("INSERT INTO finance_logs (type, amount) VALUES (?,?)", ('EXPENSE', qty * cost))

    def process_sale(self, p_id, customer, qty, price):
        # 检查库存
        res = self.db.execute_query("SELECT stock_quantity FROM products WHERE id = ?", (p_id,))
        if not res or res[0][0] < qty:
            return False, "库存不足！"
        
        # 1. 扣减库存
        self.db.execute_query("UPDATE products SET stock_quantity = stock_quantity - ? WHERE id = ?", (qty, p_id))
        # 2. 记入销售表
        self.db.execute_query("INSERT INTO sales (product_id, customer_name, quantity, unit_price) VALUES (?,?,?,?)", (p_id, customer, qty, price))
        # 3. 记入财务收入
        self.db.execute_query("INSERT INTO finance_logs (type, amount) VALUES (?,?)", ('INCOME', qty * price))
        return True, "销售成功！"

    def get_inventory(self, filter_text=""):
        query = "SELECT * FROM products WHERE name LIKE ?"
        return self.db.execute_query(query, (f'%{filter_text}%',))