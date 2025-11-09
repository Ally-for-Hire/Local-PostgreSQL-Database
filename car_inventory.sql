-- car_inventory.sql
-- Usage:
--   psql -d postgres -f car_inventory.sql
-- The script creates a local_car_inventory database (if needed), builds the cars
-- table plus CRUD helpers, and seeds it with demo data.

\set ON_ERROR_STOP on

SELECT 'CREATE DATABASE local_car_inventory;'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'local_car_inventory')
\gexec

\connect local_car_inventory

CREATE TABLE IF NOT EXISTS cars (
    car_id SERIAL PRIMARY KEY,
    vin CHAR(17) UNIQUE NOT NULL,
    make TEXT NOT NULL,
    model TEXT NOT NULL,
    model_year SMALLINT NOT NULL CHECK (model_year BETWEEN 1886 AND EXTRACT(YEAR FROM NOW()) + 1),
    color TEXT NOT NULL,
    market_value NUMERIC(12,2) NOT NULL CHECK (market_value >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_cars_updated_at ON cars;
CREATE TRIGGER trg_cars_updated_at
BEFORE UPDATE ON cars
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

TRUNCATE TABLE cars RESTART IDENTITY;

INSERT INTO cars (vin, make, model, model_year, color, market_value) VALUES
('1HGCM82633A004352','Honda','Accord',2020,'Blue',22000.00),
('1FA6P8CF1F5374928','Ford','Mustang GT',2022,'Red',38500.00),
('WBA8E9C51GK644321','BMW','330i',2021,'White',42000.00),
('5YJSA1E26MF168213','Tesla','Model S',2023,'Midnight Silver',89900.00),
('3N1AB7AP7GY297654','Nissan','Sentra',2019,'Gray',15500.00),
('1C4RJEBG4MC892341','Jeep','Grand Cherokee',2022,'Green',46800.00),
('JHMZF1D46FS023876','Honda','CR-Z',2018,'Yellow',17800.00),
('1GTN1LEC0FZ906735','GMC','Sierra 1500',2024,'Silver',49500.00),
('19XFC2F59JE207654','Acura','ILX',2020,'Black',26500.00),
('1N4BL4EV3KC123987','Nissan','Altima',2021,'Pearl White',24800.00);

-- Smoke-test helpers (uncomment the line you need):
-- SELECT * FROM list_cars();
-- SELECT get_car(1);
-- SELECT update_car(1,'1HGCM82633A004352','Honda','Accord Touring',2020,'Blue',23000.00);
-- SELECT delete_car(10);
