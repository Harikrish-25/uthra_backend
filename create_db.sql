-- Create database and user
CREATE DATABASE uthra_job_centre;
CREATE USER uthra_user WITH PASSWORD 'uthra_password';
GRANT ALL PRIVILEGES ON DATABASE uthra_job_centre TO uthra_user;

-- Connect to the database
\c uthra_job_centre;

-- Grant schema permissions
GRANT ALL ON SCHEMA public TO uthra_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO uthra_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO uthra_user;