

CREATE TABLE Appartenir (
  PRIMARY KEY (id_membre, id_groupe),
  id_membre VARCHAR(42) NOT NULL,
  id_groupe VARCHAR(42) NOT NULL
);

CREATE TABLE AVOIR_TYPE (
  PRIMARY KEY (id_style_musical, id_groupe),
  id_style_musical VARCHAR(42) NOT NULL,
  id_groupe        VARCHAR(42) NOT NULL
);

CREATE TABLE Billet (
  PRIMARY KEY (id_billet),
  id_billet        VARCHAR(42) NOT NULL,
  type_billet      VARCHAR(42),
  prix             VARCHAR(42),
  id_festival      VARCHAR(42) NOT NULL,
  email_user       VARCHAR(42) NOT NULL,
  id_date_validite VARCHAR(42) NOT NULL
);

CREATE TABLE Date_Billet (
  PRIMARY KEY (id_date_validite),
  id_date_validite VARCHAR(42) NOT NULL,
  date_deb         VARCHAR(42),
  date_fin         VARCHAR(42)
);

CREATE TABLE Enregistrer_favoris (
  PRIMARY KEY (id_groupe, email_user),
  id_groupe  VARCHAR(42) NOT NULL,
  email_user VARCHAR(42) NOT NULL
);

CREATE TABLE Evenement (
  PRIMARY KEY (id_evenement),
  id_evenement             VARCHAR(42) NOT NULL,
  nom_evenement            VARCHAR(42),
  date_debut_evenement     VARCHAR(42),
  duree                    VARCHAR(42),
  est_gratuit              VARCHAR(42),
  necessite_preinscription VARCHAR(42),
  est_public               VARCHAR(42),
  id_lieu                  VARCHAR(42) NOT NULL
);

CREATE TABLE Festival (
  PRIMARY KEY (id_festival),
  id_festival         VARCHAR(42) NOT NULL,
  nom_festival        VARCHAR(42),
  date_debut_festival VARCHAR(42),
  date_fin_festival   VARCHAR(42),
  nb_billet_max       VARCHAR(42)
);

CREATE TABLE Gerer (
  PRIMARY KEY (id_groupe, email_user),
  id_groupe  VARCHAR(42) NOT NULL,
  email_user VARCHAR(42) NOT NULL
);

CREATE TABLE Groupe (
  PRIMARY KEY (id_groupe),
  id_groupe          VARCHAR(42) NOT NULL,
  nom_groupe         VARCHAR(42),
  email_groupe       VARCHAR(42),
  description_groupe VARCHAR(42),
  photos_groupe      VARCHAR(42),
  lien_reseaux_grp   VARCHAR(42),
  lien_videos_grp    VARCHAR(42)
);

CREATE TABLE habiter (
  PRIMARY KEY (id_hebergement, id_groupe),
  id_hebergement VARCHAR(42) NOT NULL,
  id_groupe      VARCHAR(42) NOT NULL,
  date_hab       VARCHAR(42),
  nb_places_occu VARCHAR(42)
);

CREATE TABLE Hebergement (
  PRIMARY KEY (id_hebergement),
  id_hebergement  VARCHAR(42) NOT NULL,
  nom_hebergement VARCHAR(42),
  adresse_hebergement VARCHAR(42),
  capacite_max    VARCHAR(42)
);

CREATE TABLE Lieu (
  PRIMARY KEY (id_lieu),
  id_lieu   VARCHAR(42) NOT NULL,
  nom_lieu  VARCHAR(42),
  jauge_max VARCHAR(42)
);

CREATE TABLE Membre (
  PRIMARY KEY (id_membre),
  id_membre         VARCHAR(42) NOT NULL,
  nom_membre        VARCHAR(42),
  prenom_membre     VARCHAR(42),
  instrument_membre VARCHAR(42)
);

CREATE TABLE Organiser (
  PRIMARY KEY (email_user, id_festival),
  email_user  VARCHAR(42) NOT NULL,
  id_festival VARCHAR(42) NOT NULL
);

CREATE TABLE Participer (
  PRIMARY KEY (id_festival, id_groupe),
  id_festival           VARCHAR(42) NOT NULL,
  id_groupe             VARCHAR(42) NOT NULL,
  date_heure_arrive_grp VARCHAR(42),
  date_heure_depart_grp VARCHAR(42)
);

CREATE TABLE Role (
  PRIMARY KEY (id_role),
  id_role  VARCHAR(42) NOT NULL,
  nom_role VARCHAR(42)
);

CREATE TABLE Se_derouler (
  PRIMARY KEY (id_evenement, id_festival),
  id_evenement VARCHAR(42) NOT NULL,
  id_festival  VARCHAR(42) NOT NULL
);

CREATE TABLE Se_preinscrire (
  PRIMARY KEY (id_evenement, email_user),
  id_evenement VARCHAR(42) NOT NULL,
  email_user   VARCHAR(42) NOT NULL
);

CREATE TABLE Se_produire (
  PRIMARY KEY (id_groupe, id_evenement),
  id_groupe       VARCHAR(42) NOT NULL,
  id_evenement    VARCHAR(42) NOT NULL,
  temps_montage   VARCHAR(42),
  temps_demontage VARCHAR(42)
);

CREATE TABLE Style_musical (
  PRIMARY KEY (id_style_musical),
  id_style_musical   VARCHAR(42) NOT NULL,
  nom_style          VARCHAR(42),
  id_style_musical_2 VARCHAR(42) NULL
);

CREATE TABLE Utilisateur (
  PRIMARY KEY (email_user),
  email_user VARCHAR(42) NOT NULL,
  mdp_user   VARCHAR(42),
  id_role    VARCHAR(42) NOT NULL
);

ALTER TABLE Appartenir ADD FOREIGN KEY (id_groupe) REFERENCES Groupe (id_groupe);
ALTER TABLE Appartenir ADD FOREIGN KEY (id_membre) REFERENCES Membre (id_membre);

ALTER TABLE AVOIR_TYPE ADD FOREIGN KEY (id_groupe) REFERENCES Groupe (id_groupe);
ALTER TABLE AVOIR_TYPE ADD FOREIGN KEY (id_style_musical) REFERENCES Style_musical (id_style_musical);

ALTER TABLE Billet ADD FOREIGN KEY (id_date_validite) REFERENCES Date_Billet (id_date_validite);
ALTER TABLE Billet ADD FOREIGN KEY (email_user) REFERENCES Utilisateur (email_user);
ALTER TABLE Billet ADD FOREIGN KEY (id_festival) REFERENCES Festival (id_festival);

ALTER TABLE Enregistrer_favoris ADD FOREIGN KEY (email_user) REFERENCES Utilisateur (email_user);
ALTER TABLE Enregistrer_favoris ADD FOREIGN KEY (id_groupe) REFERENCES Groupe (id_groupe);

ALTER TABLE Evenement ADD FOREIGN KEY (id_lieu) REFERENCES Lieu (id_lieu);

ALTER TABLE Gerer ADD FOREIGN KEY (email_user) REFERENCES Utilisateur (email_user);
ALTER TABLE Gerer ADD FOREIGN KEY (id_groupe) REFERENCES Groupe (id_groupe);

ALTER TABLE habiter ADD FOREIGN KEY (id_groupe) REFERENCES Groupe (id_groupe);
ALTER TABLE habiter ADD FOREIGN KEY (id_hebergement) REFERENCES Hebergement (id_hebergement);

ALTER TABLE Organiser ADD FOREIGN KEY (id_festival) REFERENCES Festival (id_festival);
ALTER TABLE Organiser ADD FOREIGN KEY (email_user) REFERENCES Utilisateur (email_user);

ALTER TABLE Participer ADD FOREIGN KEY (id_groupe) REFERENCES Groupe (id_groupe);
ALTER TABLE Participer ADD FOREIGN KEY (id_festival) REFERENCES Festival (id_festival);

ALTER TABLE Se_derouler ADD FOREIGN KEY (id_festival) REFERENCES Festival (id_festival);
ALTER TABLE Se_derouler ADD FOREIGN KEY (id_evenement) REFERENCES Evenement (id_evenement);

ALTER TABLE Se_preinscrire ADD FOREIGN KEY (email_user) REFERENCES Utilisateur (email_user);
ALTER TABLE Se_preinscrire ADD FOREIGN KEY (id_evenement) REFERENCES Evenement (id_evenement);

ALTER TABLE Se_produire ADD FOREIGN KEY (id_evenement) REFERENCES Evenement (id_evenement);
ALTER TABLE Se_produire ADD FOREIGN KEY (id_groupe) REFERENCES Groupe (id_groupe);

ALTER TABLE Style_musical ADD FOREIGN KEY (id_style_musical_2) REFERENCES Style_musical (id_style_musical);

ALTER TABLE Utilisateur ADD FOREIGN KEY (id_role) REFERENCES Role (id_role);




DELIMITER |

CREATE OR REPLACE TRIGGER verifier_capacite_habiter_insert
BEFORE INSERT ON habiter
FOR EACH ROW
BEGIN
    DECLARE capacite INT;

    SELECT capacite_max INTO capacite
    FROM Hebergement
    WHERE id_hebergement = NEW.id_hebergement;

    IF NEW.nb_places_occu IS NOT NULL AND NEW.nb_places_occu > capacite THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le nombre de places occupees depasse la capacite de l'hebergement";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_capacite_habiter_update
BEFORE UPDATE ON habiter
FOR EACH ROW
BEGIN
    DECLARE capacite INT;

    SELECT capacite_max INTO capacite
    FROM Hebergement
    WHERE id_hebergement = NEW.id_hebergement;

    IF NEW.nb_places_occu IS NOT NULL AND NEW.nb_places_occu > capacite THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le nombre de places occupees depasse la capacite de l'hebergement";
    END IF;
END |


CREATE OR REPLACE TRIGGER verifier_insert_se_derouler
BEFORE INSERT ON Se_derouler
FOR EACH ROW
BEGIN
    IF (SELECT date_debut_evenement FROM Evenement
        WHERE id_evenement = NEW.id_evenement) < (SELECT date_debut_festival FROM Festival
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un evenement ne peut pas commencer avant le debut du festival auquel il appartient";
    END IF;
    IF ADDTIME((SELECT date_debut_evenement FROM Evenement
        WHERE id_evenement = NEW.id_evenement), (SELECT duree FROM Evenement
        WHERE id_evenement = NEW.id_evenement)) > (SELECT date_fin_festival FROM Festival
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un evenement ne peut pas se terminer apres la fin du festival auquel il appartient";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_update_se_derouler
BEFORE UPDATE ON Se_derouler
FOR EACH ROW
BEGIN
    IF (SELECT date_debut_evenement FROM Evenement
        WHERE id_evenement = NEW.id_evenement) < (SELECT date_debut_festival FROM Festival
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un evenement ne peut pas commencer avant le debut du festival auquel il appartient";
    END IF;
    IF ADDTIME((SELECT date_debut_evenement FROM Evenement
        WHERE id_evenement = NEW.id_evenement), (SELECT duree FROM Evenement
        WHERE id_evenement = NEW.id_evenement)) > (SELECT date_fin_festival FROM Festival
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un evenement ne peut pas se terminer apres la fin du festival auquel il appartient";
    END IF;
END |


CREATE OR REPLACE TRIGGER verifier_taux_preinscription
BEFORE INSERT ON Se_preinscrire
FOR EACH ROW
BEGIN
    DECLARE taux_preinscription FLOAT;

    SELECT COUNT(*) / (SELECT jauge_max FROM Lieu l
    JOIN Evenement e ON l.id_lieu = e.id_lieu
    WHERE e.id_evenement = NEW.id_evenement) INTO taux_preinscription
    FROM Se_preinscrire sp
    WHERE sp.id_evenement = NEW.id_evenement;

    IF taux_preinscription >= 1 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le nombre maximum de preinscriptions a été atteint pour cet evenement";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_pas_joueur_2_evenement
BEFORE INSERT ON Se_produire
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT * FROM Se_produire sp
        JOIN Evenement e1 ON sp.id_evenement = e1.id_evenement
        JOIN Evenement e2 ON e2.id_evenement = NEW.id_evenement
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
BEFORE UPDATE ON Se_produire
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT * FROM Se_produire sp
        JOIN Evenement e1 ON sp.id_evenement = e1.id_evenement
        JOIN Evenement e2 ON e2.id_evenement = NEW.id_evenement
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
BEFORE INSERT ON Se_produire
FOR EACH ROW
BEGIN
    IF ADDTIME(NEW.temps_montage, NEW.temps_demontage) > (SELECT duree FROM Evenement e
        WHERE e.id_evenement = NEW.id_evenement) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le temps de montage et de demontage ne peut pas depasser la duree de l'evenement";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_temps_montage_demontage_update
BEFORE UPDATE ON Se_produire
FOR EACH ROW
BEGIN
    IF ADDTIME(NEW.temps_montage, NEW.temps_demontage) > (SELECT duree FROM Evenement e
        WHERE e.id_evenement = NEW.id_evenement) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le temps de montage et de demontage ne peut pas depasser la duree de l'evenement";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_heure_arrvie_depart_participer
BEFORE INSERT ON Participer
FOR EACH ROW
BEGIN
    IF NEW.date_heure_arrive_grp >= NEW.date_heure_depart_grp THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "La date et l'heure d'arrivee du groupe doivent etre anterieures a la date et l'heure de depart";
    END IF;
    IF NEW.date_heure_arrive_grp < (SELECT date_debut_festival FROM Festival
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "La date et l'heure d'arrivee du groupe doivent etre durant le festival et non avant son début";
    END IF;
    IF NEW.date_heure_depart_grp > (SELECT date_fin_festival FROM Festival
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "La date et l'heure de depart du groupe doivent etre durant le festival et non apres sa fin";
    END IF;
    IF EXISTS (
        SELECT * FROM Participer p1
        JOIN Participer p2 ON p1.id_groupe = p2.id_groupe
        WHERE p1.id_groupe = NEW.id_groupe AND p1.id_festival != NEW.id_festival
        AND ((NEW.date_heure_arrive_grp BETWEEN p1.date_heure_arrive_grp AND p1.date_heure_depart_grp)
        OR (NEW.date_heure_depart_grp BETWEEN p1.date_heure_arrive_grp AND p1.date_heure_depart_grp))
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un groupe ne peut pas participer a deux festivals en meme temps";
    END IF;
    IF NEW.date_heure_depart_grp > (SELECT MAX(ADDTIME(date_debut_evenement, duree)) FROM Evenement e
        JOIN Se_derouler sd ON e.id_evenement = sd.id_evenement
        WHERE sd.id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "La date et l'heure de depart du groupe doivent etre durant le festival et apres la fin de tous les evenements auquels il participe";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_dispo_lieu_evenement
BEFORE INSERT ON Evenement
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT * FROM Evenement e
        WHERE e.id_lieu = NEW.id_lieu
        AND NEW.date_debut_evenement < ADDTIME(e.date_debut_evenement, e.duree)
        AND e.date_debut_evenement < ADDTIME(NEW.date_debut_evenement, NEW.duree)
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le lieu est deja occupe par un autre evenement a cette date et heure";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_dispo_lieu_evenement_update
BEFORE UPDATE ON Evenement
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT * FROM Evenement e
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
BEFORE INSERT ON Billet
FOR EACH ROW
BEGIN
    IF CURRENT_DATE > (SELECT date_fin_festival FROM Festival
        WHERE id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "L'achat du billet ne peut pas se faire apres la fin du festival";
    END IF;
    IF NEW.id_date_validite IS NOT NULL AND (SELECT date_fin FROM Date_Billet
        WHERE id_date_validite = NEW.id_date_validite) > (SELECT date_fin_festival FROM Festival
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
BEFORE INSERT ON Evenement
FOR EACH ROW
BEGIN
    IF TIME(NEW.date_debut_evenement) < '04:00:00'
        OR TIME(ADDTIME(NEW.date_debut_evenement, NEW.duree)) > '14:00:00' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un evenement doit derouler entre 4h et 14h, soit la période de festival d'une journee";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_respect_journee_evenement_update
BEFORE UPDATE ON Evenement
FOR EACH ROW
BEGIN
    IF TIME(NEW.date_debut_evenement) < '04:00:00'
        OR TIME(ADDTIME(NEW.date_debut_evenement, NEW.duree)) > '14:00:00' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Un evenement doit derouler entre 4h et 14h, soit la période de festival d'une journee";
    END IF;
END |

CREATE OR REPLACE TRIGGER verifier_nb_billet_max
BEFORE INSERT ON Billet
FOR EACH ROW
BEGIN
    DECLARE nb_billets_vendus INT;
    SET nb_billets_vendus = (SELECT COUNT(*) FROM Billet b WHERE b.id_festival = NEW.id_festival);
    IF nb_billets_vendus >= (SELECT nb_billet_max FROM Festival f
    WHERE f.id_festival = NEW.id_festival) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = "Le nombre maximum de billets pour ce festival a été atteint";
    END IF;
END |

DELIMITER ;