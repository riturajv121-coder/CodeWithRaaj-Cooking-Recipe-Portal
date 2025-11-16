from flask import Flask, render_template, request, redirect, url_for, flash, session
import csv
import random
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Helper to load/save CSV without pandas
def load_csv(filename):
    if not os.path.exists(filename):
        return []
    with open(filename, 'r') as f:
        return list(csv.DictReader(f))

def save_csv(filename, data, fieldnames):
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

# AI Suggestions
def generate_ai_suggestions(recipe_name):
    suggestions = []
    if 'maggi' in recipe_name.lower():
        suggestions.append("Add red chili for extra spice.")
        suggestions.append("Replace oil with butter for a richer taste.")
    elif 'pasta' in recipe_name.lower():
        suggestions.append("Add garlic and herbs for flavor.")
        suggestions.append("Use olive oil instead of vegetable oil.")
    else:
        additions = ["Add spices like cumin or paprika.", "Include fresh herbs like basil."]
        replacements = ["Replace sugar with honey.", "Use yogurt instead of cream."]
        suggestions.append(random.choice(additions))
        suggestions.append(random.choice(replacements))
    return suggestions

@app.route('/')
def home():
    recipes = load_csv('recipes.csv')
    return render_template('home.html', recipes=recipes)

@app.route('/my_recipes')
def my_recipes():
    if 'user_id' not in session:
        flash('Please log in.')
        return redirect(url_for('login'))
    recipes = load_csv('recipes.csv')
    user_recipes = [r for r in recipes if r.get('user_id') == str(session['user_id'])]
    return render_template('home.html', recipes=user_recipes, title="My Recipes")

@app.route('/recipe/<int:recipe_id>')
def view_recipe(recipe_id):
    recipes = load_csv('recipes.csv')
    recipe = next((r for r in recipes if int(r['id']) == recipe_id), None)
    return render_template('view_recipe.html', recipe=recipe)

@app.route('/add_recipe', methods=['GET', 'POST'])
def add_recipe():
    if 'user_id' not in session:
        flash('Please log in.')
        return redirect(url_for('login'))
    if request.method == 'POST':
        recipes = load_csv('recipes.csv')
        new_id = max([int(r['id']) for r in recipes], default=0) + 1
        new_recipe = {
            'id': str(new_id),
            'name': request.form['name'],
            'cuisine': request.form['cuisine'],
            'ingredients': request.form['ingredients'],
            'instructions': request.form['instructions'],
            'prep_time': request.form['prep_time'],
            'user_id': str(session['user_id'])
        }
        recipes.append(new_recipe)
        save_csv('recipes.csv', recipes, ['id', 'name', 'cuisine', 'ingredients', 'instructions', 'prep_time', 'user_id'])
        flash('Recipe added!')
        return redirect(url_for('my_recipes'))
    return render_template('add_recipe.html')

@app.route('/delete_recipe/<int:recipe_id>')
def delete_recipe(recipe_id):
    if 'user_id' not in session:
        flash('Please log in.')
        return redirect(url_for('login'))
    recipes = load_csv('recipes.csv')
    recipes = [r for r in recipes if int(r['id']) != recipe_id or r.get('user_id') != str(session['user_id'])]
    save_csv('recipes.csv', recipes, ['id', 'name', 'cuisine', 'ingredients', 'instructions', 'prep_time', 'user_id'])
    flash('Recipe deleted!')
    return redirect(url_for('home'))

@app.route('/ai_generator', methods=['GET', 'POST'])
def ai_generator():
    suggestions = []
    if request.method == 'POST':
        recipe_name = request.form['recipe_name']
        suggestions = generate_ai_suggestions(recipe_name)
    return render_template('ai_generator.html', suggestions=suggestions)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        users = load_csv('users.csv')
        username = request.form['username']
        password = request.form['password']
        if any(u['username'] == username for u in users):
            flash('Username exists!')
            return redirect(url_for('register'))
        new_user = {
            'id': str(len(users) + 1),
            'username': username,
            'password': password
        }
        users.append(new_user)
        save_csv('users.csv', users, ['id', 'username', 'password'])
        flash('Registered! Log in.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        users = load_csv('users.csv')
        username = request.form['username']
        password = request.form['password']
        user_data = next((u for u in users if u['username'] == username and u['password'] == password), None)
        if user_data:
            session['user_id'] = user_data['id']
            session['username'] = user_data['username']
            flash('Logged in!')
            return redirect(url_for('home'))
        flash('Invalid!')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out!')
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)