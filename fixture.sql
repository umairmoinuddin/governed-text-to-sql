-- Use a dedicated session. All figures are fictional and in whole USD.
CREATE TEMPORARY TABLE demo_orders (
 tenant VARCHAR, order_id INTEGER, region VARCHAR, gross_usd INTEGER, refund_usd INTEGER
);
INSERT INTO demo_orders VALUES
('atlas',1,'west',150,20),
('atlas',2,'west',90,0),
('atlas',3,'east',80,10),
('cedar',4,'west',900,300),
('cedar',5,'east',500,0);
