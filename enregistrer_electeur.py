# enregistrer_electeur.py
import requests
import json

response = requests.post('http://127.0.0.1:5000/admin/register_voter')
data = response.json()

# Sauvegarde des clés dans des fichiers pour une réutilisation facile
with open('public_key.pem', 'w') as f:
    f.write(data['public_key'])
with open('private_key.pem', 'w') as f:
    f.write(data['private_key'])

print("Clés sauvegardées dans public_key.pem et private_key.pem")