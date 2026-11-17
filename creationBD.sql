CREATE OR REPLACE TABLE GROUPE (
    id_groupe INT PRIMARY KEY,
    nom_groupe VARCHAR(50) NOT NULL,
    email_groupe VARCHAR(100) NOT NULL,
    description_groupe VARCHAR(1000),
    photos_groupe VARCHAR(1000),
    lien_reseaux_grp VARCHAR(1000),
    lien_videos_grp VARCHAR(1000)
);

CREATE OR REPLACE TABLE MEMBRE (
    id_membre INT PRIMARY KEY,
    nom_membre VARCHAR(50) NOT NULL,
    prenom_membre VARCHAR(50) NOT NULL,
    instrument_membre VARCHAR(50) NOT NULL
);

CREATE OR REPLACE TABLE APPARTENIR (
    id_groupe INT,
    id_membre INT,
    PRIMARY KEY (id_groupe, id_membre),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe),
    FOREIGN KEY (id_membre) REFERENCES MEMBRE(id_membre)
);

CREATE OR REPLACE TABLE STYLE_MUSICAL (
    id_style_musical INT PRIMARY KEY,
    nom_style VARCHAR(50) NOT NULL,
    id_style_musical_parent INT,
    FOREIGN KEY (id_style_musical_parent) REFERENCES STYLE_MUSICAL(id_style_musical)
);

CREATE OR REPLACE TABLE AVOIR_TYPE (
    id_groupe INT,
    id_style_musical INT,
    PRIMARY KEY (id_groupe, id_style_musical),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe),
    FOREIGN KEY (id_style_musical) REFERENCES STYLE_MUSICAL(id_style_musical)
);

CREATE OR REPLACE TABLE HEBERGEMENT (
    id_hebergement INT PRIMARY KEY,
    nom_hebergement VARCHAR(100) NOT NULL,
    capacite_max INT NOT NULL check (capacite_max > 0)
);

CREATE OR REPLACE TABLE HABITER (
    id_hebergement INT,
    id_groupe INT,
    date_hab DATETIME NOT NULL,
    nb_places_occu INT CHECK (nb_places_occu >= 0),
    PRIMARY KEY (id_hebergement, id_groupe, date_hab),
    FOREIGN KEY (id_hebergement) REFERENCES HEBERGEMENT(id_hebergement),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe)
);

CREATE OR REPLACE TABLE LIEU (
    id_lieu INT PRIMARY KEY,
    nom_lieu VARCHAR(100) NOT NULL,
    jauge_max INT NOT NULL check (jauge_max > 0)
);

CREATE OR REPLACE TABLE EVENEMENT (
    id_evenement INT PRIMARY KEY,
    id_lieu INT,
    nom_evenement VARCHAR(100) NOT NULL,
    date_debut_evenement DATETIME NOT NULL,
    duree TIME NOT NULL check (duree >= '00:00:00'),
    est_gratuit BOOLEAN NOT NULL,
    necessite_preinscription BOOLEAN NOT NULL,
    est_public BOOLEAN NOT NULL,
    FOREIGN KEY (id_lieu) REFERENCES LIEU(id_lieu)
);

CREATE OR REPLACE TABLE SE_PRODUIRE (
    id_evenement INT,
    id_groupe INT,
    temps_montage TIME check (temps_montage >= '00:00:00'),
    temps_demontage TIME check (temps_demontage >= '00:00:00'),
    PRIMARY KEY (id_evenement, id_groupe),
    FOREIGN KEY (id_evenement) REFERENCES EVENEMENT(id_evenement),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe)
);

CREATE OR REPLACE TABLE FESTIVAL (
    id_festival INT PRIMARY KEY,
    nom_festival VARCHAR(100) NOT NULL,
    date_debut_festival DATETIME NOT NULL check (date_debut_festival < date_fin_festival),
    date_fin_festival DATETIME NOT NULL,
    nb_billet_max INT NOT NULL check (nb_billet_max > 0)
);

CREATE OR REPLACE TABLE SE_DEROULER(
    id_festival INT,
    id_evenement INT,
    PRIMARY KEY (id_festival, id_evenement),
    FOREIGN KEY (id_festival) REFERENCES FESTIVAL(id_festival),
    FOREIGN KEY (id_evenement) REFERENCES EVENEMENT(id_evenement)
);

CREATE OR REPLACE TABLE PARTICIPER(
    id_groupe INT,
    id_festival INT,
    date_heure_arrive_grp DATETIME NOT NULL,
    date_heure_depart_grp DATETIME NOT NULL,
    PRIMARY KEY (id_groupe, id_festival),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe),
    FOREIGN KEY (id_festival) REFERENCES FESTIVAL(id_festival)
);

CREATE OR REPLACE TABLE UTILISATEUR(
    id_utilisateur INT,
    nom_utilisateur VARCHAR(100) NOT NULL,
    prenom_utilisateur VARCHAR(100) NOT NULL,
    email_utilisateur VARCHAR(100),
    PRIMARY KEY (id_utilisateur),
    UNIQUE (email_utilisateur)
);

CREATE OR REPLACE TABLE DATE_BILLET(
    id_date_validite INT PRIMARY KEY,
    date_deb DATE NOT NULL,
    date_fin DATE NOT NULL,
    CHECK (date_deb <= date_fin)
);

CREATE OR REPLACE TABLE BILLET(
    id_billet INT PRIMARY KEY,
    id_festival INT not null,
    id_utilisateur INT,
    nom_acheteur VARCHAR(100) NOT NULL,
    prenom_acheteur VARCHAR(100) NOT NULL,
    email_acheteur VARCHAR(100) NOT NULL,
    type_billet VARCHAR(50) NOT NULL,
    prix Float Check (prix >= 0),
    id_date_validite INT,
    FOREIGN KEY (id_festival) REFERENCES FESTIVAL(id_festival),
    FOREIGN KEY (id_utilisateur) REFERENCES UTILISATEUR(id_utilisateur),
    FOREIGN KEY (id_date_validite) REFERENCES DATE_BILLET(id_date_validite)
);

CREATE OR REPLACE TABLE GERANT_GROUPE(
    id_gerant int PRIMARY KEY,
    mdp_gerant_g VARCHAR(100) NOT NULL,
    FOREIGN KEY (id_gerant) REFERENCES UTILISATEUR(id_utilisateur)
);

CREATE OR REPLACE TABLE SPECTATEUR(
    id_spectateur int PRIMARY KEY,
    mdp_spectateur VARCHAR(100) NOT NULL,
    FOREIGN KEY (id_spectateur) REFERENCES UTILISATEUR(id_utilisateur)
);

CREATE OR REPLACE TABLE ORGANISATEUR(
    id_organisateur int PRIMARY KEY,
    mdp_organisateur VARCHAR(100) NOT NULL,
    FOREIGN KEY (id_organisateur) REFERENCES UTILISATEUR(id_utilisateur)
);

CREATE OR REPLACE TABLE ENREGISTRER(
    id_groupe INT,
    id_spectateur INT,
    PRIMARY KEY (id_groupe, id_spectateur),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe),
    FOREIGN KEY (id_spectateur) REFERENCES SPECTATEUR(id_spectateur)
);

CREATE OR REPLACE TABLE SE_PREINSCRIRE(
    id_evenement INT,
    id_spectateur INT,
    PRIMARY KEY (id_evenement, id_spectateur),
    FOREIGN KEY (id_evenement) REFERENCES EVENEMENT(id_evenement),
    FOREIGN KEY (id_spectateur) REFERENCES SPECTATEUR(id_spectateur)
);

CREATE OR REPLACE TABLE GERER (
    id_groupe INT,
    id_gerant INT,
    PRIMARY KEY (id_groupe, id_gerant),
    FOREIGN KEY (id_groupe) REFERENCES GROUPE(id_groupe),
    FOREIGN KEY (id_gerant) REFERENCES GERANT_GROUPE(id_gerant)
);
 
CREATE OR REPLACE TABLE ORGANISER (
    id_organisateur INT,
    id_festival INT,
    PRIMARY KEY (id_organisateur, id_festival),
    FOREIGN KEY (id_organisateur) REFERENCES ORGANISATEUR(id_organisateur),
    FOREIGN KEY (id_festival) REFERENCES FESTIVAL(id_festival)
);

DELIMITER |

CREATE OR REPLACE TRIGGER verifier_capacite_habiter_insert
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

CREATE OR REPLACE TRIGGER verifier_capacite_habiter_update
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


CREATE OR REPLACE TRIGGER verifier_nom_acheteur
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

CREATE OR REPLACE TRIGGER verifier_nom_acheteur_update
BEFORE UPDATE ON BILLET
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

CREATE OR REPLACE TRIGGER verifier_insert_se_derouler
BEFORE INSERT ON SE_DEROULER
FOR EACH ROW
BEGIN
    IF (SELECT date_debut_evenement FROM EVENEMENT
        WHERE id_evenement = NEW.id_evenement) < (SELECT date_debut_festival FROM FESTIVAL
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un evenement ne peut pas commencer avant le debut du festival auquel il appartient";
    END IF;
    IF ADDTIME((SELECT date_debut_evenement FROM EVENEMENT
        WHERE id_evenement = NEW.id_evenement), (SELECT duree FROM EVENEMENT
        WHERE id_evenement = NEW.id_evenement)) > (SELECT date_fin_festival FROM FESTIVAL
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un evenement ne peut pas se terminer apres la fin du festival auquel il appartient";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_update_se_derouler
BEFORE UPDATE ON SE_DEROULER
FOR EACH ROW
BEGIN
    IF (SELECT date_debut_evenement FROM EVENEMENT
        WHERE id_evenement = NEW.id_evenement) < (SELECT date_debut_festival FROM FESTIVAL
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un evenement ne peut pas commencer avant le debut du festival auquel il appartient";
    END IF;
    IF ADDTIME((SELECT date_debut_evenement FROM EVENEMENT
        WHERE id_evenement = NEW.id_evenement), (SELECT duree FROM EVENEMENT
        WHERE id_evenement = NEW.id_evenement)) > (SELECT date_fin_festival FROM FESTIVAL
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un evenement ne peut pas se terminer apres la fin du festival auquel il appartient";
    END IF;
END |


CREATE OR REPLACE TRIGGER verifier_taux_preinscription
BEFORE INSERT ON SE_PREINSCRIRE
FOR EACH ROW
BEGIN
    DECLARE taux_preinscription FLOAT;

    SELECT COUNT(*) / (SELECT jauge_max FROM LIEU l
    JOIN EVENEMENT e ON l.id_lieu = e.id_lieu
    WHERE e.id_evenement = NEW.id_evenement) INTO taux_preinscription
    FROM SE_PREINSCRIRE sp
    WHERE sp.id_evenement = NEW.id_evenement;

    IF taux_preinscription >= 1 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le nombre maximum de preinscriptions a été atteint pour cet evenement";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_pas_joueur_2_evenement
BEFORE INSERT ON SE_PRODUIRE
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT * FROM SE_PRODUIRE sp
        JOIN EVENEMENT e1 ON sp.id_evenement = e1.id_evenement
        JOIN EVENEMENT e2 ON e2.id_evenement = NEW.id_evenement
        WHERE sp.id_groupe = NEW.id_groupe
        AND sp.id_evenement != NEW.id_evenement
        AND e1.date_debut_evenement < ADDTIME(e2.date_debut_evenement, e2.duree)
        AND e2.date_debut_evenement < ADDTIME(e1.date_debut_evenement, e1.duree)
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un groupe ne peut pas se produire dans deux evenements en meme temps";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_pas_joueur_2_evenement_update
BEFORE UPDATE ON SE_PRODUIRE
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT * FROM SE_PRODUIRE sp
        JOIN EVENEMENT e1 ON sp.id_evenement = e1.id_evenement
        JOIN EVENEMENT e2 ON e2.id_evenement = NEW.id_evenement
        WHERE sp.id_groupe = NEW.id_groupe
        AND sp.id_evenement != NEW.id_evenement
        AND e1.date_debut_evenement < ADDTIME(e2.date_debut_evenement, e2.duree)
        AND e2.date_debut_evenement < ADDTIME(e1.date_debut_evenement, e1.duree)
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un groupe ne peut pas se produire dans deux evenements en meme temps";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_temps_montage_demontage
BEFORE INSERT ON SE_PRODUIRE
FOR EACH ROW
BEGIN
    IF ADDTIME(NEW.temps_montage, NEW.temps_demontage) > (SELECT duree FROM EVENEMENT e
        WHERE e.id_evenement = NEW.id_evenement) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le temps de montage et de demontage ne peut pas depasser la duree de l'evenement";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_temps_montage_demontage_update
BEFORE UPDATE ON SE_PRODUIRE
FOR EACH ROW
BEGIN
    IF ADDTIME(NEW.temps_montage, NEW.temps_demontage) > (SELECT duree FROM EVENEMENT e
        WHERE e.id_evenement = NEW.id_evenement) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le temps de montage et de demontage ne peut pas depasser la duree de l'evenement";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_heure_arrvie_depart_participer
BEFORE INSERT ON PARTICIPER
FOR EACH ROW
BEGIN
    IF NEW.date_heure_arrive_grp >= NEW.date_heure_depart_grp THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "La date et l'heure d'arrivee du groupe doivent etre anterieures a la date et l'heure de depart";
    END IF;
    IF NEW.date_heure_arrive_grp < (SELECT date_debut_festival FROM FESTIVAL
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "La date et l'heure d'arrivee du groupe doivent etre durant le festival et non avant son début";
    END IF;
    IF NEW.date_heure_depart_grp > (SELECT date_fin_festival FROM FESTIVAL
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "La date et l'heure de depart du groupe doivent etre durant le festival et non apres sa fin";
    END IF;
    IF EXISTS (
        SELECT * FROM PARTICIPER p1
        JOIN PARTICIPER p2 ON p1.id_groupe = p2.id_groupe
        WHERE p1.id_groupe = NEW.id_groupe AND p1.id_festival != NEW.id_festival
        AND ((NEW.date_heure_arrive_grp BETWEEN p1.date_heure_arrive_grp AND p1.date_heure_depart_grp)
        OR (NEW.date_heure_depart_grp BETWEEN p1.date_heure_arrive_grp AND p1.date_heure_depart_grp))
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un groupe ne peut pas participer a deux festivals en meme temps";
    END IF;
    IF NEW.date_heure_depart_grp > (SELECT MAX(ADDTIME(date_debut_evenement, duree)) FROM EVENEMENT e
        JOIN SE_DEROULER sd ON e.id_evenement = sd.id_evenement
        WHERE sd.id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "La date et l'heure de depart du groupe doivent etre durant le festival et apres la fin de tous les evenements auquels il participe";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_dispo_lieu_evenement
BEFORE INSERT ON EVENEMENT
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT * FROM EVENEMENT e
        WHERE e.id_lieu = NEW.id_lieu
        AND NEW.date_debut_evenement < ADDTIME(e.date_debut_evenement, e.duree)
        AND e.date_debut_evenement < ADDTIME(NEW.date_debut_evenement, NEW.duree)
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le lieu est deja occupe par un autre evenement a cette date et heure";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_dispo_lieu_evenement_update
BEFORE UPDATE ON EVENEMENT
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT * FROM EVENEMENT e
        WHERE e.id_evenement != NEW.id_evenement
        AND e.id_lieu = NEW.id_lieu
        AND NEW.date_debut_evenement < ADDTIME(e.date_debut_evenement, e.duree)
        AND e.date_debut_evenement < ADDTIME(NEW.date_debut_evenement, NEW.duree)
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le lieu est deja occupe par un autre evenement a cette date et heure";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_periode_achat_billet
BEFORE INSERT ON BILLET
FOR EACH ROW
BEGIN
    IF CURRENT_DATE > (SELECT date_fin_festival FROM FESTIVAL
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "L'achat du billet ne peut pas se faire apres la fin du festival";
    END IF;
    IF NEW.id_date_validite IS NOT NULL AND (SELECT date_fin FROM DATE_BILLET
        WHERE id_date_validite = NEW.id_date_validite) > (SELECT date_fin_festival FROM FESTIVAL
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "La date de fin de validite du billet ne peut pas depasser la fin du festival";
    END IF;
END |

CREATE OR REPLACE FUNCTION calculer_dateheure_fin_event(date_debut_evenement_param DATETIME, duree_param TIME)
RETURNS DATETIME
BEGIN
    DECLARE dateheure_fin DATETIME;
    SET dateheure_fin = ADDTIME(date_debut_evenement_param, duree_param);
    RETURN dateheure_fin;
END |

CREATE OR REPLACE FUNCTION calculer_nb_places_restantes_hab(id_hebergement_param INT, date_hab_param DATETIME)
RETURNS INT
BEGIN
    DECLARE nb_places_occu INT;
    SET nb_places_occu = (SELECT SUM(nb_places_occu) FROM HABITER h
    WHERE h.id_hebergement = id_hebergement_param AND h.date_hab = date_hab_param);
    RETURN (SELECT capacite_max FROM HEBERGEMENT h
    WHERE h.id_hebergement = id_hebergement_param) - nb_places_occu;
END |

CREATE OR REPLACE FUNCTION calculer_nb_places_restantes_lieu(id_lieu_param INT, date_debut_evenement_param DATETIME)
RETURNS INT
BEGIN
    DECLARE nb_places_occu INT;
    SET nb_places_occu = (SELECT COUNT(*) FROM SE_PRODUIRE sp
    JOIN EVENEMENT e ON sp.id_evenement = e.id_evenement
    WHERE e.id_lieu = id_lieu_param AND date_debut_evenement_param BETWEEN e.date_debut_evenement AND ADDTIME(e.date_debut_evenement, e.duree));
    RETURN (SELECT jauge_max FROM LIEU l
    WHERE l.id_lieu = id_lieu_param) - nb_places_occu;
END |

CREATE OR REPLACE PROCEDURE recuperer_groupes_similaires(IN id_groupe_param INT)
BEGIN
    SELECT DISTINCT g.id_groupe, g.nom_groupe, g.photos_groupe
    FROM AVOIR_TYPE style_groupe_actuel
    JOIN AVOIR_TYPE styles_similaires ON style_groupe_actuel.id_style_musical = styles_similaires.id_style_musical
    JOIN GROUPE g ON styles_similaires.id_groupe = g.id_groupe
    WHERE style_groupe_actuel.id_groupe = id_groupe_param
    AND g.id_groupe != id_groupe_param;
END |

CREATE OR REPLACE TRIGGER verifier_respect_journee_evenement
BEFORE INSERT ON EVENEMENT
FOR EACH ROW
BEGIN
    IF TIME(NEW.date_debut_evenement) < '04:00:00'
        OR TIME(ADDTIME(NEW.date_debut_evenement, NEW.duree)) > '14:00:00' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un evenement doit derouler entre 4h et 14h, soit la période de festival d'une journee";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_respect_journee_evenement_update
BEFORE UPDATE ON EVENEMENT
FOR EACH ROW
BEGIN
    IF TIME(NEW.date_debut_evenement) < '04:00:00'
        OR TIME(ADDTIME(NEW.date_debut_evenement, NEW.duree)) > '14:00:00' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un evenement doit derouler entre 4h et 14h, soit la période de festival d'une journee";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_nb_billet_max
BEFORE INSERT ON BILLET
FOR EACH ROW
BEGIN
    DECLARE nb_billets_vendus INT;
    SET nb_billets_vendus = (SELECT COUNT(*) FROM BILLET b WHERE b.id_festival = NEW.id_festival);
    IF nb_billets_vendus >= (SELECT nb_billet_max FROM FESTIVAL f
    WHERE f.id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le nombre maximum de billets pour ce festival a été atteint";
    END IF;
END |

DELIMITER ;