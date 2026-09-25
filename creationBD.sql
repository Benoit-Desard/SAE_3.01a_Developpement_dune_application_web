CREATE TABLE GROUPE (
    id_groupe INT PRIMARY KEY,
    nom_groupe VARCHAR(50) NOT NULL,
    email_groupe VARCHAR(100) NOT NULL,
    description_groupe VARCHAR(1000),
    photos_groupe VARCHAR(1000),
    lien_reseaux_grp VARCHAR(1000),
    lien_videos_grp VARCHAR(1000)
);

CREATE TABLE MEMBRE (
    id_membre INT PRIMARY KEY,
    nom_membre VARCHAR(50) NOT NULL,
    prenom_membre VARCHAR(50) NOT NULL,
    instrument_membre VARCHAR(50) NOT NULL
);

CREATE TABLE APPARTENIR (
    id_groupe INT,
    id_membre INT,
    PRIMARY KEY (id_groupe, id_membre),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe),
    FOREIGN KEY (id_membre) REFERENCES MEMBRE(id_membre)
);

CREATE TABLE STYLE_MUSICAL (
    id_style_musical INT PRIMARY KEY,
    nom_style VARCHAR(50) NOT NULL,
    id_style_musical_parent INT,
    FOREIGN KEY (id_style_musical_parent) REFERENCES STYLE_MUSICAL(id_style_musical)
);

CREATE TABLE AVOIR_TYPE (
    id_groupe INT,
    id_style_musical INT,
    PRIMARY KEY (id_groupe, id_style_musical),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe),
    FOREIGN KEY (id_style_musical) REFERENCES STYLE_MUSICAL(id_style_musical)
);

CREATE TABLE HEBERGEMENT (
    id_hebergement INT PRIMARY KEY,
    nom_hebergement VARCHAR(100) NOT NULL,
    capacite_max INT NOT NULL
);

CREATE TABLE HABITER (
    id_hebergement INT,
    id_groupe INT,
    date_hab DATE NOT NULL,
    nb_places_occu INT CHECK (nb_places_occu >= 0),
    PRIMARY KEY (id_hebergement, id_groupe),
    FOREIGN KEY (id_hebergement) REFERENCES HEBERGEMENT(id_hebergement),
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
    date_debut_evenement DATE NOT NULL,
    duree TIME NOT NULL,
    est_gratuit BOOLEAN NOT NULL,
    necessite_preinscription BOOLEAN NOT NULL,
    est_public BOOLEAN NOT NULL,
    FOREIGN KEY (id_lieu) REFERENCES LIEU(id_lieu)
);

CREATE TABLE SE_PRODUIRE (
    id_evenement INT,
    id_groupe INT,
    temps_montage TIME,
    temps_demontage TIME,
    PRIMARY KEY (id_evenement, id_groupe),
    FOREIGN KEY (id_evenement) REFERENCES EVENEMENT(id_evenement),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe)
);

CREATE TABLE FESTIVAL (
    id_festival INT PRIMARY KEY,
    nom_festival VARCHAR(100) NOT NULL,
    date_debut_festival DATETIME NOT NULL,
    date_fin_festival DATETIME NOT NULL
);

CREATE TABLE SE_DEROULER(
    id_festival INT,
    id_evenement INT,
    PRIMARY KEY (id_festival, id_evenement),
    FOREIGN KEY (id_festival) REFERENCES FESTIVAL(id_festival),
    FOREIGN KEY (id_evenement) REFERENCES EVENEMENT(id_evenement)
);

CREATE TABLE PARTICIPER(
    id_groupe INT,
    id_festival INT,
    date_heure_arrive_grp DATETIME NOT NULL,
    date_heure_depart_grp DATETIME NOT NULL,
    PRIMARY KEY (id_groupe, id_festival),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe),
    FOREIGN KEY (id_festival) REFERENCES FESTIVAL(id_festival)
);

CREATE TABLE UTILISATEUR(
    id_utilisateur INT PRIMARY KEY,
    nom_utilisateur VARCHAR(100) NOT NULL,
    prenom_utilisateur VARCHAR(100) NOT NULL,
    email_utilisateur VARCHAR(100) NOT NULL
);

CREATE TABLE BILLET(
    id_billet INT PRIMARY KEY,
    id_festival INT,
    id_utilisateur INT,
    nom_acheteur VARCHAR(100) NOT NULL,
    prenom_acheteur VARCHAR(100) NOT NULL,
    email_acheteur VARCHAR(100) NOT NULL,
    type_billet VARCHAR(50) NOT NULL,
    prix Float,
    FOREIGN KEY (id_festival) REFERENCES FESTIVAL(id_festival),
    FOREIGN KEY (id_utilisateur) REFERENCES UTILISATEUR(id_utilisateur)
);

CREATE TABLE DATE_BILLET(
    id_date_validite INT PRIMARY KEY,
    date_deb DATE NOT NULL,
    date_fin DATE NOT NULL
);

CREATE TABLE GERANT_GROUPE(
    id_gerant int PRIMARY KEY,
    mdp_gerant_g VARCHAR(100) NOT NULL,
    FOREIGN KEY (id_gerant) REFERENCES UTILISATEUR(id_utilisateur)
);

CREATE TABLE SPECTATEUR(
    id_spectateur int,
    mdp_spectateur VARCHAR(100) NOT NULL,
    FOREIGN KEY (id_spectateur) REFERENCES UTILISATEUR(id_utilisateur)
);


CREATE TABLE ORGANISATEUR(
    id_organisateur int PRIMARY KEY,
    mdp_organisateur VARCHAR(100) NOT NULL,
    FOREIGN KEY (id_organisateur) REFERENCES UTILISATEUR(id_utilisateur)
);

DELIMITER |

CREATE TRIGGER verifier_capacite_habiter_insert
BEFORE INSERT ON HABITER
FOR EACH ROW
BEGIN
    DECLARE capacite INT;

    SELECT capacite_max INTO capacite
    FROM HEBERGEMENT
    WHERE id_hebergement = NEW.id_hebergement;

    IF NEW.nb_places_occu IS NOT NULL AND NEW.nb_places_occu > capacite THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le nombre de places occupees depasse la capacite de l'hebergement";
    END IF;
END |

CREATE TRIGGER verifier_capacite_habiter_update
BEFORE UPDATE ON HABITER
FOR EACH ROW
BEGIN
    DECLARE capacite INT;

    SELECT capacite_max INTO capacite
    FROM HEBERGEMENT
    WHERE id_hebergement = NEW.id_hebergement;

    IF NEW.nb_places_occu IS NOT NULL AND NEW.nb_places_occu > capacite THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le nombre de places occupees depasse la capacite de l'hebergement";
    END IF;
END |

CREATE TRIGGER verifier_nom_acheteur
BEFORE INSERT ON BILLET
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT * FROM SPECTATEUR s
        JOIN UTILISATEUR u ON u.id_utilisateur = s.id_spectateur
        WHERE u.nom_utilisateur = NEW.nom_acheteur
        AND u.prenom_utilisateur = NEW.prenom_acheteur
        AND u.email_utilisateur = NEW.email_acheteur
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "L'acheteur possede deja un compte";
    END IF;
END |

DELIMITER ;