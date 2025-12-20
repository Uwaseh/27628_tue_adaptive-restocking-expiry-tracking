# Adaptive Restocking and Expiry Tracking System  
**For Online Perishable Goods Store**

---

## 📌 Project Overview
This project implements an Oracle PL/SQL–based system for managing perishable goods in an online store.  
It focuses on **adaptive restocking**, **expiry tracking**, **auditing**, and **business intelligence** to reduce waste, improve decision-making, and ensure compliance.

---

## 👤 Student Information
- **Name:** Uwase Honette  
- **Student ID:** 27628  
- **Course:** Database Systems (Oracle PL/SQL)  
- **Institution:** AUCA  
- **Date:** 2025-11-16  

---

## ❗ Problem Statement
Online stores handling perishable goods suffer significant losses due to poor expiry tracking and manual inventory control.  
Lack of automation leads to expired products, audit issues, and weak data-driven decisions.  
This system addresses these challenges using database-driven logic, triggers, and analytics.

---

## 🎯 Key Objectives
- Track perishable inventory and expiry dates accurately  
- Reduce waste caused by expired products  
- Automate restocking using PL/SQL logic  
- Enforce auditing and security controls  
- Provide BI dashboards, KPIs, and analytical reports  

---

## ⚙️ Quick Start Instructions
1. Open **Oracle SQL Developer**
2. Connect to the provided **PDB**
3. Execute DDL scripts to create tables
4. Run DML scripts to insert sample data
5. Compile procedures, functions, triggers, and packages
6. Execute test cases and review audit logs

---

## 🔗 Project Documentation
- `Documentation/architecture.md`
- `Documentation/data_dictionary.md`
- `Documentation/design_decisions.md`
- `PLSQL_Capstone_Project_Enhanced_BI.md`

---

## 🗂️ System Architecture Overview
High-level architecture including database logic, auditing, BI, and monitoring.


<img width="793" height="155" alt="PDB_CREATED" src="https://github.com/user-attachments/assets/8eb0e823-4cef-4060-b981-54e22c496e5b" />

![](screenshots/PDB_CREATED.PNG)
---

## 📊 Entity Relationship Diagram (ERD)
Shows all core tables including inventory, products, suppliers, sales, expiry tracking, and audits.


<img width="1366" height="721" alt="ERD" src="https://github.com/user-attachments/assets/3ce8eee7-8dae-4e5a-af1b-3ee4c629089a" />

---

## 🔁 Business Process (BPMN)
Workflow for inventory intake, sales, expiry checks, restocking, and auditing.

<img width="1024" height="594" alt="BPMN IO_Screenshot" src="https://github.com/user-attachments/assets/fe619048-a04e-4e20-b948-1310d990ebe0" />

![](screenshots/fn-low-stock.PNG)

---

## 🧱 Database Structure (SQL Developer)
Database objects as viewed in Oracle SQL Developer.


---<img width="1339" height="715" alt="package-inventory" src="https://github.com/user-attachments/assets/dc57bfa4-0136-4128-8430-c144489c20ef" />


## 📦 Sample Data (5–10 Rows)
Inserted records demonstrating real system usage.

![](screenshots/aggregation.PNG)
<img width="1366" height="742" alt="aggregation" src="https://github.com/user-attachments/assets/2a718a16-e806-45b1-8ce7-adc6ecc6943e" />

---

## ⚡ Procedures & Triggers (Editor View)
Core PL/SQL logic for restocking, expiry validation, and auditing.
<img width="1347" height="728" alt="function-discount-price" src="https://github.com/user-attachments/assets/92b927fa-b91a-4cd2-8f63-a9b821bb483c" />


<img width="1366" height="717" alt="insert-holiday" src="https://github.com/user-attachments/assets/fcb8ef28-d8cc-4375-a098-3a1fd0d6c09a" />

![](screenshots/function-discount-price.PNG)  
![](screenshots/insert-holiday.PNG)

---

## ✅ Test Results & Execution
Successful execution of procedures, triggers, and validations.

![](screenshots/Granted.PNG)

---<img width="1366" height="739" alt="test5" src="https://github.com/user-attachments/assets/fdd92dfd-85d1-412e-8b70-cb0c79f2577d" />


<img width="1366" height="742" alt="test2" src="https://github.com/user-attachments/assets/2577c3f3-c584-466f-b1ed-856024babcc0" />

<img width="1357" height="728" alt="test1" src="https://github.com/user-attachments/assets/5dd5283b-1bdf-4dde-8955-f4913e05cb30" />

## 🔐 Audit Logs
Audit trail capturing logins, data changes, and restricted actions.

<img width="1366" height="742" alt="Audit-login" src="https://github.com/user-attachments/assets/391212e4-335c-4376-b30b-94e66b6d1d29" />

  
![](screenshots/Archive_log.PNG)

---<img width="1024" height="432" alt="Archive_log" src="https://github.com/user-attachments/assets/b36617dc-e940-4e04-bad9-8dc3b7b6c680" />


## 📈 Business Intelligence & Analytics (Summary)


<img width="5370" height="3270" alt="BI_dashboard_actual_data (1)" src="https://github.com/user-attachments/assets/8144c0f7-d9f9-46f3-b499-201fb802c257" />

### KPIs Defined
- Expired stock rate  
- Restocking frequency  
- Sales vs waste ratio  
- Audit violation count  

### Dashboards
- Executive Summary (KPI cards & trends)
- Audit Dashboard (violations, denials)
- Performance Dashboard (resource usage)

![](screenshots/OEM-monitoring.PNG)
<img width="1299" height="716" alt="OEM-monitoring" src="https://github.com/user-attachments/assets/d28a1f10-0ef5-44ed-a091-c580579827f9" />

---

## 🧠 Code Documentation (Summary)
- All DDL (`CREATE TABLE` statements)
- All DML (`INSERT` scripts)
- Stored procedures with parameters
- Functions with return types
- Triggers with logic explanation
- Packages (specification & body)
- Analytics queries (aggregations & window functions)

---
##  MY INNOVATION
<img width="1361" height="761" alt="image" src="https://github.com/user-attachments/assets/a256b09d-e2da-4c9c-aa36-c237a333733a" />


## 📘 Data Dictionary (Excerpt)

| Table      | Column     | Type        | Constraints        | Purpose |
|------------|------------|-------------|--------------------|---------|
| PRODUCTS   | PRODUCT_ID | NUMBER(10)  | PK, NOT NULL       | Product identifier |
| INVENTORY  | QTY        | NUMBER(10)  | NOT NULL           | Stock quantity |
| SALES      | SALE_DATE  | DATE        | NOT NULL           | Sale timestamp |
| AUDIT_LOG  | ACTION     | VARCHAR2    | NOT NULL           | Audit action |

---

## 🏁 Conclusion
The system successfully demonstrates advanced Oracle PL/SQL features including automation, auditing, and analytics.  
It provides a scalable and data-driven solution for managing perishable goods while supporting operational and executive decision-making.

---
