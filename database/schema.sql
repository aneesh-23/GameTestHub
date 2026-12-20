CREATE DATABASE IF NOT EXISTS gametesthub
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE gametesthub;

-- Table 1: Test Cases
CREATE TABLE IF NOT EXISTS test_cases (
    id INT AUTO_INCREMENT PRIMARY KEY,
    test_case_code VARCHAR(20) NOT NULL UNIQUE,
    title VARCHAR(150) NOT NULL,
    description TEXT,
    preconditions TEXT,
    steps_to_reproduce TEXT,
    expected_result TEXT,
    priority ENUM(
        'Low', 'Medium', 'High', 'Critical'
    ) DEFAULT 'Medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP
);

-- Table 2: Test Execution Results
CREATE TABLE IF NOT EXISTS test_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    test_case_id INT NOT NULL,
    execution_status ENUM(
        'Pass', 'Fail', 'Blocked', 'Not Run'
    ) DEFAULT 'Not Run',
    actual_result TEXT,
    executed_by VARCHAR(100),
    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (test_case_id)
        REFERENCES test_cases(id)
        ON DELETE CASCADE
);

-- Table 3: Bug Reports
CREATE TABLE IF NOT EXISTS bug_reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bug_code VARCHAR(20) NOT NULL UNIQUE,
    title VARCHAR(150) NOT NULL,
    description TEXT,
    steps_to_reproduce TEXT,
    expected_result TEXT,
    actual_result TEXT,
    severity ENUM(
        'Low', 'Medium', 'High', 'Critical'
    ) DEFAULT 'Medium',
    status ENUM(
        'Open', 'In Progress', 'Fixed', 'Closed'
    ) DEFAULT 'Open',
    test_case_id INT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (test_case_id)
        REFERENCES test_cases(id)
        ON DELETE SET NULL
);