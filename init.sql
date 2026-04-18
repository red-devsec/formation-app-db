-- Initialisation de la base de données FormaTech
DROP TABLE IF EXISTS formations CASCADE;

CREATE TABLE formations (
    id SERIAL PRIMARY KEY,
    titre VARCHAR(200) NOT NULL,
    description TEXT,
    duree VARCHAR(50),
    niveau VARCHAR(50),
    icon VARCHAR(10) DEFAULT '📚',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index pour améliorer les performances
CREATE INDEX idx_formations_niveau ON formations(niveau);
CREATE INDEX idx_formations_titre ON formations(titre);

-- Trigger pour mettre à jour updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_formations_updated_at 
    BEFORE UPDATE ON formations 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Insertion des données par défaut
INSERT INTO formations (titre, description, duree, niveau, icon) VALUES
('DevOps & CI/CD', 'Maîtrisez Docker, Kubernetes, Jenkins et GitHub Actions.', '4 semaines', 'Intermédiaire', '⚙️'),
('Développement Web Full Stack', 'HTML, CSS, JavaScript, React, Node.js et bases de données.', '8 semaines', 'Débutant', '🌐'),
('Python & Data Science', 'Analyse de données, Machine Learning avec Python et Pandas.', '6 semaines', 'Intermédiaire', '🐍'),
('Cloud Computing (AWS)', 'Architecture cloud, EC2, S3, Lambda et bonnes pratiques AWS.', '5 semaines', 'Avancé', '☁️'),
('Cybersécurité', 'Sécurité réseau, tests de pénétration et gestion des vulnérabilités.', '6 semaines', 'Avancé', '🔒'),
('Intelligence Artificielle', 'Deep Learning, NLP, Vision par ordinateur et déploiement de modèles.', '10 semaines', 'Avancé', '🤖');