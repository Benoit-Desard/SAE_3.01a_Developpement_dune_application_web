CREATE TABLE GROUPE (
    id_groupe INT PRIMARY KEY,
    nom_groupe VARCHAR(50) NOT NULL,
    description_groupe VARCHAR(1000),
    photos_groupe VARCHAR(1000),
    lien_reseaux_grp VARCHAR(1000),
    lien_videos_grp VARCHAR(1000),
    date_heure_arrive_grp DATETIME,
    temps_montage TIME,
    temps_demontage TIME
);

CREATE TABLE MEMBRE (
    id_membre INT PRIMARY KEY,
    nom_membre VARCHAR(50) NOT NULL,
    prenom_membre VARCHAR(50) NOT NULL,
    instrument_membre VARCHAR(50) NOT NULL
);