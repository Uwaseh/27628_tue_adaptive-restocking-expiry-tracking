CREATE OR REPLACE PROCEDURE update_inventory_after_sale (
    p_product_id IN NUMBER,
    p_quantity   IN NUMBER
) AS
BEGIN
    UPDATE inventory
    SET stock_quantity = stock_quantity - p_quantity,
        last_updated = SYSDATE
    WHERE product_id = p_product_id;

    COMMIT;
END;
/

SELECT SYS_CONTEXT('USERENV','CURRENT_SCHEMA') AS schema,
       SYS_CONTEXT('USERENV','CON_NAME')       AS pdb
FROM dual;


CREATE OR REPLACE PROCEDURE pr_register_sale (
    p_product_id IN NUMBER,
    p_quantity   IN NUMBER,
    p_sale_id    OUT NUMBER
) AS
BEGIN
    INSERT INTO sales (product_id, quantity, sale_date)
    VALUES (p_product_id, p_quantity, SYSDATE)
    RETURNING sale_id INTO p_sale_id;

EXCEPTION
    WHEN OTHERS THEN
        RAISE_APPLICATION_ERROR(-20101, 'Sale registration failed');
END;
/


CREATE OR REPLACE PROCEDURE pr_update_inventory (
    p_product_id IN NUMBER,
    p_quantity   IN NUMBER
) AS
    v_stock NUMBER;
BEGIN
    SELECT stock_quantity
    INTO v_stock
    FROM inventory
    WHERE product_id = p_product_id
    FOR UPDATE;

    IF v_stock < p_quantity THEN
        RAISE_APPLICATION_ERROR(-20102, 'Insufficient stock');
    END IF;

    UPDATE inventory
    SET stock_quantity = stock_quantity - p_quantity,
        last_updated = SYSDATE
    WHERE product_id = p_product_id;

EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(-20103, 'Product not found in inventory');
END;
/

CREATE OR REPLACE PROCEDURE pr_create_restock (
    p_product_id IN NUMBER,
    p_qty        IN NUMBER DEFAULT 100
) AS
BEGIN
    INSERT INTO restock_requests (product_id, requested_qty, status)
    VALUES (p_product_id, p_qty, 'PENDING');

EXCEPTION
    WHEN DUP_VAL_ON_INDEX THEN
        NULL;
END;
/


CREATE OR REPLACE PROCEDURE pr_remove_expired_discounts AS
BEGIN
    DELETE FROM discounts
    WHERE end_date < SYSDATE;

EXCEPTION
    WHEN OTHERS THEN
        RAISE_APPLICATION_ERROR(-20104, 'Error removing expired discounts');
END;
/


CREATE OR REPLACE PROCEDURE pr_process_sale (
    p_product_id IN NUMBER,
    p_quantity   IN NUMBER,
    p_sale_id    OUT NUMBER
) AS
BEGIN
    pr_register_sale(p_product_id, p_quantity, p_sale_id);
    pr_update_inventory(p_product_id, p_quantity);

EXCEPTION
    WHEN OTHERS THEN
        RAISE;
END;
/

DECLARE
    v_sale_id NUMBER;
BEGIN
    pr_process_sale(1, 2, v_sale_id);
    DBMS_OUTPUT.PUT_LINE('Sale ID = ' || v_sale_id);
END;
/








CREATE OR REPLACE FUNCTION fn_discount_price (
    p_price NUMBER,
    p_discount NUMBER
) RETURN NUMBER IS
BEGIN
    RETURN p_price - (p_price * p_discount / 100);
END;
/


CREATE OR REPLACE FUNCTION fn_discount_price (
    p_price NUMBER,
    p_discount NUMBER
) RETURN NUMBER IS
BEGIN
    RETURN p_price - (p_price * p_discount / 100);
END;
/



CREATE OR REPLACE FUNCTION fn_is_low_stock (
    p_product_id NUMBER
) RETURN BOOLEAN IS
    v_stock NUMBER;
BEGIN
    SELECT stock_quantity
    INTO v_stock
    FROM inventory
    WHERE product_id = p_product_id;

    RETURN v_stock < 20;
END;
/






DECLARE
    CURSOR c_low_stock IS
        SELECT product_id, stock_quantity
        FROM inventory
        WHERE stock_quantity < 20;

    v_id inventory.product_id%TYPE;
    v_stock inventory.stock_quantity%TYPE;
BEGIN
    OPEN c_low_stock;
    LOOP
        FETCH c_low_stock INTO v_id, v_stock;
        EXIT WHEN c_low_stock%NOTFOUND;
        DBMS_OUTPUT.PUT_LINE('Low stock product: ' || v_id);
    END LOOP;
    CLOSE c_low_stock;
END;
/


CREATE OR REPLACE FUNCTION fn_supplier_count (
    p_product_id NUMBER
) RETURN NUMBER IS
    v_count NUMBER;
BEGIN
    SELECT COUNT(*)
    INTO v_count
    FROM product_suppliers
    WHERE product_id = p_product_id;

    RETURN v_count;
END;
/

SELECT fn_discount_price(100, 20) FROM dual;
SELECT fn_supplier_count(1) FROM dual;






DECLARE
    TYPE t_products IS TABLE OF inventory.product_id%TYPE;
    v_products t_products;
BEGIN
    SELECT product_id
    BULK COLLECT INTO v_products
    FROM inventory
    WHERE stock_quantity < 20;

    FOR i IN 1..v_products.COUNT LOOP
        DBMS_OUTPUT.PUT_LINE('Bulk product: ' || v_products(i));
    END LOOP;
END;
/





SELECT product_id,
       stock_quantity,
       RANK() OVER (ORDER BY stock_quantity DESC) AS stock_rank
FROM inventory;


SELECT product_id,
       expiry_date,
       LAG(expiry_date) OVER (ORDER BY expiry_date) AS prev_expiry
FROM inventory;


SELECT product_id,
       SUM(quantity) OVER (PARTITION BY product_id) AS total_sold
FROM sales;





CREATE OR REPLACE PACKAGE pkg_inventory AS
    PROCEDURE process_sale (
        p_product_id IN NUMBER,
        p_quantity   IN NUMBER,
        p_sale_id    OUT NUMBER
    );

    FUNCTION is_low_stock (
        p_product_id NUMBER
    ) RETURN BOOLEAN;
END pkg_inventory;
/


CREATE OR REPLACE PACKAGE BODY pkg_inventory AS

    PROCEDURE process_sale (
        p_product_id IN NUMBER,
        p_quantity   IN NUMBER,
        p_sale_id    OUT NUMBER
    ) IS
    BEGIN
        pr_process_sale(p_product_id, p_quantity, p_sale_id);
    END;

    FUNCTION is_low_stock (
        p_product_id NUMBER
    ) RETURN BOOLEAN IS
    BEGIN
        RETURN fn_is_low_stock(p_product_id);
    END;

END pkg_inventory;
/


CREATE TABLE error_log (
    error_id NUMBER GENERATED BY DEFAULT AS IDENTITY,
    error_msg VARCHAR2(200),
    error_date DATE DEFAULT SYSDATE
);

INSERT INTO error_log (error_msg) VALUES (SQLERRM);

