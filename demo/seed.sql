-- Original fictional fixtures; no data exported from a school or live database.
PRAGMA foreign_keys = ON;
CREATE TABLE language(language_id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE category(category_id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE film(
  film_id INTEGER PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL,
  release_year INTEGER NOT NULL, rating TEXT NOT NULL, length INTEGER NOT NULL,
  rental_rate REAL NOT NULL, language_id INTEGER NOT NULL REFERENCES language(language_id)
);
CREATE TABLE film_category(
  film_id INTEGER NOT NULL REFERENCES film(film_id),
  category_id INTEGER NOT NULL REFERENCES category(category_id),
  PRIMARY KEY (film_id, category_id)
);
INSERT INTO language VALUES (1,'English'), (2,'German');
INSERT INTO category VALUES (1,'Adventure'), (2,'Drama');
INSERT INTO film VALUES
 (1,'Alpha Trail','A fictional mountain expedition.',2004,'PG',90,1.50,1),
 (2,'Beta Trail','A fictional railway expedition.',2006,'PG',95,1.50,1),
 (3,'Gamma Trail','A fictional night journey.',2007,'R',115,2.50,2),
 (4,'The Quiet Observatory','A fictional visit to an observatory.',2002,'PG',80,1.50,2);
INSERT INTO film_category VALUES (1,1),(2,1),(2,2),(3,2),(4,2);
