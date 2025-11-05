-- Initialize DocAI database
-- This script runs when the PostgreSQL container starts for the first time

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Create database (if not exists)
SELECT 'CREATE DATABASE docai'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'docai');

-- Connect to docai database
\c docai;

-- Create schemas if needed
-- Tables will be created by Alembic migrations