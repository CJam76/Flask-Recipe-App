import csv
from operator import add
import os

import pymysql


def load_password():
    path = os.path.join(os.path.expanduser("~"), "i211f26-password.txt")
    with open(path) as fh:
        return fh.read().strip()


DB_PASSWORD = load_password()


def get_connection():
    return pymysql.connect(
        host="db.luddy.indiana.edu",
        user="i211f26_flynncj",
        password=DB_PASSWORD,
        database="i211f26_flynncj",
        cursorclass=pymysql.cursors.DictCursor,
    )


def delete_recipe(rid: int) -> None:
    conn = get_connection()
    with conn.cursor() as curr:
        # curr.execute()
        curr.execute("delete from recipes where id = %s", rid)
    conn.commit()
    conn.close()

def update_rating(rid: int, new_rating: int) -> None:
    conn = get_connection()
    with conn.cursor() as curr:
        # curr.execute()
        curr.execute("update recipes set rating = %s where id = %s", (new_rating, rid),)
    conn.commit()
    conn.close()


def add_recipe(recipe: dict):
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("""insert into recipes (slug, name, description, image, rating, url)
            values (%s, %s, %s, %s, %s, %s) """,
            (
                recipe["slug"],
                recipe["name"],
                recipe["description"],
                recipe["image"],
                recipe["rating"],
                recipe["url"],
            ),
        )

    conn.commit()
    conn.close()

def get_recipes():
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("select * from recipes order by rating desc")
        recipe = curr.fetchall()
    conn.close()
    return recipe

def initialize_db():
    conn = get_connection()

    with conn.cursor() as curr:
        print("Dropping tables and re-creating them")
        curr.execute("drop table if exists recipes")


        # TODO: add "create table" variables here
        recipes_table = ("""
            create table recipes (
                id int auto_increment primary key,
                slug varchar(50),
                name varchar(50),
                description varchar(1000),
                image tinytext,
                rating int,
                url tinytext
            ) engine=InnoDB
            """)

        print("Creating the recipes table")
        curr.execute(recipes_table)
    conn.commit()
    conn.close()

    print("Add every recipe from recipes.csv")
    with open("recipes.csv") as fh:
        for row in csv.DictReader(fh):
                add_recipe(row)

def get_one_recipe(rid: int) -> dict:
    conn = get_connection()
    with conn.cursor() as curr:
        curr.execute("select * from recipes where id = %s", (rid,))
        recipe = curr.fetchone()
    conn.close()
    return recipe




if __name__ == "__main__":
    initialize_db()
    print(get_recipes())
    print(get_one_recipe(1))

    print("Adding a recipe to show that this works")
    add_recipe(
        {
            "slug": "Cheese-Cake",
            "name": "Cheese Cake",
            "description": "Delicious dessert",
            "image": "images/recipe-images/",
            "rating": "4",
            "url": "https://www.example.com",
        }
    )
