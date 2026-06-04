# Blockchain-based Electronic Voting System

A decentralized voting system built from scratch with Python, Flask, and RSA cryptography.  
Voters are identified by a public key, sign their vote with a private key, and votes are stored in an immutable blockchain.  
The system provides a web interface for voters and an API for administrators.

## Features

- **Blockchain** with Proof of Work (PoW)
- **Asymmetric cryptography** (RSA 2048) for vote signing and verification
- **No double voting** – each public key can only vote once
- **Web interface** – easy vote submission and results consultation
- **Transparent** – anyone can view the full chain and results
- **Flask REST API** for integration

## Requirements

- Python 3.8+
- See `requirements.txt`

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/FatimaZahraLasfar/blockchain-voting-system
   cd blockchani-voting-system
   
2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate   # on Linux/Mac
   venv\Scripts\activate      # on Windows

3. Install dependencies:
   ```bash
    pip install -r requirements.txt
   
## Usage

1. Start the server :
   ```bash
   python blockchain.py
  The Flask server will run at **http://127.0.0.1:5000**

2. Register a voter (generate key pair) :
   ```bash
   python enregistrer_electeur.py
   
This creates **public_key.pem** and **private_key.pem** in the current folder.

3.  Vote via the web interface :
   - Open **http://127.0.0.1:5000**
   - Copy/paste the content of **public_key.pem** and **private_key.pem** into the corresponding fields
   - Choose a candidate (Alice, Bob, Charlie)
   - Click "Voter"

4. Mine the block (finalize votes) :
   ```bash
   curl http://127.0.0.1:5000/mine

5. Check results :
   - Click "Actualiser les résultats" on the web interface, or call:
   ```bash
   curl http://127.0.0.1:5000/results

## Project structure
   ```bash
   vote-blockchain/
  ├── blockchain.py          # Core blockchain, API routes
  ├── crypto_utils.py        # RSA key generation, signing, verification
  ├── enregistrer_electeur.py # Script to register a voter (generate keys)
  ├── templates/
  │   └── vote.html          # Web interface
  ├── requirements.txt       # Python dependencies
  └── README.md 
  ```

## API Endpoints

| Method | Endpoint | Description |
|----------|-------------------------|---------------------------------------------|
| POST | `/admin/register_voter` | Generate an RSA key pair and register a new voter. |
| POST | `/sign` | Sign a vote using the voter's private key and return the digital signature with a timestamp. |
| POST | `/vote` | Submit a signed vote to the blockchain network. |
| GET | `/mine` | Mine a new block using the Proof of Work consensus mechanism. |
| GET | `/chain` | Retrieve the complete blockchain. |
| GET | `/results` | Get the current vote counts for each candidate. |
| GET | `/voters` | List all registered voters (public keys are truncated for readability). |
| GET | `/` | Access the web interface of the application. |

---

### Example API Workflow

1. Register a voter using `/admin/register_voter`.
2. Sign a vote using `/sign`.
3. Submit the signed vote using `/vote`.
4. Mine a block using `/mine`.
5. Check election results using `/results`.
6. Inspect the blockchain using `/chain`.

### Security notes

1. Private keys are never transmitted to the server (signing is done via the `/sign` route only for demonstration, but in production the client should sign locally).
2. The voter's public key is stored in the blockchain; no personal information is recorded.
3. Double voting is prevented by checking the chain for existing votes from the same public key.

###  Limitations (academic project)

1. Single node – not a distributed network (could be extended with peer‑to‑peer).
2. Simple Proof of Work (**0000** difficulty).
3. Votes are in plain text (candidate name not encrypted).
4. No true anonymity – public key persists.

###  License
This project is for academic purposes only.

###  Author
**Fatima Zahra LASFAR**
