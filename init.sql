-- Restaurant Forecasting Database Schema with Sample Data

-- 1. Menu Items Table
CREATE TABLE menu_items (
    item_id SERIAL PRIMARY KEY,
    item_name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    price DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Ingredients Table
CREATE TABLE ingredients (
    ingredient_id SERIAL PRIMARY KEY,
    ingredient_name VARCHAR(100) NOT NULL,
    unit VARCHAR(20), -- kg, liters, pieces, etc.
    unit_cost DECIMAL(10, 2),
    shelf_life_days INT,
    min_stock_level DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Recipe/Bill of Materials (links menu items to ingredients)
CREATE TABLE recipe_ingredients (
    recipe_id SERIAL PRIMARY KEY,
    item_id INT REFERENCES menu_items(item_id),
    ingredient_id INT REFERENCES ingredients(ingredient_id),
    quantity_needed DECIMAL(10, 3), -- quantity per dish
    UNIQUE(item_id, ingredient_id)
);

-- 4. Daily Sales Table
CREATE TABLE daily_sales (
    sale_id SERIAL PRIMARY KEY,
    sale_date DATE NOT NULL,
    item_id INT REFERENCES menu_items(item_id),
    quantity_sold INT NOT NULL,
    revenue DECIMAL(10, 2),
    day_of_week INT, -- 0=Monday, 6=Sunday
    is_weekend BOOLEAN,
    is_holiday BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. External Factors Table
CREATE TABLE external_factors (
    factor_id SERIAL PRIMARY KEY,
    factor_date DATE NOT NULL UNIQUE,
    weather_condition VARCHAR(50), -- sunny, rainy, snowy, etc.
    temperature DECIMAL(5, 2),
    is_local_event BOOLEAN DEFAULT FALSE,
    event_description VARCHAR(200),
    promotion_active BOOLEAN DEFAULT FALSE
);

-- 6. Inventory Table (current stock levels)
CREATE TABLE inventory (
    inventory_id SERIAL PRIMARY KEY,
    ingredient_id INT REFERENCES ingredients(ingredient_id),
    current_stock DECIMAL(10, 2),
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 7. Purchase Orders Table (for historical purchasing patterns)
CREATE TABLE purchase_orders (
    order_id SERIAL PRIMARY KEY,
    order_date DATE NOT NULL,
    ingredient_id INT REFERENCES ingredients(ingredient_id),
    quantity_ordered DECIMAL(10, 2),
    total_cost DECIMAL(10, 2),
    supplier VARCHAR(100)
);

-- ============================================
-- INSERT SAMPLE DATA
-- ============================================

-- Insert Menu Items
INSERT INTO menu_items (item_name, category, price) VALUES
('Margherita Pizza', 'Pizza', 12.99),
('Pepperoni Pizza', 'Pizza', 14.99),
('Caesar Salad', 'Salad', 8.99),
('Spaghetti Carbonara', 'Pasta', 13.99),
('Grilled Chicken Sandwich', 'Sandwich', 11.99),
('Cheeseburger', 'Burger', 10.99),
('Fish and Chips', 'Main', 15.99),
('Chocolate Cake', 'Dessert', 6.99),
('Tiramisu', 'Dessert', 7.99),
('Iced Coffee', 'Beverage', 4.99);

-- Insert Ingredients
INSERT INTO ingredients (ingredient_name, unit, unit_cost, shelf_life_days, min_stock_level) VALUES
('Pizza Dough', 'kg', 3.50, 3, 10.0),
('Tomato Sauce', 'liters', 8.00, 14, 5.0),
('Mozzarella Cheese', 'kg', 12.00, 7, 8.0),
('Pepperoni', 'kg', 15.00, 7, 5.0),
('Lettuce', 'kg', 4.00, 5, 3.0),
('Chicken Breast', 'kg', 8.50, 3, 10.0),
('Ground Beef', 'kg', 9.00, 3, 8.0),
('Pasta', 'kg', 2.50, 180, 15.0),
('Eggs', 'pieces', 0.30, 21, 100),
('Flour', 'kg', 1.50, 90, 20.0),
('Chocolate', 'kg', 18.00, 180, 3.0),
('Fish Fillet', 'kg', 16.00, 2, 5.0),
('Potatoes', 'kg', 2.00, 14, 15.0),
('Coffee Beans', 'kg', 25.00, 90, 5.0),
('Parmesan', 'kg', 20.00, 30, 2.0);

-- Insert Recipe Ingredients (Bill of Materials)
INSERT INTO recipe_ingredients (item_id, ingredient_id, quantity_needed) VALUES
-- Margherita Pizza
(1, 1, 0.3),  -- 300g dough
(1, 2, 0.1),  -- 100ml sauce
(1, 3, 0.15), -- 150g mozzarella
-- Pepperoni Pizza
(2, 1, 0.3),
(2, 2, 0.1),
(2, 3, 0.15),
(2, 4, 0.08), -- 80g pepperoni
-- Caesar Salad
(3, 5, 0.2),  -- 200g lettuce
(3, 15, 0.02), -- 20g parmesan
-- Spaghetti Carbonara
(4, 8, 0.15), -- 150g pasta
(4, 9, 2),    -- 2 eggs
(4, 15, 0.03), -- 30g parmesan
-- Grilled Chicken Sandwich
(5, 6, 0.15), -- 150g chicken
(5, 5, 0.05), -- 50g lettuce
-- Cheeseburger
(6, 7, 0.15), -- 150g beef
(6, 3, 0.03), -- 30g cheese
-- Fish and Chips
(7, 12, 0.2), -- 200g fish
(7, 13, 0.3), -- 300g potatoes
-- Chocolate Cake
(8, 11, 0.08), -- 80g chocolate
(8, 10, 0.05), -- 50g flour
(8, 9, 1),     -- 1 egg
-- Iced Coffee
(10, 14, 0.015); -- 15g coffee

-- Generate 180 days of historical sales data (6 months)
-- This function generates realistic sales patterns with seasonality
DO $$
DECLARE
    start_date DATE := CURRENT_DATE - INTERVAL '180 days';
    curr_date DATE;
    day_num INT;
    base_qty INT;
    qty INT;
    item_rec RECORD;
BEGIN
    FOR day_num IN 0..179 LOOP
        curr_date := start_date + day_num;
        
        -- Loop through each menu item
        FOR item_rec IN SELECT item_id, price, category FROM menu_items LOOP
            -- Base quantity varies by category
            base_qty := CASE 
                WHEN item_rec.category = 'Pizza' THEN 25
                WHEN item_rec.category = 'Burger' THEN 18
                WHEN item_rec.category = 'Pasta' THEN 15
                WHEN item_rec.category = 'Salad' THEN 12
                WHEN item_rec.category = 'Dessert' THEN 10
                WHEN item_rec.category = 'Beverage' THEN 30
                ELSE 15
            END;
            
            -- Add weekend boost (Friday, Saturday, Sunday)
            IF EXTRACT(DOW FROM curr_date) IN (5, 6, 0) THEN
                base_qty := base_qty * 1.5;
            END IF;
            
            -- Add random variation (+/- 30%)
            qty := base_qty + (RANDOM() * 0.6 - 0.3) * base_qty;
            qty := GREATEST(qty, 1); -- At least 1 sale
            
            -- Insert sale record
            INSERT INTO daily_sales (sale_date, item_id, quantity_sold, revenue, day_of_week, is_weekend, is_holiday)
            VALUES (
                curr_date,
                item_rec.item_id,
                qty,
                qty * item_rec.price,
                EXTRACT(DOW FROM curr_date),
                EXTRACT(DOW FROM curr_date) IN (5, 6, 0),
                FALSE
            );
        END LOOP;
    END LOOP;
END $$;

-- Insert External Factors
DO $$
DECLARE
    start_date DATE := CURRENT_DATE - INTERVAL '180 days';
    curr_date DATE;
    day_num INT;
    weather_options TEXT[] := ARRAY['sunny', 'cloudy', 'rainy', 'snowy'];
BEGIN
    FOR day_num IN 0..179 LOOP
        curr_date := start_date + day_num;
        
        INSERT INTO external_factors (factor_date, weather_condition, temperature, is_local_event, promotion_active)
        VALUES (
            curr_date,
            weather_options[1 + floor(random() * 4)],
            10 + (RANDOM() * 25), -- Temperature between 10-35°C
            RANDOM() < 0.1, -- 10% chance of local event
            RANDOM() < 0.15 -- 15% chance of promotion
        );
    END LOOP;
END $$;

-- Insert Current Inventory Levels
INSERT INTO inventory (ingredient_id, current_stock)
SELECT ingredient_id, min_stock_level * 2
FROM ingredients;

-- Insert Sample Purchase Orders (last 30 days)
DO $$
DECLARE
    start_date DATE := CURRENT_DATE - INTERVAL '30 days';
    ing_rec RECORD;
BEGIN
    FOR ing_rec IN SELECT ingredient_id, unit_cost FROM ingredients LOOP
        -- Generate 4-6 purchase orders per ingredient over 30 days
        FOR i IN 1..5 LOOP
            INSERT INTO purchase_orders (order_date, ingredient_id, quantity_ordered, total_cost, supplier)
            VALUES (
                start_date + (RANDOM() * 30)::INT,
                ing_rec.ingredient_id,
                10 + (RANDOM() * 40), -- 10-50 units
                (10 + (RANDOM() * 40)) * ing_rec.unit_cost,
                'Supplier ' || (1 + floor(RANDOM() * 3))
            );
        END LOOP;
    END LOOP;
END $$;

-- ============================================
-- USEFUL QUERIES FOR FORECASTING
-- ============================================

-- View: Aggregated daily sales with external factors
CREATE VIEW daily_sales_summary AS
SELECT 
    ds.sale_date,
    ds.day_of_week,
    ds.is_weekend,
    ds.is_holiday,
    ef.weather_condition,
    ef.temperature,
    ef.is_local_event,
    ef.promotion_active,
    SUM(ds.quantity_sold) as total_items_sold,
    SUM(ds.revenue) as total_revenue,
    COUNT(DISTINCT ds.item_id) as items_variety
FROM daily_sales ds
LEFT JOIN external_factors ef ON ds.sale_date = ef.factor_date
GROUP BY ds.sale_date, ds.day_of_week, ds.is_weekend, ds.is_holiday, 
         ef.weather_condition, ef.temperature, ef.is_local_event, ef.promotion_active
ORDER BY ds.sale_date;

-- View: Daily ingredient consumption
CREATE VIEW daily_ingredient_consumption AS
SELECT 
    ds.sale_date,
    i.ingredient_id,
    i.ingredient_name,
    i.unit,
    SUM(ds.quantity_sold * ri.quantity_needed) as total_consumed
FROM daily_sales ds
JOIN recipe_ingredients ri ON ds.item_id = ri.item_id
JOIN ingredients i ON ri.ingredient_id = i.ingredient_id
GROUP BY ds.sale_date, i.ingredient_id, i.ingredient_name, i.unit
ORDER BY ds.sale_date, i.ingredient_name;

-- View: Item sales by category over time
CREATE VIEW category_sales_trend AS
SELECT 
    ds.sale_date,
    mi.category,
    SUM(ds.quantity_sold) as items_sold,
    SUM(ds.revenue) as revenue
FROM daily_sales ds
JOIN menu_items mi ON ds.item_id = mi.item_id
GROUP BY ds.sale_date, mi.category
ORDER BY ds.sale_date, mi.category;

-- Sample query to check data
SELECT * FROM daily_sales_summary ORDER BY sale_date DESC LIMIT 30;