import sqlite3
from fuzzywuzzy import fuzz
import tkinter as tk
from tkinter import messagebox, scrolledtext
import re

# Function to identify and map place names from a sentence
def find_and_map_place_names(sentence, table_name, cursor):
    canonical_names = []
    tokens = sentence.split()

    for token in tokens:
        if token.lower() not in ['of', 'the', 'in', 'for', 'a', 'an']:
            cursor.execute(f"SELECT name FROM {table_name}")
            rows = cursor.fetchall()

            exact_matches = set()

            for row in rows:
                name = row[0]
                if token.lower() == name.lower():
                    exact_matches.add(name)

            if exact_matches:
                for name in exact_matches:
                    canonical_names.append({
                        "token": token,
                        "canonical_name": name,
                        "table": table_name
                    })
            else:
                for row in rows:
                    name = row[0]
                    similarity = fuzz.ratio(token.lower(), name.lower())
                    if similarity > 80:
                        canonical_names.append({
                            "token": token,
                            "canonical_name": name,
                            "table": table_name
                        })

    return canonical_names

# Function to handle button click
def on_submit():
    input_text = sentence_entry.get("1.0", tk.END)  # Get multi-line input
    if not input_text.strip():
        messagebox.showwarning("Input Error", "Please enter a sentence.")
        return

    sentences = re.split(r'[.!?]', input_text)  # Split the input into sentences
    conn = sqlite3.connect('geospatialdata.db')
    cursor = conn.cursor()

    place_names = []

    for sentence in sentences:
        sentence = sentence.strip()  # Remove leading/trailing spaces
        if sentence:  # Process only non-empty sentences
            place_names.extend(find_and_map_place_names(sentence, 'Countries', cursor))
            place_names.extend(find_and_map_place_names(sentence, 'States', cursor))
            place_names.extend(find_and_map_place_names(sentence, 'Cities', cursor))

    conn.close()

    # Clear previous results
    result_text.delete(1.0, tk.END)

    # Display results
    if place_names:
        for place in place_names:
            result_text.insert(tk.END, f"Token: {place['token']}, Canonical Name: {place['canonical_name']}, Table: {place['table']}\n")
    else:
        result_text.insert(tk.END, "No place names found.")

# Create the main window
root = tk.Tk()
root.title("Place Name Identifier")

# Create a label
label = tk.Label(root, text="Enter sentences (separate with . or ! or ?):")
label.pack(pady=10)

# Create a multi-line entry box
sentence_entry = scrolledtext.ScrolledText(root, width=70, height=10)
sentence_entry.pack(pady=10)

# Create a submit button
submit_button = tk.Button(root, text="Submit", command=on_submit)
submit_button.pack(pady=10)

# Create a scrolled text area for displaying results
result_text = scrolledtext.ScrolledText(root, width=70, height=15)
result_text.pack(pady=10)

# Start the GUI event loop
root.mainloop()
