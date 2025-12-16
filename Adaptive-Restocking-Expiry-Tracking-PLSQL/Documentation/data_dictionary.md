# Data Dictionary

## INVENTORY
- inventory_id (PK): Unique inventory identifier
- product_id (FK): Linked product
- quantity: Available stock
- expiry_date: Product expiry date
- status: Fresh / Near-Expiry / Expired

## SALES
- sale_id (PK): Unique sale identifier
- product_id (FK): Sold product
- quantity_sold: Units sold
- sale_date: Transaction date

## SUPPLIERS
- supplier_id (PK): Supplier identifier
- supplier_name: Supplier name
- delivery_time_days: Average delivery time
