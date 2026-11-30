-- Database schema and initial dataset (generated with AI assistance)

DROP TABLE IF EXISTS user_sites;
DROP TABLE IF EXISTS quiz_scores;
DROP TABLE IF EXISTS sites;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    hash TEXT NOT NULL
);

CREATE TABLE sites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    era TEXT NOT NULL,
    municipality TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    description TEXT NOT NULL,
    image_url TEXT,
    created_by INTEGER,
    FOREIGN KEY (created_by) REFERENCES users(id)
);

CREATE TABLE user_sites (
    user_id INTEGER NOT NULL,
    site_id INTEGER NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('wishlist', 'visited')),
    notes TEXT,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, site_id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (site_id) REFERENCES sites(id)
);

CREATE TABLE quiz_scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    score INTEGER NOT NULL,
    total_questions INTEGER NOT NULL,
    played_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_sites_category ON sites(category);
CREATE INDEX idx_sites_era ON sites(era);
CREATE INDEX idx_user_sites_user ON user_sites(user_id);

-- Siti iniziali
INSERT INTO sites (name, category, era, municipality, latitude, longitude, description, image_url) VALUES
('Su Nuraxi di Barumini', 'Nuraghe', 'Età del Bronzo', 'Barumini', 39.7058, 8.9906, 'Il più celebre complesso nuragico della Sardegna, patrimonio UNESCO dal 1997, composto da un mastio centrale e un bastione quadrilobato circondato da un vasto villaggio.', 'https://upload.wikimedia.org/wikipedia/commons/thumb/5/53/Su_Nuraxi_di_Barumini_02.jpg/800px-Su_Nuraxi_di_Barumini_02.jpg'),
('Pozzo Sacro di Santa Cristina', 'Pozzo Sacro', 'Età del Bronzo', 'Paulilatino', 40.0611, 8.7294, 'Capolavoro dell''architettura idraulica nuragica costruito con blocchi di basalto perfettamente levigati e allineato astronomicamente con i moti lunari.', 'https://upload.wikimedia.org/wikipedia/commons/thumb/e/e4/Pozzo_sacro_di_Santa_Cristina_01.jpg/800px-Pozzo_sacro_di_Santa_Cristina_01.jpg'),
('Area Archeologica di Tharros', 'Città Antica', 'Epoca Fenicio-Punica e Romana', 'Cabras', 39.8736, 8.4408, 'Antica città costiera sulla penisola del Sinis fondata dai Fenici nell''VIII secolo a.C. e divenuta importante centro romano con terme, acquedotto e tempio.', 'https://upload.wikimedia.org/wikipedia/commons/thumb/2/23/Tharros_colonne.jpg/800px-Tharros_colonne.jpg'),
('Necropoli di Mont''e Prama', 'Necropoli', 'Età del Ferro', 'Cabras', 39.9619, 8.4494, 'Sito celebre per il ritrovamento delle monumentali statue nuragiche in arenaria raffiguranti pugilatori, arcieri e guerrieri.', 'https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Giganti_di_Mont%27e_Prama_-_Museo_Archeologico_Nazionale_di_Cagliari.jpg/800px-Giganti_di_Mont%27e_Prama_-_Museo_Archeologico_Nazionale_di_Cagliari.jpg'),
('Area Archeologica di Nora', 'Città Antica', 'Epoca Fenicio-Punica e Romana', 'Pula', 38.9847, 9.0161, 'Considerata la prima città fenicia della Sardegna, conserva un teatro romano affacciato sul mare, mosaici pavimentali e complessi termali.', 'https://upload.wikimedia.org/wikipedia/commons/thumb/a/a2/Nora_teatro_romano.jpg/800px-Nora_teatro_romano.jpg'),
('Necropoli di Anghelu Ruju', 'Domus de Janas', 'Neolitico', 'Alghero', 40.6322, 8.3272, 'La più estesa necropoli ipogeica della Sardegna settentrionale, composta da 38 tombe scavate nell''arenaria con incisioni taurine.', 'https://upload.wikimedia.org/wikipedia/commons/thumb/7/7c/Anghelu_Ruju_01.jpg/800px-Anghelu_Ruju_01.jpg'),
('Nuraghe Santu Antine', 'Nuraghe', 'Età del Bronzo', 'Torralba', 40.4864, 8.7697, 'Noto come la "Reggia Nuragica", presenta una torre centrale originariamente alta oltre 24 metri e lunghi corridoi interni.', 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/1d/Nuraghe_Santu_Antine_01.jpg/800px-Nuraghe_Santu_Antine_01.jpg'),
('Tomba dei Giganti di Coddu Vecchiu', 'Tomba dei Giganti', 'Età del Bronzo', 'Arzachena', 41.0503, 9.3558, 'Monumento funerario gallurese caratterizzato da una stele centrale granitica alta oltre 4 metri.', 'https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Coddu_Vecchiu.jpg/800px-Coddu_Vecchiu.jpg'),
('Altare Monte d''Accoddi', 'Santuario', 'Neolitico', 'Sassari', 40.7903, 8.4489, 'Unico monumento megalitico a terrazza troncopiramidale nel Mediterraneo occidentale, simile alle ziqqurat mesopotamiche.', 'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3c/Monte_d%27Accoddi_01.jpg/800px-Monte_d%27Accoddi_01.jpg'),
('Nuraghe Losa', 'Nuraghe', 'Età del Bronzo', 'Abbasanta', 40.1169, 8.7903, 'Imponente nuraghe trilobato in basalto circondato da un ampio antemurale turrito.', 'https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/Nuraghe_Losa_01.jpg/800px-Nuraghe_Losa_01.jpg'),
('Tempio di Antas', 'Tempio', 'Epoca Fenicio-Punica e Romana', 'Fluminimaggiore', 39.4239, 8.4981, 'Santuario romano costruito sopra un precedente luogo di culto cartaginese dedicato al dio Sid Addir.', 'https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Tempio_di_Antas_01.jpg/800px-Tempio_di_Antas_01.jpg'),
('Anfiteatro Romano di Cagliari', 'Città Antica', 'Epoca Romana', 'Cagliari', 39.2241, 9.1131, 'Edificio per spettacoli del II secolo d.C. scavato direttamente nella roccia calcarea del colle di Buoncammino.', 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/07/Anfiteatro_romano_Cagliari.jpg/800px-Anfiteatro_romano_Cagliari.jpg');
