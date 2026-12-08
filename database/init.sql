-- Initialisation de la base de donnees tasksdb (execute au premier demarrage du conteneur MySQL).
CREATE TABLE IF NOT EXISTS tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    done BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Donnees d'exemple
INSERT INTO tasks (title, description, done) VALUES
('Acheter du pain', 'Passer a la boulangerie avant 19h', FALSE),
('Finir le projet DevOps', 'Terminer le TP Docker Compose et pousser sur GitHub', FALSE),
('Reviser pour l''examen', 'Relire les chapitres sur les reseaux et les conteneurs', TRUE);
