# Copyright © 2023-2026, Alexander L. Hayes, Erika Lee, and You
# BSD 3-Clause License

import csv

from flask import Flask, render_template, url_for, redirect, request
from flaskapp import database as db

app = Flask(__name__)

# Data loading operations

# create step


def sluggify_recipe_name(name: str) -> str:
    """Convert a recipe name to a "slug" string

    Recipe names typically have spaces, which look like %20 in a URL. This looks terrible, so we will replace the spaces with a hyphen: `-`.

    >>> sluggify_recipe_name("Three Bean Chili")
    'Three-Bean-Chili'
    >>> sluggify_recipe_name("S'mores")
    'Smores'
    """
    return name.replace(" ", "-").replace("'", "")

# def validate_recipe(name, description, rating, url) -> dict[str, str]:
#     return {
#         'name': name if (1 <= len(name) <= 50) else "",
#         'description': description if (1 <= len(description) <= 1000) else "",
#         'rating': rating if rating in ("1", "2", "3", "4", "5") else "",
#         'url': url if (1 <= len(url) <= 255) else "",
#     }
#
def validate_recipe(name: str, description: str, rating: str, url: str):

    validated = {
        "name": "",
        "description": "",
        "rating": "",
        "url": "",
    }

    if 1 <= len(name) <= 50:
        validated["name"] = name
    if 1 <= len(description) <= 50:
        validated["description"] = description
    if rating in ("1", "2", "3", "4", "5"):
        validated["rating"] = rating
    if 5 <= len(url) <= 255:
        validated["url"] = url

    return validated



# Routes
#     e.g. your @app.route("/") below

@app.route("/")
def display_index():
    return render_template("index.jinja2", all_recipes = db.get_recipes(),)

@app.route("/about/")
def display_about():
    return render_template("about.jinja2")

@app.route("/recipe/<recipe_id>/")
def display_recipe(recipe_id):
    specific_recipe = db.get_one_recipe(recipe_id)
    specific_recipe["rating"] = "⭐️" * int(specific_recipe["rating"])
    return render_template("recipe.jinja2", recipe=specific_recipe)

@app.route("/add-recipe/", methods=['GET', 'POST'])
def handle_new_recipe():
    if request.method == "GET":
        return render_template("recipe-form.jinja2")
    else:
        #POST
        # Get data from user
        name = request.form["name"]
        description = request.form["description"]
        rating = request.form["rating"]
        url = request.form["url"]

        # Validate the data coming out of the form
        assert rating in ("1", "2", "3", "4", "5")

        validated = validate_recipe(name, description, rating, url)

        if not all(validated.values()):
            return render_template("recipe-form.jinja2", recipe=validated)


        # Create a dictionary for a new recipe
        db.add_recipe({
            "name": name,
                    "slug": sluggify_recipe_name(name),
                    "description": description,
                    "rating": rating,
                    "url": url,
                    "image": "images/recipe-images/null_image.jpg",
        })
        # Load the previous set of recipes

        # "add" a new recipe

        # Write it back to the CSV file
        #       This is where we want a database
        #
        return redirect(url_for('display_index'))

@app.route("/recipe/<rid>/delete/", methods=["POST"])
def handle_delete_recipe(rid):
    db.delete_recipe(rid)
    return redirect(url_for("display_index"))

@app.route("/recipe/<rid>/update/rating/", methods=["POST"])
def handle_rating_update(rid):
    new_rating = request.form["rating"]
    assert rid
    assert str(rid).isnumeric()
    assert new_rating in ("1", "2", "3", "4", "5")
    db.update_rating(rid, new_rating)
    return redirect(url_for("display_index"))
