-- Creates the source system database and its SALES table, filled by main.py.
-- Safe to re-run: existing objects and data are kept.
-- Run before CREATE_REGIONS_AND_STORES.sql.

USE WAREHOUSE COMPUTE_WH;

CREATE DATABASE IF NOT EXISTS STORES_SOURCE
    COMMENT = 'Simulated source system, filled by store_sales_generator';

USE SCHEMA STORES_SOURCE.PUBLIC;

CREATE TABLE IF NOT EXISTS SALES (
    REGION_ID      VARCHAR(50)    NOT NULL,
    STORE_ID       VARCHAR(50)    NOT NULL,
    BUSINESS_DATE  DATE           NOT NULL,  -- Processing day: the pipeline loads the row that morning
    AMOUNT         NUMBER(12, 2),            -- NULL when the store has not reported yet
    CREATED_AT     TIMESTAMP_NTZ,            -- When this row was generated, after 22:00; a correction is a new row
    UPDATED_AT     TIMESTAMP_NTZ             -- Same as CREATED_AT; the latest one per store and day is the current amount
);

-- Check the result
DESCRIBE TABLE SALES;
