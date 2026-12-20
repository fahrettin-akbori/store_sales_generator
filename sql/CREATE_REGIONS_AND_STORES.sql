-- Creates the REGIONS and STORES tables and adds the first 4 regions and 6 stores.
-- Safe to re-run: existing tables and rows are kept.
-- Run after CREATE_SOURCE_TABLE.sql, which creates the database.
-- Snowflake does not enforce PRIMARY KEY and FOREIGN KEY; the generator checks them when it reads.

USE WAREHOUSE COMPUTE_WH;
USE SCHEMA STORES_SOURCE.PUBLIC;

-- 1. Regions
CREATE TABLE IF NOT EXISTS REGIONS (
    REGION_ID    VARCHAR(50)   NOT NULL,
    REGION_NAME  VARCHAR(100)  NOT NULL,
    CONSTRAINT PK_REGIONS PRIMARY KEY (REGION_ID)
);

-- 2. Stores: each store belongs to one region
CREATE TABLE IF NOT EXISTS STORES (
    STORE_ID     VARCHAR(50)    NOT NULL,
    REGION_ID    VARCHAR(50)    NOT NULL,
    STORE_NAME   VARCHAR(100)   NOT NULL,
    BASE_AMOUNT  NUMBER(12, 2)  NOT NULL,  -- Lowest daily sales the generator produces
    OPENED_ON    DATE           NOT NULL,  -- The first BUSINESS_DATE is the day after
    CONSTRAINT PK_STORES PRIMARY KEY (STORE_ID),
    CONSTRAINT FK_STORES_REGIONS FOREIGN KEY (REGION_ID) REFERENCES REGIONS (REGION_ID)
);

-- 3. First regions
MERGE INTO REGIONS t
USING (
    SELECT * FROM (VALUES
        ('MARMARA',    'Marmara'),
        ('EGE',        'Ege'),
        ('AKDENIZ',    'Akdeniz'),
        ('IC_ANADOLU', 'İç Anadolu')
    ) AS v (REGION_ID, REGION_NAME)
) s
ON t.REGION_ID = s.REGION_ID
WHEN NOT MATCHED THEN INSERT (REGION_ID, REGION_NAME)
    VALUES (s.REGION_ID, s.REGION_NAME);

-- 4. First stores
MERGE INTO STORES t
USING (
    SELECT * FROM (VALUES
        ('BURSA',     'MARMARA',    'Bursa',     11000, '2026-01-01'::DATE),
        ('YALOVA',    'MARMARA',    'Yalova',     7000, '2026-01-01'::DATE),
        ('ISTANBUL',  'MARMARA',    'İstanbul',  15000, '2026-01-01'::DATE),
        ('IZMIR',     'EGE',        'İzmir',     10000, '2026-01-01'::DATE),
        ('ANTALYA',   'AKDENIZ',    'Antalya',    9000, '2026-01-01'::DATE),
        ('ESKISEHIR', 'IC_ANADOLU', 'Eskişehir',  8000, '2026-01-01'::DATE)
    ) AS v (STORE_ID, REGION_ID, STORE_NAME, BASE_AMOUNT, OPENED_ON)
) s
ON t.STORE_ID = s.STORE_ID
WHEN NOT MATCHED THEN INSERT (STORE_ID, REGION_ID, STORE_NAME, BASE_AMOUNT, OPENED_ON)
    VALUES (s.STORE_ID, s.REGION_ID, s.STORE_NAME, s.BASE_AMOUNT, s.OPENED_ON);

-- Check the result: expect 6 rows after the first run
SELECT r.REGION_NAME, s.*
FROM STORES s
JOIN REGIONS r ON r.REGION_ID = s.REGION_ID
ORDER BY r.REGION_NAME, s.STORE_ID;
