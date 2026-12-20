-- Library Management System - MySQL schema
-- Run with:  mysql -u root -p < database/schema.sql
-- (or let the app create it for you:  python -m database.setup)

CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

-- Each fact is stored once (3NF): a book, a member and a loan are separate tables.

CREATE TABLE IF NOT EXISTS books (
    book_id   INT AUTO_INCREMENT PRIMARY KEY,
    title     VARCHAR(150) NOT NULL,
    author    VARCHAR(100) NOT NULL,
    isbn      VARCHAR(20)  UNIQUE,
    year      INT          NOT NULL,
    quantity  INT          NOT NULL DEFAULT 1 CHECK (quantity >= 0)
);

CREATE TABLE IF NOT EXISTS members (
    member_id    INT AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    email        VARCHAR(100),
    phone        VARCHAR(20),
    member_type  ENUM('Student', 'Lecturer', 'Staff') NOT NULL DEFAULT 'Student'
);

CREATE TABLE IF NOT EXISTS loans (
    loan_id        INT AUTO_INCREMENT PRIMARY KEY,
    book_id        INT  NOT NULL,
    member_id      INT  NOT NULL,
    date_borrowed  DATE NOT NULL,
    date_due       DATE NOT NULL,
    returned       BOOLEAN NOT NULL DEFAULT FALSE,
    date_returned  DATE NULL,
    CONSTRAINT fk_loans_book   FOREIGN KEY (book_id)   REFERENCES books(book_id)     ON DELETE RESTRICT,
    CONSTRAINT fk_loans_member FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE RESTRICT
);
