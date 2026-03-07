CREATE TABLE employees (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    phone VARCHAR(15),
    email VARCHAR(100),
    position VARCHAR(50),
    hire_date DATE
);

CREATE TABLE customers (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    phone VARCHAR(15),
    email VARCHAR(100),
    address VARCHAR(255),
    credit_limit DECIMAL(10, 2)
);

ALTER TABLE sales
ADD salesman_id INT,
ADD FOREIGN KEY (salesman_id) REFERENCES employees(id);