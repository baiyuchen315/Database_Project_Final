-- database/schema.sql
-- Disable foreign key checks to allow dropping tables/database
SET FOREIGN_KEY_CHECKS = 0;

-- Reset Database
DROP DATABASE IF EXISTS retail_db;
CREATE DATABASE retail_db;
USE retail_db;

-- 1. Dimension Tables
CREATE TABLE Region (
    Region_ID INT PRIMARY KEY,
    Region_Name VARCHAR(50)
) ENGINE=InnoDB;

CREATE TABLE Product (
    Product_ID INT PRIMARY KEY,
    Name VARCHAR(100),
    Price DECIMAL(10, 2)
) ENGINE=InnoDB;

-- 2. Core Entity Tables
CREATE TABLE Address (
    Address_ID INT PRIMARY KEY,
    Street VARCHAR(255),
    City VARCHAR(100),
    State VARCHAR(50),
    ZIP INT,
    Country VARCHAR(50),
    Region_ID INT,
    FOREIGN KEY (Region_ID) REFERENCES Region(Region_ID)
) ENGINE=InnoDB;

CREATE TABLE Customer (
    Customer_ID INT PRIMARY KEY,
    Name VARCHAR(100),
    Email VARCHAR(100),
    Phone VARCHAR(20),
    Gender CHAR(1),
    DOB DATE,
    Address_ID INT,
    FOREIGN KEY (Address_ID) REFERENCES Address(Address_ID)
) ENGINE=InnoDB;

-- Note: Warehouse table is missing in CSVs, so we keep Warehouse_ID as INT without FK for now
CREATE TABLE Inventory (
    Inventory_ID INT PRIMARY KEY,
    Product_ID INT,
    Warehouse_ID INT,
    Quantity_On_Hand INT,
    Reorder_Level INT,
    FOREIGN KEY (Product_ID) REFERENCES Product(Product_ID)
) ENGINE=InnoDB;

-- 3. Unstructured Data Tables
CREATE TABLE Customer_Review (
    Review_ID INT PRIMARY KEY,
    Customer_ID INT,
    Product_ID INT,
    Source VARCHAR(50),
    Rating INT,
    Review_Text TEXT,
    Sentiment_Score FLOAT,
    Created_At DATETIME,
    FOREIGN KEY (Customer_ID) REFERENCES Customer(Customer_ID),
    FOREIGN KEY (Product_ID) REFERENCES Product(Product_ID)
) ENGINE=InnoDB;

CREATE TABLE IoT_Sensor_Log (
    Log_ID INT PRIMARY KEY,
    Sensor_ID VARCHAR(50),
    Warehouse_ID INT,
    Temperature FLOAT,
    Humidity FLOAT,
    Event_Timestamp DATETIME,
    Alert_Flag INT
) ENGINE=InnoDB;

-- Re-enable foreign key checks
SET FOREIGN_KEY_CHECKS = 1;