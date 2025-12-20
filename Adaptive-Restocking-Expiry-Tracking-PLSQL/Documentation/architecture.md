System Architecture

The system is designed using a layered architecture, ensuring scalability, maintainability, and clear separation of responsibilities across system components.

Architecture Layers
Presentation Layer

This layer delivers dashboards and analytical reports generated from BI queries and views. It provides management with real-time visibility into sales performance, inventory status, expiry risks, and operational trends.

Application Layer

The application layer contains the core business logic implemented using PL/SQL procedures, functions, and triggers. It enforces operational constraints such as time-based employee restrictions, automates restocking processes, validates transactions, and ensures consistent system behavior.

Data Layer

The data layer consists of normalized Oracle database tables, including PRODUCTS, INVENTORY, SALES, SUPPLIERS, and AUDIT_LOG. This layer guarantees data integrity, consistency, and reliable transactional processing through well-defined relationships and constraints.

Analytics Layer

The analytics layer transforms transactional data into actionable insights using BI tables, views, and advanced SQL techniques such as window functions. It supports key performance indicators (KPIs) including fast-moving products, inventory trends, supplier performance, and audit compliance metrics.

System Flow

Inventory → Triggers → BI Tables → Dashboards

Inventory and sales activities initiate automated business logic

Triggers capture transactional changes and audit events

BI tables and views aggregate and analyze operational data

Dashboards and reports present actionable insights for decision-makers
