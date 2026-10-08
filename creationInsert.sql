INSERT INTO GROUPE (id_groupe, nom_groupe, email_groupe, description_groupe, photos_groupe, lien_reseaux_grp, lien_videos_grp) VALUES
(1, 'ElectroEVan', 'contact@electroevan.com', 'Duo techno / IDM proposant un live hypnotique.', 'https://electro-news.eu/wp-content/uploads/2025/10/symphony-2.jpg', 'https://instagram.com/electroEVan', 'https://youtube.com/watch?v=live1'),
(2, 'Cyberaph', 'contact@cyberaph.com', 'Pionniers de la scène Jungle et Drum and Bass.', 'https://image.jimcdn.com/app/cms/image/transf/dimension=1920x10000:format=jpg/path/s1809a01220d23193/image/i3cdfd7f10400dc3f/version/1775048283/performer-transformers-d%C3%A9ambule-dans-votre-ville-pour-votre-fete-communale-braderie-brocante-foire-salon-robot-fete-foraine-tourn%C3%A9e-promotionelle.jpg', 'https://facebook.com/cyberaph', 'https://youtube.com/watch?v=live2'),
(3, 'The Benoisette Company', 'contact@thebenoisettecompany.com', "Groupe de rock indépendant énergique d'Orléans.", 'https://cdn-images.dzcdn.net/images/artist/b87ca1652ac394f31fa6ec00d1490fc6/1900x1900-000000-81-0-0.jpg', 'https://instagram.com/thebenoisettecompany', 'https://youtube.com/watch?v=live3'),
(4, 'Esus Beats', 'contact@esusbeats.com', 'Collectif hip-hop et sonorités Trap explosives.', 'https://img.20mn.fr/7E_1TPkzR8mtEfXeYVpCyA/1444x920_groupe-rap-nimes-vso', 'https://twitter.com/esusbeats', 'https://youtube.com/watch?v=live4');

INSERT INTO MEMBRE (id_membre, nom_membre, prenom_membre, instrument_membre) VALUES
(1, 'Fils', 'Jean', 'Synthétiseur / Boîte à rythmes'),
(2, 'Jacquesson', 'Mikael', 'Synthesizer / Modular FX'),
(3, 'Yang', 'Xin', 'Basse / Sampler'),
(4, 'DeBourgPalette', 'Sacha', 'Batterie électronique'),
(5, 'Chipmunks', 'Alvin', 'Guitare principale / Chant'),
(6, 'Chipmunks', 'Simon', 'Basse'),
(7, 'Chipmunks', 'Théodore', 'Batterie'),
(8, 'Trius', 'Marius', 'Chant / MC'),
(9, 'Maximus', 'Arthus', 'DJ / Platines');

INSERT INTO APPARTENIR (id_groupe, id_membre) VALUES
(1, 1),
(1, 2),
(2, 3),
(2, 4),
(3, 5),
(3, 6),
(3, 7),
(4, 8),
(4, 9);

INSERT INTO UTILISATEUR (id_utilisateur, nom_utilisateur, prenom_utilisateur, email_utilisateur) VALUES
(1, 'Dupont', 'Jean', 'jean.dupont@email.fr'),
(2, 'Guillaume', 'Cleuziou', 'guillaume.cleuziou@email.fr');

INSERT INTO ORGANISATEUR (id_organisateur, mdp_organisateur) VALUES
(2, 'password123');



INSERT INTO FESTIVAL (id_festival, nom_festival, date_debut_festival, date_fin_festival, nb_billet_max) VALUES
(1, "Fest'IUT'O - 2027", '2027-06-25', '2027-06-27', 3000);

INSERT INTO LIEU (id_lieu, nom_lieu, jauge_max) VALUES
(1, 'Grande Scène Extérieure', 5000),
(2, 'La salle L204', 150),
(3, 'Le bouillon', 40),
(4, 'Le restaurant universitaire', 600);

INSERT INTO EVENEMENT (id_evenement, id_lieu, nom_evenement, date_debut_evenement, duree, est_gratuit, necessite_preinscription, est_public) VALUES
(1, 1, 'ElectroScene', '2027-06-25 08:00:00', '03:00:00', FALSE, FALSE, TRUE),
(2, 2, 'Night Jungle', '2027-06-25 09:00:00', '03:30:00', FALSE, FALSE, TRUE),
(3, 3, 'Interview en direct ElectroEVan', '2027-06-25 12:00:00', '01:00:00', TRUE, TRUE, TRUE),
(4, 1, 'Grand Concert The Benoisette Company', '2027-06-26 08:00:00', '03:00:00', FALSE, FALSE, TRUE),
(5, 2, 'Showcase Exclusif Esus Beats', '2027-06-26 09:00:00', '01:30:00', FALSE, TRUE, TRUE),
(6, 4, 'Balance technique réservée staff', '2027-06-26 11:00:00', '01:00:00', TRUE, FALSE, FALSE);

INSERT INTO SE_PRODUIRE (id_evenement, id_groupe, temps_montage, temps_demontage) VALUES
(1, 1, '01:30:00', '01:00:00'),
(2, 2, '01:00:00', '00:45:00'),
(3, 1, '00:30:00', '00:15:00'),
(4, 3, '01:30:00', '01:00:00'),
(5, 4, '00:45:00', '00:30:00');

INSERT INTO SE_DEROULER (id_festival, id_evenement) VALUES
(1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6);

INSERT INTO SPECTATEUR (id_spectateur, mdp_spectateur) VALUES
(1, 'password789');

INSERT INTO BILLET (id_billet, id_festival, id_utilisateur, nom_acheteur, prenom_acheteur, email_acheteur, type_billet, prix) VALUES
(1, 1, NULL, 'Acheteur', 'Invite', 'acheteur.invite@email.fr', 'Pass Complet 3 Jours', 85.00),
(2, 1, NULL, 'Acheteur VIP', 'Invite', 'acheteur.vip@email.fr', 'Pass VIP', 120.00);

INSERT INTO DATE_BILLET (id_date_validite, date_deb, date_fin) VALUES
(1, '2027-06-23', '2027-06-27'),
(2, '2027-06-23', '2027-06-24'),
(3, '2027-06-24', '2027-06-25'),
(4, '2027-06-25', '2027-06-26'),
(5, '2027-06-26', "2027-06-27"), 
(6, '2027-06-23', '2027-06-25'), 
(7, '2027-06-24', '2027-06-26'),
(8, '2027-06-25', '2027-06-27'),
(9, '2027-06-23', '2027-06-26'),
(10, '2027-06-24', '2027-06-27');

INSERT INTO HEBERGEMENT (id_hebergement, nom_hebergement, capacite_max) VALUES
(1, 'Hôtel F1', 40),
(2, 'La maison de Esus', 15),
(3, 'Résidence FestiHost', 30);

INSERT INTO HABITER (id_hebergement, id_groupe, date_hab, nb_places_occu) VALUES
(1, 1, '2027-06-25', 2),
(1, 2, '2027-06-25', 2),
(2, 3, '2027-06-26', 3),
(3, 4, '2027-06-26', 2);

INSERT INTO STYLE_MUSICAL (id_style_musical, nom_style, id_style_musical_parent) VALUES
(1, 'Musique Électronique', NULL),
(2, 'Rock', NULL),
(3, 'Hip-Hop', NULL),
(4, 'Techno', 1),
(5, 'Jungle', 1),
(6, 'IDM', 1),
(7, 'Indie Rock', 2),
(8, 'Hard Rock', 2),
(9, 'Trap', 3);

INSERT INTO AVOIR_TYPE (id_groupe, id_style_musical) VALUES
(1, 1),
(1, 4),
(1, 6),
(2, 1),
(2, 5),
(3, 2),
(3, 7),
(4, 3),
(4, 9);

INSERT INTO UTILISATEUR (id_utilisateur, nom_utilisateur, prenom_utilisateur, email_utilisateur) 
VALUES (3, 'Dubois', 'Alice', 'alice.dubois@email.fr');

INSERT INTO GERANT_GROUPE (id_gerant, mdp_gerant_g) 
VALUES (3, 'mdp_alice_123');

INSERT INTO GERER (id_groupe, id_gerant) VALUES (1, 3);

INSERT INTO ORGANISER (id_organisateur, id_festival) VALUES (2, 1);