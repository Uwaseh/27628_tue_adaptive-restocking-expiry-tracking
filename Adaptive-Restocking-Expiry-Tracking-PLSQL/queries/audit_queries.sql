------------------------------------------------------------
-- AUDIT LOG QUERIES
-- Used to verify trigger enforcement and DML restrictions.
------------------------------------------------------------
SELECT *
FROM audit_log
ORDER BY audit_id DESC;

SELECT *
FROM audit_log
WHERE status = 'DENIED'
ORDER BY action_date DESC;

SELECT *
FROM audit_log
WHERE status = 'ALLOWED'
ORDER BY action_date DESC;

SELECT *
FROM audit_log
WHERE message LIKE '%blocked%'
ORDER BY action_date DESC;


SELECT *
FROM audit_log
ORDER BY action_date DESC
FETCH FIRST 10 ROWS ONLY;


