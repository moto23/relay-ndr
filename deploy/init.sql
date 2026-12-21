\getenv app_password RELAY_DB_PASSWORD
CREATE ROLE relay_app LOGIN PASSWORD :'app_password';
ALTER DATABASE relay_ndr OWNER TO relay_app;
