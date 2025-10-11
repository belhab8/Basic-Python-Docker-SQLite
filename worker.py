import os
import sqlite3
import pandas as pd

# URLs des données
url_produits = "https://docs.google.com/spreadsheets/d/e/2PACX-1vSawI56WBC64foMT9pKCiY594fBZk9Lyj8_bxfgmq-8ck_jw1Z49qDeMatCWqBxehEVoM6U1zdYx73V/pub?gid=0&single=true&output=csv"
url_ventes = "https://docs.google.com/spreadsheets/d/e/2PACX-1vSawI56WBC64foMT9pKCiY594fBZk9Lyj8_bxfgmq-8ck_jw1Z49qDeMatCWqBxehEVoM6U1zdYx73V/pub?gid=760830694&single=true&output=csv"
url_magasins = "https://docs.google.com/spreadsheets/d/e/2PACX-1vSawI56WBC64foMT9pKCiY594fBZk9Lyj8_bxfgmq-8ck_jw1Z49qDeMatCWqBxehEVoM6U1zdYx73V/pub?gid=714623615&single=true&output=csv"

# Création ou connexion à la DB si elle existe
db_path = os.path.join("/etc/data", "histo_ventes.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Création des tables ventes, produits et magasins
def create_db():
    cursor.execute('''CREATE TABLE IF NOT EXISTS ventes (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               date VARCHAR,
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

def import_data_to_db(table_name, csv_file):
    # Téléchargement du CSV
    df = pd.read_csv(csv_file)
    df.to_csv(f'/etc/data/{table_name}.csv')
    print(f'Téléchargement du fichier {table_name} terminé, début de l\'import.')
    # Insertion des données dans la BDD
    if table_name == 'ventes':
        ## Renommage des colonnes pour coller avec la BDD
        df.rename(columns={
            "Date": "date",
            "ID Référence produit": "id_produit",
            "Quantité": "quantite",
            "ID Magasin": "id_magasin"},inplace=True)
        ## Insertion de la ligne uniquement si elle n'existe pas déjà
        for index, row in df.iterrows():
            req = cursor.execute(
            "SELECT id FROM ventes WHERE date=? AND id_produit=? AND id_magasin=?",
            (row['date'], row['id_produit'], row['id_magasin'])
            )
            if req.fetchone() is None :
                cursor.execute(
                        "INSERT INTO ventes (date, id_produit, quantite, id_magasin) VALUES (?, ?, ?, ?)",
                        (row['date'], row['id_produit'], row['quantite'], row['id_magasin'])
            )
    else:
        ## Si table produits ou magasins, on renomme pour avoir les bons noms de colonnes
        ## Et on insère directement
        if table_name == 'produits':
            df.rename(columns={
                "Nom": "nom_produit",
                "ID Référence produit": "id_produit",
                "Prix": "prix",
                "Stock": "stock"
            }, inplace=True)
        elif table_name == 'magasins':
            df.rename(columns={
                "ID Magasin": "id_magasin",
                "Ville": "ville",
                "Nombre de salariés": "nb_salaries"
            }, inplace=True)
        df.to_sql(table_name, conn, if_exists='replace', index=False)

# Création du txt d'analyse des données
def sql_analyse():
    cursor.execute('''
                   SELECT SUM(v.quantite*p.prix)
                   FROM ventes v
                   JOIN produits p ON v.id_produit=p.id_produit''')
    ca_total = cursor.fetchone()[0]

    cursor.execute('''
                   SELECT id_produit, SUM(quantite)
                   FROM ventes
                   GROUP BY id_produit''')
    ventes_pdt = cursor.fetchall()
    df_vpdt = pd.DataFrame(ventes_pdt)

    cursor.execute('''
                   SELECT m.ville, SUM(v.quantite)
                   FROM ventes v
                   JOIN magasins m on v.id_magasin=m.id_magasin
                   GROUP BY v.id_magasin''')
    ventes_ville = cursor.fetchall()
    df_vville = pd.DataFrame(ventes_ville)

    path = os.path.join("/etc/data", "resultats.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"Chiffre d'Affaires total = {ca_total}€\n\n")
        f.write(f"Nombre de ventes réalisées pour chaque produit :\n{df_vpdt.to_string(index=False,header=['ID Produit', 'Total ventes'])}\n\n")
        f.write(f"Nombre de ventes réalisées par ville :\n{df_vville.to_string(index=False,header=['Ville', 'Total ventes'])}")

if __name__ == '__main__':
    # Création de la BDD et des tables si nécessaire
    create_db()

    # Récupération des données et import dans la BDD
    import_data_to_db('produits', url_produits)
    import_data_to_db('ventes', url_ventes)
    import_data_to_db('magasins', url_magasins)
    conn.commit()
    
    # Analyse des données et création du fichier txt
    sql_analyse()
    conn.close()