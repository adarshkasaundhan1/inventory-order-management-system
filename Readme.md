# Inventory & Order Management System

A console-based Inventory & Order Management System built with **Python**, **Object-Oriented Programming (OOP)**, and **SQLite**.

## Features
- Modular OOP architecture with encapsulation and custom error handling.
- Normalized 3-table relational schema (`products`, `orders`, `order_items`) with primary/foreign keys and `CHECK` constraints.
- Atomic order processing using SQL transactions (`COMMIT` / `ROLLBACK`) to prevent negative stock.
- Reporting queries using `JOIN` and `GROUP BY` for category-wise sales and low-stock alerts.

## How to Run
```bash
python main.py