# blockchain.py
import hashlib
import json
from time import time
from flask import render_template
from flask import Flask, jsonify, request
from crypto_utils import verify_signature, serialize_public_key, generate_key_pair

class Blockchain:
    def __init__(self):
        self.chain = []
        self.current_transactions = []
        self.authorized_voters = set()
        self.new_block(previous_hash='1', proof=100)

    def new_block(self, proof, previous_hash=None):
        block = {
            'index': len(self.chain) + 1,
            'timestamp': time(),
            'transactions': self.current_transactions,
            'proof': proof,
            'previous_hash': previous_hash or self.hash(self.chain[-1]),
        }
        self.current_transactions = []
        self.chain.append(block)
        return block

    def register_voter(self, public_key_pem):
        """Enregistre un électeur (ajoute sa clé publique à la liste blanche)."""
        self.authorized_voters.add(public_key_pem)

    def has_voted(self, public_key_pem):
        """Vérifie si une clé publique a déjà voté (parcours de la chaîne)."""
        for block in self.chain:
            for tx in block['transactions']:
                if tx.get('voter_public_key') == public_key_pem:
                    return True
        return False

    def new_vote(self, voter_public_key_pem, candidate_id, timestamp, signature):
        """Ajoute un vote si l'électeur est autorisé, n'a pas encore voté, et la signature est valide."""
        if voter_public_key_pem not in self.authorized_voters:
            return False, "Électeur non autorisé"
        if self.has_voted(voter_public_key_pem):
            return False, "Cet électeur a déjà voté"
        if not verify_signature(voter_public_key_pem, candidate_id, timestamp, signature):
            return False, "Signature invalide"
        
        transaction = {
            'voter_public_key': voter_public_key_pem,
            'candidate': candidate_id,
            'timestamp': timestamp,
            'signature': signature
        }
        self.current_transactions.append(transaction)
        return True, "Vote accepté"

    @staticmethod
    def hash(block):
        block_string = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    @property
    def last_block(self):
        return self.chain[-1]

    def proof_of_work(self, last_proof):
        proof = 0
        while self.valid_proof(last_proof, proof) is False:
            proof += 1
        return proof

    @staticmethod
    def valid_proof(last_proof, proof):
        guess = f'{last_proof}{proof}'.encode()
        guess_hash = hashlib.sha256(guess).hexdigest()
        return guess_hash[:4] == "0000"

# --- API Flask ---
app = Flask(__name__)
blockchain = Blockchain()

# Route pour enregistrer un électeur (admin seulement, ici sans authentification pour simplifier)
@app.route('/admin/register_voter', methods=['POST'])
def register_voter():
    # Génère une paire de clés pour l'électeur
    priv_key, pub_key = generate_key_pair()
    pub_pem = serialize_public_key(pub_key)
    # Enregistre la clé publique
    blockchain.register_voter(pub_pem)
    # Retourne les clés (dans un vrai système, on les enverrait séparément)
    from crypto_utils import serialize_private_key
    priv_pem = serialize_private_key(priv_key)
    return jsonify({
        'public_key': pub_pem,
        'private_key': priv_pem,
        'message': 'Électeur enregistré. À conserver précieusement la clé privée.'
    }), 201

# Route pour voter
@app.route('/vote', methods=['POST'])
def vote():
    values = request.get_json()
    required = ['public_key', 'candidate', 'timestamp', 'signature']
    if not all(k in values for k in required):
        return jsonify({'error': 'Paramètres manquants'}), 400
    
    success, message = blockchain.new_vote(
        values['public_key'],
        values['candidate'],
        values['timestamp'],
        values['signature']
    )
    return jsonify({'message': message}), 200 if success else 400

# Route pour miner (créer un bloc)
@app.route('/mine', methods=['GET'])
def mine():
    last_block = blockchain.last_block
    last_proof = last_block['proof']
    proof = blockchain.proof_of_work(last_proof)
    previous_hash = blockchain.hash(last_block)
    block = blockchain.new_block(proof, previous_hash)
    return jsonify(block), 200

# Route pour consulter la chaîne
@app.route('/chain', methods=['GET'])
def full_chain():
    return jsonify({'chain': blockchain.chain, 'length': len(blockchain.chain)}), 200

# Route pour obtenir les résultats (dépouillement)
@app.route('/results', methods=['GET'])
def results():
    counts = {}
    for block in blockchain.chain:
        for tx in block['transactions']:
            # Ignorer la transaction de récompense (si vous en mettez une)
            if tx.get('candidate') and tx.get('candidate') != "Block Reward":
                cand = tx['candidate']
                counts[cand] = counts.get(cand, 0) + 1
    return jsonify(counts), 200

@app.route('/voters', methods=['GET'])
def list_voters():
    voters = []
    for block in blockchain.chain:
        for tx in block['transactions']:
            # On ignore la transaction de récompense
            if tx.get('candidate') and tx.get('candidate') != "Block Reward":
                voters.append({
                    'voter_public_key': tx['voter_public_key'][:60] + '...',  # tronqué pour lisibilité
                    'candidate': tx['candidate'],
                    'timestamp': tx['timestamp']
                })
    return jsonify(voters), 200


@app.route('/')
def index():
    return render_template('vote.html')

@app.route('/sign', methods=['POST'])
def create_signature():
    from crypto_utils import sign_vote
    data = request.get_json()
    private_key = data.get('private_key')
    public_key = data.get('public_key')
    candidate = data.get('candidate')
    if not all([private_key, public_key, candidate]):
        return jsonify({'error': 'Missing fields'}), 400
    timestamp = time()
    signature = sign_vote(private_key, public_key, candidate, timestamp)
    return jsonify({'signature': signature, 'timestamp': timestamp}), 200

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)