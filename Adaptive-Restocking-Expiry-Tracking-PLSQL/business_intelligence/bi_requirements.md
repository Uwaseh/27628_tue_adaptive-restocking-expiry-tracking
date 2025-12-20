Business Intelligence Requirements
Purpose

The purpose of the Business Intelligence component in the Adaptive Restocking & Expiry Tracking System is to transform transactional data into meaningful insights that support operational efficiency and strategic decision-making. BI enables managers to monitor sales performance, inventory levels, expiry risks, supplier effectiveness, and employee activity through data-driven analysis.

Data Sources

The BI layer extracts data directly from the system’s transactional database tables, ensuring accuracy and consistency. Key data sources include:

SALES – Provides sales transactions, quantities sold, and sales dates

INVENTORY – Supplies stock levels, expiry dates, and update timestamps

PRODUCTS – Contains product details and supplier relationships

SUPPLIERS – Enables analysis of supplier performance

AUDIT_LOG – Records allowed and denied employee actions for compliance monitoring

These tables serve as the foundation for BI views, KPI calculations, and analytical reporting.

Functional Requirements

The Business Intelligence system must be able to:

Identify fast-moving and slow-moving products

Track inventory trends and detect stock depletion

Monitor product expiry and wastage risks

Analyze sales performance over time (daily, monthly trends)

Evaluate supplier performance based on product sales

Provide audit and compliance reports showing allowed and denied operations

Support advanced analysis using window functions and aggregations

Non-Functional Requirements

To ensure effectiveness and reliability, the BI system must satisfy the following non-functional requirements:

Performance: BI queries must execute efficiently without impacting transactional operations

Scalability: The system must handle increasing data volumes as sales and inventory grow

Accuracy: Reports must reflect real-time and historical transactional data without duplication

Security: Access to BI data must be restricted to authorized users only

Maintainability: BI views and queries should be modular and easy to update

Reliability: BI outputs must remain available even when transactional operations are restricted
