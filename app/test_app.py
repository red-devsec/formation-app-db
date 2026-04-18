import pytest
import os
from app import app, get_db_connection, init_db

@pytest.fixture
def client():
    """Fixture pour les tests Flask"""
    app.config['TESTING'] = True
    app.config['DEBUG'] = False
    
    # Utiliser une base de test
    os.environ['DB_HOST'] = 'localhost'
    os.environ['POSTGRES_DB'] = 'test_db'
    
    with app.test_client() as client:
        with app.app_context():
            init_db()
        yield client

def test_index_status(client):
    """Test page d'accueil"""
    response = client.get('/')
    assert response.status_code == 200

def test_health_check(client):
    """Test health check"""
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'ok'
    assert 'database' in data

def test_api_formations(client):
    """Test API formations"""
    response = client.get('/api/formations')
    assert response.status_code == 200
    data = response.get_json()
    assert data['success'] == True
    assert 'formations' in data
    assert len(data['formations']) > 0

def test_not_found(client):
    """Test erreur 404"""
    response = client.get('/route-inexistante')
    assert response.status_code == 404

def test_formations_data_structure(client):
    """Test structure des données"""
    response = client.get('/api/formations')
    data = response.get_json()
    formation = data['formations'][0]
    
    # Vérifier les champs requis
    assert 'id' in formation
    assert 'titre' in formation
    assert 'description' in formation
    assert 'duree' in formation
    assert 'niveau' in formation

def test_db_connection():
    """Test connexion BDD"""
    try:
        conn = get_db_connection()
        assert conn is not None
        conn.close()
    except Exception as e:
        pytest.fail(f"Connexion BDD échouée: {e}")