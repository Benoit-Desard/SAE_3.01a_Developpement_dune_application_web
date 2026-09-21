INSERT INTO FESTIVAL (id_festival, nom_festival, date_debut_festival, date_fin_festival) VALUES
(1, 'Festiut\'O 2027', '2027-06-25', '2027-06-27');

INSERT INTO STYLE_MUSICAL (id_musicale, nom_style, id_style_parent) VALUES
(1, 'Musique Électronique', NULL),
(2, 'Rock', NULL),
(3, 'Hip-Hop', NULL),
(4, 'Techno', 1),
(5, 'Jungle', 1),
(6, 'IDM', 1),
(7, 'Indie Rock', 2),
(8, 'Hard Rock', 2),
(9, 'Trap', 3);

INSERT INTO LIEU (id_lieu, nom_lieu, jauge_max) VALUES
(1, 'Grande Scène Extérieure', 5000),
(2, 'La salle L deux-cent quatre', 150),
(3, 'Le bouillon', 40),
(4, 'Le restaurant universitaire', 600);

INSERT INTO HEBERGEMENT (id_hebergement, nom_hebergement, capacite_max) VALUES
(1, 'Hôtel F1', 40),
(2, 'La maison de Esus', 15),
(3, 'Résidence FestiHost', 30);

INSERT INTO GROUPE (id_groupe, nom_groupe, description_groupe, photos_groupe, lien_reseaux_grp, lien_videos_grp, date_heure_arrive_grp, date_heure_depart_grp, temps_montage, temps_demontage) VALUES
(1, 'ElectroEVan', 'Duo techno / IDM proposant un live hypnotique.', 'https://electro-news.eu/wp-content/uploads/2025/10/symphony-2.jpg', 'https://instagram.com/electroEVan', 'https://youtube.com/watch?v=live1', '2027-06-25 10:00:00', '2027-06-26 12:00:00', '01:30:00', '01:00:00'),
(2, 'Cyberaph', 'Pionniers de la scène Jungle et Drum and Bass.', 'https://image.jimcdn.com/app/cms/image/transf/dimension=1920x10000:format=jpg/path/s1809a01220d23193/image/i3cdfd7f10400dc3f/version/1775048283/performer-transformers-d%C3%A9ambule-dans-votre-ville-pour-votre-fete-communale-braderie-brocante-foire-salon-robot-fete-foraine-tourn%C3%A9e-promotionelle.jpg', 'https://facebook.com/cyberaph', 'https://youtube.com/watch?v=live2', '2027-06-25 14:00:00', '2027-06-27 10:00:00', '01:00:00', '00:45:00'),
(3, 'The Benoisette Company', 'Groupe de rock indépendant énergique d\Orléans. 3 Frères 3 fauves (Hamsters)', 'https://cdn-images.dzcdn.net/images/artist/b87ca1652ac394f31fa6ec00d1490fc6/1900x1900-000000-81-0-0.jpg', 'https://instagram.com/thebenoisettecompany', 'https://youtube.com/watch?v=live3', '2027-06-26 09:00:00', '2027-06-27 15:00:00', '02:00:00', '01:30:00'),
(4, 'Esus Beats', 'Collectif hip-hop et sonorités Trap explosives.', 'https://img.20mn.fr/7E_1TPkzR8mtEfXeYVpCyA/1444x920_groupe-rap-nimes-vso', 'https://twitter.com/esusbeats', 'https://youtube.com/watch?v=live4', '2027-06-26 13:00:00', '2027-06-27 18:00:00', '00:45:00', '00:30:00');

INSERT INTO MEMBRE (id_membre, id_groupe, nom_membre, prenom_membre, instrument_membre) VALUES
(1, 1, 'Fils', 'Jean', 'Synthétiseur / Boîte à rythmes'),
(2, 1, 'Jacquesson', 'Mikael', 'Synthesizer / Modular FX'),
(3, 2, 'Yang', 'Xin', 'Basse / Sampler'),
(4, 2, 'DeBourgPalette', 'Sacha', 'Batterie électronique'),
(5, 3, 'Chipmunks', 'Alvin', 'Guitare principale / Chant'),
(6, 3, 'Chipmunks', 'Simon', 'Basse'),
(7, 3, 'Chipmunks', 'Théodore', 'Batterie'),
(8, 4, 'Trius', 'Marius', 'Chant / MC'),
(9, 4, 'Maximus', 'Arthus', 'DJ / Platines');

INSERT INTO AVOIR_TYPE (id_groupe, id_musicale) VALUES
(1, 1),
(1, 4),
(1, 6),
(2, 1),
(2, 5),
(3, 2),
(3, 7),
(4, 3),
(4, 9);

INSERT INTO HABITER (id_hebergement, id_groupe, date_hab, nb_places_occu) VALUES
(1, 1, '2027-06-25', 2),
(1, 2, '2027-06-25', 2),
(1, 2, '2027-06-26', 2),
(2, 3, '2027-06-26', 3),
(3, 4, '2027-06-26', 2);

INSERT INTO EVENEMENT (id_evenement, id_lieu, nom_evenement, date_debut_evenement, duree, est_gratuit, necessite_preinscription, est_public) VALUES
(1, 1, 'ElectroScene', '2027-06-25 21:00:00', 120, FALSE, FALSE, TRUE),
(2, 2, 'Night Jungle', '2027-06-25 23:30:00', 180, FALSE, FALSE, TRUE),
(3, 3, 'Interview en direct ElectroEVan', '2027-06-25 17:00:00', 45, TRUE, TRUE, TRUE),
(4, 1, 'Grand Concert The Benoisette Company', '2027-06-26 20:00:00', 150, FALSE, FALSE, TRUE),
(5, 2, 'Showcase Exclusif Esus Beats', '2027-06-26 18:00:00', 90, FALSE, TRUE, TRUE),
(6, 4, 'Balance technique réservée staff', '2027-06-26 14:00:00', 60, TRUE, FALSE, FALSE);

INSERT INTO SE_DEROULER (id_festival, id_evenement) VALUES
(1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6);

INSERT INTO SE_PRODUIRE (id_evenement, id_groupe) VALUES
(1, 1),
(2, 2),
(3, 1),
(4, 3),
(5, 4);

INSERT INTO SPECTATEUR (id_spectateur, nom_spectateur, prenom_spectateur, email_spectateur) VALUES
(1, 'Lefebvre', 'Camille', 'camille.lefebvre@email.fr'),
(2, 'Dubois', 'Maxime', 'maxime.dubois@email.fr'),
(3, 'Garnier', 'Sophie', 'sophie.garnier@email.fr'),
(4, 'Lambert', 'Julien', 'julien.lambert@email.fr');

INSERT INTO BILLET (id_billet, id_festival, id_spectateur, type_billet, prix) VALUES
(1, 1, 1, 'Pass Complet 3 Jours', 85.00),
(2, 1, 2, 'Billet Journée - 25 Juin', 35.00),
(3, 1, 3, 'Pass 2 Jours', 65.00),
(4, 1, 4, 'Billet Journée - 26 Juin', 35.00);

INSERT INTO ENREGISTRER (id_spectateur, id_groupe) VALUES
(1, 1),
(1, 2),
(2, 1),
(3, 3),
(4, 4);

INSERT INTO SE_PREINSCRIRE (id_evenement, id_spectateur) VALUES
(3, 1),
(3, 2),
(5, 4);