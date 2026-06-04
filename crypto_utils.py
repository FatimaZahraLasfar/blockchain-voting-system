# crypto_utils.py
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
import base64
import time

def clean_pem_key(key_str: str) -> str:
    """
    Convertit une chaîne PEM qui peut contenir des séquences échappées
    (comme '\\n') en un vrai format PEM avec retours à la ligne.
    """
    # Remplacer les '\n' littéraux (deux caractères \) par de vrais retours à la ligne
    key_str = key_str.replace('\\n', '\n')
    # Supprimer d'éventuels guillemets qui entourent la clé
    key_str = key_str.strip('"')
    return key_str

def generate_key_pair():
    """Génère une paire de clés privée/publique RSA."""
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = private_key.public_key()
    return private_key, public_key

def serialize_public_key(public_key):
    """Convertit une clé publique en chaîne PEM (pour stockage/transmission)."""
    return public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode('utf-8')

def serialize_private_key(private_key):
    """Convertit une clé privée en chaîne PEM (à donner à l'électeur)."""
    return private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    ).decode('utf-8')

def deserialize_public_key(pem_string):
    """Reconstruit une clé publique à partir d'une chaîne PEM."""
    pem_string = clean_pem_key(pem_string)
    return serialization.load_pem_public_key(pem_string.encode())

def sign_vote(private_key_pem, voter_public_key_pem, candidate_id, timestamp):
    """Signe un vote avec la clé privée de l'électeur."""
    # Nettoyer la clé privée (convertir les '\n' échappés en vrais retours à la ligne)
    private_key_pem = clean_pem_key(private_key_pem)
    
    private_key = serialization.load_pem_private_key(private_key_pem.encode(), password=None)
    message = f"{voter_public_key_pem}{candidate_id}{timestamp}".encode()
    signature = private_key.sign(
        message,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
        hashes.SHA256()
    )
    return base64.b64encode(signature).decode('utf-8')

def verify_signature(voter_public_key_pem, candidate_id, timestamp, signature_b64):
    """Vérifie la signature d'un vote."""
    public_key = deserialize_public_key(voter_public_key_pem)
    message = f"{voter_public_key_pem}{candidate_id}{timestamp}".encode()
    signature = base64.b64decode(signature_b64)
    try:
        public_key.verify(
            signature,
            message,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
            hashes.SHA256()
        )
        return True
    except Exception:
        return False