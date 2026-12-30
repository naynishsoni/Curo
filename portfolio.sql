CREATE SCHEMA portfolio;
CREATE TABLE portfolio.tasks (id integer PRIMARY KEY, title text NOT NULL);
INSERT INTO portfolio.tasks VALUES (1,'Take a screen break'),(2,'Plan tomorrow’s tasks'),(3,'Update your journal');
