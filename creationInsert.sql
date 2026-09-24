insert into FESTIVAL (id_festival, nom_festival, date_debut_festival, date_fin_festival) values
(1, "Fest'IUT'O", 2027, '2027-06-25', '2027-06-27');

insert into UTILISATEUR (id_utilisateur, nom_utilisateur, prenom_utilisateur, email_utilisateur) values
(1, 'Dupont', 'Jean', 'jean.dupont@email.fr');

insert into ORGANISATEUR (id_utilisateur, nom_utilisateur, prenom_utilisateur, email_utilisateur, mdp_organisateur) values
(2, 'Guillaume', 'Cleuziou', 'guillaume.cleuziou@email.fr', 'password123');

insert into ORGANISER (id_utilisateur, id_festival) values
(2, 1);

insert into MENEUR_GROUPE (id_utilisateur, nom_utilisateur, prenom_utilisateur, email_utilisateur, mdp_gerant_g) values
(3, 'Mike', 'Shinoda', 'mike.shinoda@email.fr', 'password456');

insert into GERER (id_utilisateur, id_groupe) values
(3, 1);

insert into SPECTATEUR (id_utilisateur, nom_utilisateur, prenom_utilisateur, email_utilisateur, mdp_spectateur) values
(4, 'Rimbeau', 'Arthur', 'arthur.rimbeau@email.fr', 'password789');

insert into DATE_BILLET (id_date_validite, date_deb, date_fin) values
(1, current_date(), date_add(current_date(), interval 3 day));

insert into BILLET (id_billet, id_festival, id_spectateur, id_date_validite, type_billet, prix) values
(1, 1, 1, 1, 'Pass Complet 3 Jours', 85.00);

insert into GROUPE (id_groupe, nom_groupe, description_groupe, photos_groupe, lien_reseaux_grp, lien_videos_grp, date_heure_arrive_grp, date_heure_depart_grp) values
(1, 'ElectroEVan', 'Duo techno / IDM proposant un live hypnotique.', 'https://electro-news.eu/wp-content/uploads/2025/10/symphony-2.jpg', 'https://instagram.com/electroEVan', 'https://youtube.com/watch?v=live1', '2027-06-25 10:00:00', '2027-06-26 12:00:00'),
(2, 'Cyberaph', 'Pionniers de la scène Jungle et Drum and Bass.', 'https://image.jimcdn.com/app/cms/image/transf/dimension=1920x10000:format=jpg/path/s1809a01220d23193/image/i3cdfd7f10400dc3f/version/1775048283/performer-transformers-d%C3%A9ambule-dans-votre-ville-pour-votre-fete-communale-braderie-brocante-foire-salon-robot-fete-foraine-tourn%C3%A9e-promotionelle.jpg', 'https://facebook.com/cyberaph', 'https://youtube.com/watch?v=live2', '2027-06-25 14:00:00', '2027-06-27 10:00:00'),
(3, 'The Benoisette Company', "Groupe de rock indépendant énergique d'Orléans. 3 Frères 3 fauves (Hamsters)", 'https://cdn-images.dzcdn.net/images/artist/b87ca1652ac394f31fa6ec00d1490fc6/1900x1900-000000-81-0-0.jpg', 'https://instagram.com/thebenoisettecompany', 'https://youtube.com/watch?v=live3', '2027-06-26 09:00:00', '2027-06-27 15:00:00'),
(4, 'Esus Beats', 'Collectif hip-hop et sonorités Trap explosives.', 'https://img.20mn.fr/7E_1TPkzR8mtEfXeYVpCyA/1444x920_groupe-rap-nimes-vso', 'https://twitter.com/esusbeats', 'https://youtube.com/watch?v=live4', '2027-06-26 13:00:00', '2027-06-27 18:00:00');

insert into PARTICIPER(date_heure_arrive_grp, date_heure_depart_grp, id_groupe, id_festival) values
('2027-06-25 21:00:00', '2027-06-25 23:00:00', 1, 1),
('2027-06-25 23:30:00', '2027-06-26 02:30:00', 2, 1),
('2027-06-25 17:00:00', '2027-06-25 17:45:00', 1, 1),
('2027-06-26 20:00:00', '2027-06-26 22:30:00', 3, 1),
('2027-06-26 18:00:00', '2027-06-26 19:30:00', 4, 1);

insert into LIEU (id_lieu, nom_lieu, jauge_max) values
(1, 'Grande Scène Extérieure', 5000),
(2, 'La salle L204', 150),
(3, 'Le bouillon', 40),
(4, 'Le restaurant universitaire', 600);

insert into EVENEMENT (id_evenement, id_lieu, nom_evenement, date_debut_evenement, duree, est_gratuit, necessite_preinscription, est_public) values
(1, 1, 'ElectroScene', '2027-06-25 21:00:00', 120, FALSE, FALSE, TRUE),
(2, 2, 'Night Jungle', '2027-06-25 23:30:00', 180, FALSE, FALSE, TRUE),
(3, 3, 'Interview en direct ElectroEVan', '2027-06-25 17:00:00', 45, TRUE, TRUE, TRUE),
(4, 1, 'Grand Concert The Benoisette Company', '2027-06-26 20:00:00', 150, FALSE, FALSE, TRUE),
(5, 2, 'Showcase Exclusif Esus Beats', '2027-06-26 18:00:00', 90, FALSE, TRUE, TRUE),
(6, 4, 'Balance technique réservée staff', '2027-06-26 14:00:00', 60, TRUE, FALSE, FALSE);

insert into SE_PRODUIRE (id_evenement, id_groupe, temps_montage, temps_demontage) values
(1, 1, '01:30:00', '01:00:00'),
(2, 2, '01:00:00', '00:45:00'),
(3, 1, '00:30:00', '00:15:00'),
(4, 3, '02:00:00', '01:30:00'),
(5, 4, '00:45:00', '00:30:00');

insert into SE_DEROULER (id_festival, id_evenement) values
(1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6);

insert into SE_PREINSCRIRE (id_evenement, id_spectateur) values
(3, 4),
(5, 4);

insert into HEBEGEMENT (id_hebergement, nom_hebergement, capacite_max) values
(1, 'Hôtel F1', 40),
(2, 'La maison de Esus', 15),
(3, 'Résidence FestiHost', 30);

insert into HABITER (id_hebergement, id_groupe, date_hab, nb_places_occu) values
(1, 1, '2027-06-25', 2),
(1, 2, '2027-06-25', 2),
(1, 2, '2027-06-26', 2),
(2, 3, '2027-06-26', 3),
(3, 4, '2027-06-26', 2);

insert into STYLE_MUSICAL (id_musicale, nom_style, id_style_parent) values
(1, 'Musique Électronique', NULL),
(2, 'Rock', NULL),
(3, 'Hip-Hop', NULL),
(4, 'Techno', 1),
(5, 'Jungle', 1),
(6, 'IDM', 1),
(7, 'Indie Rock', 2),
(8, 'Hard Rock', 2),
(9, 'Trap', 3);

insert into AVOIR_TYPE (id_groupe, id_musicale) values
(1, 1),
(1, 4),
(1, 6),
(2, 1),
(2, 5),
(3, 2),
(3, 7),
(4, 3),
(4, 9);

insert into MEMBRE (id_membre, id_groupe, nom_membre, prenom_membre, instrument_membre) values
(1, 1, 'Fils', 'Jean', 'Synthétiseur / Boîte à rythmes'),
(2, 1, 'Jacquesson', 'Mikael', 'Synthesizer / Modular FX'),
(3, 2, 'Yang', 'Xin', 'Basse / Sampler'),
(4, 2, 'DeBourgPalette', 'Sacha', 'Batterie électronique'),
(5, 3, 'Chipmunks', 'Alvin', 'Guitare principale / Chant'),
(6, 3, 'Chipmunks', 'Simon', 'Basse'),
(7, 3, 'Chipmunks', 'Théodore', 'Batterie'),
(8, 4, 'Trius', 'Marius', 'Chant / MC'),
(9, 4, 'Maximus', 'Arthus', 'DJ / Platines');

insert into ENREGISTRER (id_spectateur, id_groupe) values
(2, 1),
(2, 2),
(2, 3),
(2, 4);

insert into SE_PREINSCRIRE (id_evenement, id_spectateur) values
(3, 2),
(5, 2);