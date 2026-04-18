from flask import Flask, render_template, jsonify
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Chargement configuration
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-me')
app.config['DEBUG'] = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'

def get_db_connection():
    """Établit la connexion à PostgreSQL"""
    try:
        conn = psycopg2.connect(
            host=os.environ.get('DB_HOST', 'db'),
            port=os.environ.get('DB_PORT', 5432),
            database=os.environ.get('POSTGRES_DB', 'formationdb'),
            user=os.environ.get('POSTGRES_USER', 'formationuser'),
            password=os.environ.get('POSTGRES_PASSWORD', 'formationpass')
        )
        return conn
    except Exception as e:
        app.logger.error(f"Erreur connexion BDD: {e}")
        raise

def init_db():
    """Initialise la base de données avec les données par défaut"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Vérifier si la table existe et est vide
        cur.execute("SELECT COUNT(*) FROM formations;")
        count = cur.fetchone()[0]
        
        if count == 0:
            # Insérer les formations par défaut
            formations_default = [
                ("DevOps & CI/CD", "Maîtrisez Docker, Kubernetes, Jenkins et GitHub Actions.", "4 semaines", "Intermédiaire", "⚙️"),
                ("Développement Web Full Stack", "HTML, CSS, JavaScript, React, Node.js et bases de données.", "8 semaines", "Débutant", "🌐"),
                ("Python & Data Science", "Analyse de données, Machine Learning avec Python et Pandas.", "6 semaines", "Intermédiaire", "🐍"),
                ("Cloud Computing (AWS)", "Architecture cloud, EC2, S3, Lambda et bonnes pratiques AWS.", "5 semaines", "Avancé", "☁️"),
                ("Cybersécurité", "Sécurité réseau, tests de pénétration et gestion des vulnérabilités.", "6 semaines", "Avancé", "🔒"),
                ("Intelligence Artificielle", "Deep Learning, NLP, Vision par ordinateur et déploiement de modèles.", "10 semaines", "Avancé", "🤖")
            ]
            
            for formation in formations_default:
                cur.execute("""
                    INSERT INTO formations (titre, description, duree, niveau, icon) 
                    VALUES (%s, %s, %s, %s, %s);
                """, formation)
            conn.commit()
            app.logger.info("Base de données initialisée avec 6 formations")
        
        cur.close()
        conn.close()
    except Exception as e:
        app.logger.error(f"Erreur initialisation BDD: {e}")

@app.route("/")
def index():
    """Page d'accueil avec catalogue"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute('''
            SELECT id, titre, description, duree, niveau, icon 
            FROM formations 
            ORDER BY id;
        ''')
        formations = cur.fetchall()
        cur.close()
        conn.close()
        return render_template("index.html", formations=formations)
    except Exception as e:
        app.logger.error(f"Erreur chargement formations: {e}")
        return render_template("error.html", error="Impossible de charger les formations"), 500

@app.route("/health")
def health():
    """Health check avec vérification BDD"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT 1')
        cur.close()
        conn.close()
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return {
        "status": "ok",
        "message": "Application opérationnelle",
        "database": db_status,
        "version": "1.0.0"
    }, 200

@app.route("/api/formations")
def api_formations():
    """Endpoint JSON pour les formations"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute('SELECT * FROM formations ORDER BY id;')
        formations = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify({
            "success": True,
            "count": len(formations),
            "formations": formations
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Ressource non trouvée"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Erreur interne du serveur"}), 500

if __name__ == "__main__":
    # Initialiser la BDD au démarrage
    with app.app_context():
        init_db()
    app.run(host="0.0.0.0", port=5000, debug=app.config['DEBUG'])