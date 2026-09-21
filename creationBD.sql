CREATE TABLE GROUPE (
    id_groupe INT PRIMARY KEY,
    nom_groupe VARCHAR(50) NOT NULL,
    description_groupe VARCHAR(1000),
    photos_groupe VARCHAR(1000),
    lien_reseaux_grp VARCHAR(1000),
    lien_videos_grp VARCHAR(1000),
    date_heure_arrive_grp DATETIME,
    date_heure_depart_grp DATETIME,
    temps_montage TIME,
    temps_demontage TIME
);

CREATE TABLE MEMBRE (
    id_membre INT PRIMARY KEY,
    id_groupe INT,
    nom_membre VARCHAR(50) NOT NULL,
    prenom_membre VARCHAR(50) NOT NULL,
    instrument_membre VARCHAR(50) NOT NULL,
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe)
);

CREATE TABLE STYLE_MUSICAL (
    id_musicale INT PRIMARY KEY,
    nom_style VARCHAR(50) NOT NULL,
    id_style_parent INT,
    FOREIGN KEY (id_style_parent) REFERENCES STYLE_MUSICAL(id_musicale)
);

CREATE TABLE AVOIR_TYPE (
    id_groupe INT,
    id_musicale INT,
    PRIMARY KEY (id_groupe, id_musicale),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe),
    FOREIGN KEY (id_musicale) REFERENCES STYLE_MUSICAL(id_musicale)
);

CREATE TABLE HEBERGEMENT (
    id_hebergement INT PRIMARY KEY,
    nom_hebergement VARCHAR(100) NOT NULL,
    capacite_max INT NOT NULL
);

CREATE TABLE HABITER (
    id_hebergement INT,
    id_groupe INT,
    date_hab DATE,
    nb_places_occu INT,
    PRIMARY KEY (id_hebergement, id_groupe, date_hab),
    FOREIGN KEY (id_hebergement) REFERENCES HEBERGEMENT(id_hebergement),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe)
);

CREATE TABLE SPECTATEUR (
    id_spectateur INT PRIMARY KEY,
    nom_spectateur VARCHAR(50) NOT NULL,
    prenom_spectateur VARCHAR(50) NOT NULL,
    email_spectateur VARCHAR(100) NOT NULL
);

CREATE TABLE ENREGISTRER (
    id_spectateur INT,
    id_groupe INT,
    PRIMARY KEY (id_spectateur, id_groupe),
    FOREIGN KEY (id_spectateur) REFERENCES SPECTATEUR(id_spectateur),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe)
);

CREATE TABLE LIEU (
    id_lieu INT PRIMARY KEY,
    nom_lieu VARCHAR(100) NOT NULL,
    jauge_max INT NOT NULL
);

CREATE TABLE EVENEMENT (
    id_evenement INT PRIMARY KEY,
    id_lieu INT,
    nom_evenement VARCHAR(100) NOT NULL,
    date_debut_evenement DATETIME,
    duree INT,
    est_gratuit BOOLEAN,
    necessite_preinscription BOOLEAN,
    est_public BOOLEAN,
    FOREIGN KEY (id_lieu) REFERENCES LIEU(id_lieu)
);

CREATE TABLE SE_PRODUIRE (
    id_evenement INT,
    id_groupe INT,
    PRIMARY KEY (id_evenement, id_groupe),
    FOREIGN KEY (id_evenement) REFERENCES EVENEMENT(id_evenement),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe)
);

CREATE TABLE FESTIVAL (
    id_festival INT PRIMARY KEY,
    nom_festival VARCHAR(100) NOT NULL,
    date_debut_festival DATE,
    date_fin_festival DATE
);

CREATE TABLE SE_DEROULER (
    id_festival INT,
    id_evenement INT,
    PRIMARY KEY (id_festival, id_evenement),
    FOREIGN KEY (id_festival) REFERENCES FESTIVAL(id_festival),
    FOREIGN KEY (id_evenement) REFERENCES EVENEMENT(id_evenement)
);

CREATE TABLE BILLET (
    id_billet INT PRIMARY KEY,
    id_festival INT,
    id_spectateur INT,
    type_billet VARCHAR(50) NOT NULL,
    prix DECIMAL NOT NULL,
    FOREIGN KEY (id_festival) REFERENCES FESTIVAL(id_festival),
    FOREIGN KEY (id_spectateur) REFERENCES SPECTATEUR(id_spectateur)
);

CREATE TABLE SE_PREINSCRIRE (
    id_evenement INT,
    id_spectateur INT,
    FOREIGN KEY (id_evenement) REFERENCES EVENEMENT(id_evenement),
    FOREIGN KEY (id_spectateur) REFERENCES SPECTATEUR(id_spectateur)
);