USE gametesthub;

-- Table 1: Test Plans

CREATE TABLE IF NOT EXISTS test_plans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    plan_code VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(150) NOT NULL,
    game_title VARCHAR(150) NOT NULL,
    platform VARCHAR(50) NOT NULL,
    build_version VARCHAR(50),
    description TEXT,
    status ENUM(
        'Draft',
        'Active',
        'Completed'
    ) DEFAULT 'Draft',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP
);

-- Table 2: Test Plan and Test Case Mapping

CREATE TABLE IF NOT EXISTS test_plan_cases (
    plan_id INT NOT NULL,
    test_case_id INT NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (plan_id, test_case_id),

    FOREIGN KEY (plan_id)
        REFERENCES test_plans(id)
        ON DELETE CASCADE,

    FOREIGN KEY (test_case_id)
        REFERENCES test_cases(id)
        ON DELETE CASCADE
);
