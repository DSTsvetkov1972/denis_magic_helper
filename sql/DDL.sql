-- ---------- goods ----------
CREATE TABLE IF NOT EXISTS goods (
    category TEXT,
    articul  TEXT,
    good     TEXT PRIMARY KEY
);

-- ---------- order_states ----------
DROP TABLE IF EXISTS order_states CASCADE;

CREATE TABLE order_states (
    order_id        INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id         TEXT,
    user_first_name TEXT,
    user_last_name  TEXT,
    order_state     TEXT DEFAULT 'creating',
    order_rem       TEXT DEFAULT '',
    updated_at      TIMESTAMP DEFAULT now()
);

-- ---------- order_items ----------
DROP TABLE IF EXISTS order_items;

CREATE TABLE order_items (
    order_id INT  NOT NULL,
    category TEXT,
    articul  TEXT, 
    good     TEXT NOT NULL,
    qty      INT,
    unit     TEXT,
    PRIMARY KEY (order_id, good),
    CONSTRAINT fk_order_items_order
        FOREIGN KEY (order_id) REFERENCES order_states (order_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_order_items_good
        FOREIGN KEY (good) REFERENCES goods (good)
        ON DELETE RESTRICT
);

-- ---------- view ----------
DROP VIEW IF EXISTS orders;

CREATE VIEW orders AS
SELECT
    os.order_id,
    os.user_id,
    os.user_first_name,
    os.user_last_name,
    os.order_state,
    os.order_rem,    
    os.updated_at,
    oi.good,
    oi.qty,
    oi.unit
FROM order_states AS os
LEFT JOIN order_items AS oi
    ON oi.order_id = os.order_id;