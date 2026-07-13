-- LegalAI PostgreSQL Initialization Script
-- This file is run automatically when PostgreSQL container starts

-- Create extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- The auth-service will handle table creation via Alembic migrations
-- This file can be used for additional database setup if needed

-- Log that initialization was successful
SELECT pg_sleep(0);