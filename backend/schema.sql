-- 1. Users (Auth + Student Profile)
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    -- Blank 1: Make email required AND unique (hint: NOT NULL UNIQUE)
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'student',
    full_name VARCHAR(150) NOT NULL,
    phone VARCHAR(30),
    college VARCHAR(200),
    degree VARCHAR(100),
    year_of_study INTEGER,
    cgpa NUMERIC(4, 2),
    family_income INTEGER,
    category VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Scholarships (Official Details + Rule-Based Eligibility Criteria)
CREATE TABLE IF NOT EXISTS scholarships (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    provider VARCHAR(200) NOT NULL,
    description TEXT,
    amount_display VARCHAR(120) NOT NULL,
    min_cgpa NUMERIC(4, 2),
    max_family_income INTEGER,
    min_year INTEGER,
    max_year INTEGER,
    eligible_degree VARCHAR(100),
    eligible_category VARCHAR(50),
    open_date DATE,
    close_date DATE NOT NULL,
    official_url TEXT NOT NULL,
    last_verified_at DATE NOT NULL,
    is_sample BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Required Documents per Scholarship (Normalized: 1 row per document!)
CREATE TABLE IF NOT EXISTS scholarship_documents (
    id SERIAL PRIMARY KEY,
    -- Blank 2: Foreign Key referencing scholarships(id) with ON DELETE CASCADE
    scholarship_id INTEGER NOT NULL REFERENCES scholarships(id) ON DELETE CASCADE,
    document_name VARCHAR(150) NOT NULL,
    is_mandatory BOOLEAN NOT NULL DEFAULT TRUE
);

-- 4. Student Applications (Join table: User <-> Scholarship)
CREATE TABLE IF NOT EXISTS applications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    scholarship_id INTEGER NOT NULL REFERENCES scholarships(id) ON DELETE CASCADE,
    -- Blank 3: Add a CHECK constraint allowing ONLY:
    -- 'Interested', 'Not Started', 'In Progress', 'Submitted', 'Approved', 'Rejected'
    status VARCHAR(30) NOT NULL DEFAULT 'Interested' CHECK (status IN ('Interested', 'Not Started', 'In Progress', 'Submitted', 'Approved', 'Rejected')),
    notes TEXT DEFAULT '',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- Blank 4: Prevent the same user from saving the same scholarship twice!
    -- Hint: UNIQUE (user_id, scholarship_id)
    UNIQUE (user_id, scholarship_id)
);

-- 5. Per-Application Document Checklist (Prepared vs Pending)
CREATE TABLE IF NOT EXISTS application_documents (
    id SERIAL PRIMARY KEY,
    application_id INTEGER NOT NULL REFERENCES applications(id) ON DELETE CASCADE,
    document_name VARCHAR(150) NOT NULL,
    is_prepared BOOLEAN NOT NULL DEFAULT FALSE
);