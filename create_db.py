import sqlite3

# Création ou connexion à la DB si elle existe
conn = sqlite3.connect('histo_ventes.db')
cursor = conn.cursor()

# Création des tables ventes, produits et magasins
cursor.execute('''CREATE TABLE IF NOT EXISTS ventes (
               id INT PRIMARY KEY NOT NULL,
               date DATE,
               id_produit INT,
               quantite INT,
               id_magasin INT)
               ''')

cursor.execute('''
               CREATE TABLE IF NOT EXISTS produits (
               id_produit INT PRIMARY KEY NOT NULL,
               nom_produit VARCHAR,
               prix FLOAT,
               stock INT)
               ''')

cursor.execute('''
               CREATE TABLE IF NOT EXISTS magasins (
               id_magasin INT PRIMARY KEY NOT NULL,
               ville VARCHAR,
               nb_salaries INT
               )
               ''')

conn.commit()
conn.close()