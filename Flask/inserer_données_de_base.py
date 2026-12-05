from hashlib import sha256

from app import app, db
from app.models import *
from datetime import date, datetime, time
from sqlalchemy import delete, text


def inserer_groupe():
    with app.app_context():
        db.session.execute(delete(Groupe))
        db.session.commit()

        liste_groupes = [
            Groupe(1, "ElectroEVan", "contact@electroevan.com",
                   "Duo techno / IDM proposant un live hypnotique",
                   "https://electro-news.eu/wp-content/uploads/2025/10/symphony-2.jpg",
                   "https://instagram.com/electroEVan",
                   "https://youtube.com/watch?v=live1"),
            Groupe(2, "EsusBeats", "contact@esusbeats.com",
                   "Rappeur et producteur de musique urbaine",
                   "https://img.20mn.fr/7E_1TPkzR8mtEfXeYVpCyA/1444x920_groupe-rap-nimes-vso",
                   "https://instagram.com/esusbeats",
                   "https://youtube.com/watch?v=live2"),
            Groupe(3, "CybeRaph", "contact@cyberaph.com",
                   "Groupe de musique électronique",
                   "https://image.jimcdn.com/app/cms/image/transf/dimension=1920x10000:format=jpg/path/s1809a01220d23193/image/i3cdfd7f10400dc3f/version/1775048283/performer-transformers-d%C3%A9ambule-dans-votre-ville-pour-votre-fete-communale-braderie-brocante-foire-salon-robot-fete-foraine-tourn%C3%A9e-promotionelle.jpg",
                   "https://instagram.com/cyberaph",
                   "https://youtube.com/watch?v=live3"),
            Groupe(4, "The Benoisette Company", "contact@thebenoisettecompany.com",
                   "Groupe de musique alternative",
                   "https://cdn-images.dzcdn.net/images/artist/b87ca1652ac394f31fa6ec00d1490fc6/1900x1900-000000-81-0-0.jpg",
                   "https://instagram.com/thebenoisettecompany",
                   "https://youtube.com/watch?v=live4"),
            Groupe(5, "Daft Punk", "contact@daftpunk.com",
                   "Duo légendaire de French Touch et musique électronique",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/83/Daft_Punk_in_2013_2.jpg/330px-Daft_Punk_in_2013_2.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/daftpunk",
                   "https://www.youtube.com/@daftpunk"),
            Groupe(6, "Justice", "contact@justice.church",
                   "Duo électro-rock français emblématique d'Ed Banger",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/7d/Justice_%28band%29.jpg/330px-Justice_%28band%29.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/etjusticepourtous",
                   "https://www.youtube.com/@justice"),
            Groupe(7, "Aphex Twin", "contact@aphextwin.warp.net",
                   "Pionnier britannique de l'IDM, de l'ambient et de l'électro",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/76/Aphex_Twin_2.jpg/250px-Aphex_Twin_2.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/aphextwin.afx",
                   "https://www.youtube.com/@aphextwin"),
            Groupe(8, "Charlotte de Witte", "booking@charlottedewitte.com",
                   "DJ et productrice belge phare de la scène acid techno",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/5/51/Charlotte_de_witte-1513626416.jpg/330px-Charlotte_de_witte-1513626416.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/charlottedewittemusic",
                   "https://www.youtube.com/@charlottedewittemusic"),
            Groupe(9, "Amelie Lens", "booking@amelielens.com",
                   "Figure incontournable de la techno contemporaine belge",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/d/de/Amelie_Lens_06_2022.jpg/330px-Amelie_Lens_06_2022.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/amelie_lens",
                   "https://www.youtube.com/@AmelieLens"),
            Groupe(10, "Paul Kalkbrenner", "info@paulkalkbrenner.net",
                   "Producteur allemand de techno mélodique en live",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/12/Paul_Kalkbrenner-SMS-2018-2.jpg/250px-Paul_Kalkbrenner-SMS-2018-2.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/iampaulkalkbrenner",
                   "https://www.youtube.com/@paulkalkbrenner"),
            Groupe(11, "Kavinsky", "contact@kavinsky.com",
                   "Producteur français de synthwave et électro",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/72/Kavinsky_2.jpg/250px-Kavinsky_2.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/kavinsky",
                   "https://www.youtube.com/@kavinsky"),
            Groupe(12, "Gesaffelstein", "contact@gesaffelstein.com",
                   "Producteur français de techno industrielle et dark",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/84/Brodinski%26Gesaffelstein_crop.jpg/250px-Brodinski%26Gesaffelstein_crop.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/gesaffelstein",
                   "https://www.youtube.com/@gesaffelstein"),
            Groupe(13, "Laurent Garnier", "contact@laurentgarnier.com",
                   "Pionnier français de la techno et de la house",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/94/Identite-LaurentGarnier-1992-Sacem.png/250px-Identite-LaurentGarnier-1992-Sacem.png?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/laurent_garnier",
                   "https://www.youtube.com/@laurentgarnier"),
            Groupe(14, "Bicep", "info@feelmybicep.com",
                   "Duo nord-irlandais de musique électronique et breakbeat",
                   "https://www.benzinemag.net/wp-content/uploads/2021/01/bicep-photo-2021.jpg",
                   "https://instagram.com/feelmybicep",
                   "https://www.youtube.com/@feelmybicep"),
            Groupe(15, "Orelsan", "contact@orelsan.com",
                   "Rappeur, compositeur et réalisateur français",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/6/69/Orelsan_au_Beauregard_Festival_2026.jpg/250px-Orelsan_au_Beauregard_Festival_2026.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/orelsan",
                   "https://www.youtube.com/@orelsan"),
            Groupe(16, "Nekfeu", "contact@nekfeu.fr",
                   "Rappeur français membre de 1995 et du S-Crew",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/1c/Nekfeu_avp.jpg/250px-Nekfeu_avp.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/neklefennec",
                   "https://www.youtube.com/@Nekfeu"),
            Groupe(17, "Damso", "contact@damso.com",
                   "Rappeur et auteur-compositeur belgo-congolais",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/92/Damso_en_concert_en_2026.jpg/250px-Damso_en_concert_en_2026.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/thedamso",
                   "https://www.youtube.com/@Damso"),
            Groupe(18, "PNL", "contact@pnl-music.com",
                   "Duo de cloud rap français originaire des Tarterêts",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/2/25/PNL_%28Peace_N%E2%80%99_Lov%C3%A9s%29_%2716_concert.jpg/250px-PNL_%28Peace_N%E2%80%99_Lov%C3%A9s%29_%2716_concert.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/pnlmusic",
                   "https://www.youtube.com/@PNLMusic"),
            Groupe(19, "Ninho", "contact@ninho.fr",
                   "Rappeur français aux multiples certifications",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/01/Festival_des_Vieilles_Charrues_2022_-_Ninho_-_041.jpg/250px-Festival_des_Vieilles_Charrues_2022_-_Ninho_-_041.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/ninhosdt",
                   "https://www.youtube.com/@Ninho"),
            Groupe(20, "Kendrick Lamar", "contact@kendricklamar.com",
                   "Rappeur américain lauréat du prix Pulitzer",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/32/Pulitzer2018-portraits-kendrick-lamar.jpg/330px-Pulitzer2018-portraits-kendrick-lamar.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/kendricklamar",
                   "https://www.youtube.com/@kendricklamar"),
            Groupe(21, "Travis Scott", "contact@travisscott.com",
                   "Rappeur et producteur américain de trap",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3f/TravisScott-byPhilipRomano.jpg/250px-TravisScott-byPhilipRomano.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/travisscott",
                   "https://www.youtube.com/@TravisScottXX"),
            Groupe(22, "IAM", "contact@iam.tm.fr",
                   "Groupe mythique du hip-hop français originaire de Marseille",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a4/IAM_-_F%C3%AAte_de_l%27Humanit%C3%A9_2014_-_003.jpg/330px-IAM_-_F%C3%AAte_de_l%27Humanit%C3%A9_2014_-_003.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/iam.officiel",
                   "https://www.youtube.com/@IAMofficiel"),
            Groupe(23, "Arctic Monkeys", "info@arcticmonkeys.com",
                   "Groupe britannique de rock indépendant et alternatif",
                   "",
                   "https://instagram.com/arcticmonkeys",
                   "https://www.youtube.com/@arcticmonkeys"),
            Groupe(24, "Muse", "contact@muse.mu",
                   "Trio anglais de rock alternatif et rock progressif",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/be/Muse_Live_at_Alcatraz%2C_Milan_%28October_26%2C_2022%29.jpg/250px-Muse_Live_at_Alcatraz%2C_Milan_%28October_26%2C_2022%29.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/muse",
                   "https://www.youtube.com/@muse"),
            Groupe(25, "Radiohead", "contact@radiohead.com",
                   "Groupe britannique majeur du rock alternatif et expérimental",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a1/RadioheadO2211125_composite.jpg/330px-RadioheadO2211125_composite.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/radiohead",
                   "https://www.youtube.com/@Radiohead"),
            Groupe(26, "Tame Impala", "contact@tameimpala.com",
                   "Projet australien de rock psychédélique de Kevin Parker",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/13/Tame_Impala_at_Flow_Festival_Helsinki_Aug_10_2019_-24.jpg/330px-Tame_Impala_at_Flow_Festival_Helsinki_Aug_10_2019_-24.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/tameimpala",
                   "https://www.youtube.com/@tameimpala"),
            Groupe(27, "Phoenix", "contact@wearephoenix.com",
                   "Groupe français d'indie pop et rock alternatif",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/30/Phoenix%2C_%E2%80%9CAlpha_Zulu_Tour%E2%80%9D%2C_29_November_2022%2C_Olympia%2C_Paris%2C_France_%2829-11-2022%29_%C2%B7_%C2%A9_Danilo_Sam%C3%A0.jpg/250px-Phoenix%2C_%E2%80%9CAlpha_Zulu_Tour%E2%80%9D%2C_29_November_2022%2C_Olympia%2C_Paris%2C_France_%2829-11-2022%29_%C2%B7_%C2%A9_Danilo_Sam%C3%A0.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/wearephoenix",
                   "https://www.youtube.com/@wearephoenix"),
            Groupe(28, "Shaka Ponk", "contact@shakaponk.com",
                   "Groupe français de rock électronique et punk énergique",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ae/NDLE2023ShakaPonk_9.jpg/250px-NDLE2023ShakaPonk_9.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/shakaponk",
                   "https://www.youtube.com/@shakaponk"),
            Groupe(29, "Indochine", "contact@indo.fr",
                   "Groupe historique du rock et de la new wave française",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/04/Indochine-Meteor-1.jpg/250px-Indochine-Meteor-1.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/indochineofficiel",
                   "https://www.youtube.com/@indochine"),
            Groupe(30, "Gojira", "contact@gojira-music.com",
                   "Groupe français de groove et death metal technique",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ae/Gojira_Hellfest_2022.jpg/330px-Gojira_Hellfest_2022.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/gojiraofficial",
                   "https://www.youtube.com/@gojira"),
            Groupe(31, "Metallica", "info@metallica.com",
                   "Quatuor américain légendaire de thrash et heavy metal",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/81/Metallica_March_2024.jpg/330px-Metallica_March_2024.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/metallica",
                   "https://www.youtube.com/@metallica"),
            Groupe(32, "Rammstein", "info@rammstein.de",
                   "Groupe allemand de metal industriel aux shows pyrotechniques",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/38/Rammstein_aux_Ar%C3%A8nes_de_N%C3%AEmes_le_13_juillet_2017.jpg/330px-Rammstein_aux_Ar%C3%A8nes_de_N%C3%AEmes_le_13_juillet_2017.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/rammsteinofficial",
                   "https://www.youtube.com/@RammsteinOfficial"),
            Groupe(33, "System of a Down", "contact@systemofadown.com",
                   "Groupe arméno-américain de metal alternatif",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b5/SOADJONESBEACH.jpg/330px-SOADJONESBEACH.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/systemofadown",
                   "https://www.youtube.com/@systemofadown"),
            Groupe(34, "Slipknot", "contact@slipknot1.com",
                   "Collectif américain de nu metal masqué",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/7c/Slipknot_%40_Claremont_Showgrounds.jpg/330px-Slipknot_%40_Claremont_Showgrounds.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/slipknot",
                   "https://www.youtube.com/@slipknot"),
            Groupe(35, "Linkin Park", "contact@linkinPark.com",
                   "Groupe américain de rock alternatif",
                   "https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d8/Linkin_Park_-_From_Zero_Lead_Press_Photo_-_James_Minchin_III.jpg/330px-Linkin_Park_-_From_Zero_Lead_Press_Photo_-_James_Minchin_III.jpg?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail",
                   "https://instagram.com/linkinpark",
                   "https://www.youtube.com/@linkinpark")
        ]

        try:
            db.session.add_all(liste_groupes)
            db.session.commit()
            print(f"{len(liste_groupes)} groupes ont été insérés dans la BD.")
        except Exception as e:
            db.session.rollback()
            print("Erreur lors de l'insertion des groupes :", e)

def inserer_membres():
      with app.app_context():
            db.session.execute(delete(Membre))
            db.session.commit()
            if db.session.get(Membre, 1) is not None:
                print("Le membre Jean Fils (id=1) existe deja")
            else:
                membre = Membre(1, 'Fils', 'Jean', 'Synthétiseur / Boite à rythmes')
                db.session.add(membre)
                db.session.commit()
                print("Jean Fils ajouté à la BD")

            if db.session.get(Membre, 2) is not None:
                print("Le membre Mikael Jacquesson (id=2) existe deja")
            else:
                membre = Membre(2, 'Jacquesson', 'Mikael', 'Synthesisizer / Modular FX')
                db.session.add(membre)
                db.session.commit()
                print("Mikael Jacquesson ajouté à la BD")

            if db.session.get(Membre, 3) is not None:
                print("Le membre Xin Yang (id=3) existe deja")
            else:
                membre = Membre(3, 'Yang', 'Xin', 'Basse / Sampler')
                db.session.add(membre)
                db.session.commit()
                print("Xin Yang ajouté à la BD")

            if db.session.get(Membre, 4) is not None:
                print("Le membre Sacha DeBourgPalette (id=4) existe deja")
            else:
                membre = Membre(4, 'DeBourgPalette', 'Sacha', 'Batterie électronique')
                db.session.add(membre)
                db.session.commit()
                print("Sacha DeBourgPalette ajouté à la BD")

            if db.session.get(Membre, 5) is not None:
                print("Le membre Alvin Chipmunks (id=5) existe deja")
            else:
                membre = Membre(5, 'Chipmunks', 'Alvin', 'Guitare principale / Chant')
                db.session.add(membre)
                db.session.commit()
                print("Alvin Chipmunks ajouté à la BD")

            if db.session.get(Membre, 6) is not None:
                print("Le membre Simon Chipmunks (id=6) existe deja")
            else:
                membre = Membre(6, 'Chipmunks', 'Simon', 'Basse / Voix')
                db.session.add(membre)
                db.session.commit()
                print("Simon Chipmunks ajouté à la BD")

            if db.session.get(Membre, 7) is not None:
                print("Le membre Theodore Chipmunks (id=7) existe deja")
            else:
                membre = Membre(7, 'Chipmunks', 'Theodore', 'Batterie / Voix')
                db.session.add(membre)
                db.session.commit()
                print("Theodore Chipmunks ajouté à la BD")
            if db.session.get(Membre, 8) is not None:
                print("Le membre Marius Trius (id=8) existe deja")
            else:
                membre = Membre(8, 'Trius', 'Marius', 'Chant / MC')
                db.session.add(membre)
                db.session.commit()
                print("Marius Trius ajouté à la BD")
            if db.session.get(Membre, 9) is not None:
                print("Le membre Arthus Maximus (id=9) existe deja")
            else:
                membre = Membre(9, 'Maximus', 'Arthus', 'DJ / Platines')
                db.session.add(membre)
                db.session.commit()
                print("Arthus Maximus ajouté à la BD")

def inserer_appartenir():
     with app.app_context():
          db.session.execute(delete(Appartenir))
          db.session.commit()
          appartenir1 = Appartenir(1,1)
          appartenir2 = Appartenir(2,1)
          appartenir3 = Appartenir(3,3)
          appartenir4 = Appartenir(4,3)
          appartenir5 = Appartenir(5,4)
          appartenir6 = Appartenir(6,4)
          appartenir7 = Appartenir(7,4)
          appartenir8 = Appartenir(8,2)
          appartenir9 = Appartenir(9,2)
          try:
              db.session.add(appartenir1)
              db.session.add(appartenir2)
              db.session.add(appartenir3)
              db.session.add(appartenir4)
              db.session.add(appartenir5)
              db.session.add(appartenir6)
              db.session.add(appartenir7)
              db.session.add(appartenir8)
              db.session.add(appartenir9)
              db.session.commit()
          except Exception as e:
              db.session.rollback()
              print("Erreur lors de l'insertion des appartenirs : ", e)
          print("Tout les appartenirs ont été implémentés dans la BD")

def ajout_utilisateur():
     with app.app_context():
          db.session.execute(delete(Utilisateur))
          db.session.commit()
          utilisateur1 = Utilisateur('raphael.lebihan37@gmail.com', sha256('mdp1234'.encode()).hexdigest(), 1)
          utilisateur2 = Utilisateur('evan.fevrier1310@gmail.com', sha256('mdp1234'.encode()).hexdigest(), 1)
          utilisateur3 = Utilisateur('esuscrouet@gmail.com', sha256('mdp1234'.encode()).hexdigest(), 1)
          utilisateur4= Utilisateur('benoit.desard.sco@gmail.com', sha256('mdp1234'.encode()).hexdigest(), 1)
          utilisateur5= Utilisateur('organisateur', sha256('mdp1234'.encode()).hexdigest(), 2)
          utilisateur6= Utilisateur('groupe', sha256('mdp1234'.encode()).hexdigest(), 3)
          utilisateur7= Utilisateur('utilisateur', sha256('mdp1234'.encode()).hexdigest(), 4)
          utilisateur8= Utilisateur('user', sha256('mdp1234'.encode()).hexdigest(), 4)
          utilisateur9= Utilisateur('EsusBeat', sha256('mdp1234'.encode()).hexdigest(), 3)
          utilisateur10= Utilisateur('Benoisette', sha256('mdp1234'.encode()).hexdigest(), 3)
          utilisateur11= Utilisateur('ElectroEVan', sha256('mdp1234'.encode()).hexdigest(), 3)
          utilisateur12= Utilisateur('CybeRaph', sha256('mdp1234'.encode()).hexdigest(), 3)
          try:
               db.session.add(utilisateur1)
               db.session.add(utilisateur2)
               db.session.add(utilisateur3)
               db.session.add(utilisateur4)
               db.session.add(utilisateur5)
               db.session.add(utilisateur6)
               db.session.add(utilisateur7)
               db.session.add(utilisateur8)
               db.session.add(utilisateur9)
               db.session.add(utilisateur10)
               db.session.add(utilisateur11)
               db.session.add(utilisateur12)
               db.session.commit()
          except Exception as e:
               db.session.rollback()
               print("Erreur lors de l'insertion des utilisateurs : ", e)
          print("Tout les utilisateurs ont été implémentés dans la BD")

def ajout_role():
     with app.app_context():
          db.session.execute(delete(Role))
          db.session.commit()
          role1 = Role(1, 'Administrateur')
          role2 = Role(2, 'Organisateur')
          role3 = Role(3, 'Groupe')
          role4 = Role(4, 'Utilisateur')
          try:
               db.session.add(role1)
               db.session.add(role2)
               db.session.add(role3)
               db.session.add(role4)
               db.session.commit()
          except Exception as e:
               db.session.rollback()
               print("Erreur lors de l'insertion des rôles : ", e)
          print("Tout les rôles ont été implémentés dans la BD")

def ajout_festival():
     with app.app_context():
          db.session.execute(delete(Festival))
          db.session.commit()
          festival1 = Festival(1, 'Festival de linformatique', date(2026, 11, 17), date(2026, 11, 20), 750, 35.50, 'https://img.freepik.com/premium-photo/melody-mirage-vibrant-outdoor-festival-scene_902820-41479.jpg?w=2000')
          festival2 = Festival(2, 'Festival de la musique', date(2026, 12, 1), date(2026, 12, 3), 1000, 40.00, 'https://img.freepik.com/premium-photo/festival-scene-sunset-with-stage-lit-up-crowd-enjoying-music_35691-76741.jpg?w=2000')
          festival3 = Festival(3, 'Festival de la gastronomie', date(2026, 12, 10), date(2026, 12, 12), 500, 30.00, 'https://images.stockcake.com/public/6/b/3/6b3141d8-ad81-4552-bf58-3dee98dbd2b0_large/vibrant-music-festival-stockcake.jpg')
          festival4 = Festival(4, 'Festival de la culture', date(2026, 11, 19), date(2026, 11, 20), 300, 25.00, 'https://img.freepik.com/premium-photo/festival-scene-sunset-with-stage-lit-up-crowd-enjoying-music_35691-76741.jpg?w=2000')
          try:
               db.session.add(festival1)
               db.session.add(festival2)
               db.session.add(festival3)
               db.session.add(festival4)
               db.session.commit()
          except Exception as e:
               db.session.rollback()
               print("Erreur lors de l'insertion des festivals : ", e)
          print("Tout les festivals ont été implémentés dans la BD")

def ajout_hebergement():
     with app.app_context():
          db.session.execute(delete(Hebergement))
          db.session.commit()
          hebergement1 = Hebergement(1, 'Villa Orleans', '123 Rue de la richesse', 10)
          hebergement2 = Hebergement(2, 'Studio musique Orleans', '456 Avenue de la Musique', 5)
          hebergement3 = Hebergement(3, 'Chambre d\'hôte Orleans', '789 Boulevard de la Gastronomie', 8)
          hebergement4 = Hebergement(4, 'Appartement Orleans', '321 Rue de la Ville', 6)
          try:
               db.session.add(hebergement1)
               db.session.add(hebergement2)
               db.session.add(hebergement3)
               db.session.add(hebergement4)
               db.session.commit()
          except Exception as e:
               db.session.rollback()
               print("Erreur lors de l'insertion des hébergements : ", e)
          print("Tout les hébergements ont été implémentés dans la BD")

def ajout_habiter():
     with app.app_context():
          db.session.execute(delete(habiter))
          db.session.add_all([
               habiter(1, 1, date(2026, 11, 17)),
               habiter(1, 1, date(2026, 11, 18)),
               habiter(2, 2, date(2026, 12, 1)),
               habiter(2, 2, date(2026, 12, 2)),
               habiter(3, 3, date(2026, 12, 10)),
               habiter(3, 3, date(2026, 12, 11)),
               habiter(4, 4, date(2026, 11, 19)),
          ])
          db.session.commit()
          print("Toutes les lignes habiter ont été implémentées dans la BD")

def ajout_participer():
     with app.app_context():
          db.session.execute(delete(Participer))
          db.session.commit()
          participer1 = Participer(1, 1, datetime(2026, 11, 17, 18, 0), datetime(2026, 11, 19, 0, 0))
          participer2 = Participer(2, 2, datetime(2026, 12, 1, 20, 0), datetime(2026, 12, 3, 1, 0))
          participer3 = Participer(3, 3, datetime(2026, 12, 10, 19, 0), datetime(2026, 12, 12, 1, 0))
          participer4 = Participer(1, 4, datetime(2026, 11, 19, 21, 0), datetime(2026, 11, 20, 2, 0))
          try:
               db.session.add(participer1)
               db.session.add(participer2)
               db.session.add(participer3)
               db.session.add(participer4)
               db.session.commit()
          except Exception as e:
               db.session.rollback()
               print("Erreur lors de l'insertion des participer : ", e)
          print("Tout les participer ont été implémentés dans la BD")

def ajout_lieu():
     with app.app_context():
          db.session.execute(delete(Lieu))
          db.session.commit()
          lieu1 = Lieu(1, 'Salle de concert Orleans 24 rue de la musique', 1000)
          lieu2 = Lieu(2, 'Salle métal fusions Orleans 12 rue de la gastronomie', 500)
          lieu3 = Lieu(3, '78 rue de Kairi', 1000)
          try:
               db.session.add(lieu1)
               db.session.add(lieu2)
               db.session.add(lieu3)
               db.session.commit()
          except Exception as e:
               db.session.rollback()
               print("Erreur lors de l'insertion des lieux : ", e)
          print("Tout les lieux ont été implémentés dans la BD")

def ajout_evenement():
     with app.app_context():
          db.session.execute(delete(Evenement))
          db.session.commit()
          evenement1 = Evenement(1,'Rencontre Fan',datetime(2026, 11, 17, 18, 0), time(2, 0), False, True, True, 1)
          evenement2 = Evenement(2,'Concert ElectroEVan',datetime(2026, 11, 18, 20, 0), time(4, 0), False, True, True, 1)
          evenement3 = Evenement(3,'Concert de clôture électronique',datetime(2026, 11, 19, 22, 0), time(2, 0), False, True, True, 3)
          evenement4 = Evenement(4,'Concert privé',datetime(2026, 12, 1, 20, 0), time(2, 0), False, True, True, 2)
          evenement5 = Evenement(5,'Battle Hip-hop',datetime(2026, 12, 2, 15, 0), time(3, 0), False, True, True, 2)
          evenement6 = Evenement(6,'Showcase de clôture',datetime(2026, 12, 2, 20, 0), time(4, 0), False, True, True, 2)
          evenement7 = Evenement(7,'Dégustation en musique',datetime(2026, 12, 10, 20, 0), time(3, 0), False, True, True, 3)
          evenement8 = Evenement(8,'Concert acoustique',datetime(2026, 12, 11, 15, 0), time(3, 0), False, True, True, 3)
          evenement9 = Evenement(9,'Clôture gastronomique en musique',datetime(2026, 12, 11, 20, 0), time(4, 0), False, True, True, 3)
          try:
               db.session.add(evenement1)
               db.session.add(evenement2)
               db.session.add(evenement3)
               db.session.add(evenement4)
               db.session.add(evenement5)
               db.session.add(evenement6)
               db.session.add(evenement7)
               db.session.add(evenement8)
               db.session.add(evenement9)
               db.session.commit()
          except Exception as e:
               db.session.rollback()
               print("Erreur lors de l'insertion des événements : ", e)
          print("Tout les événements ont été implémentés dans la BD")

def ajout_seProduire():
     with app.app_context():
        db.session.execute(delete(Se_produire))
        db.session.commit()
        se_produire1 = Se_produire(1, 1, time(1, 0), time(0, 30))
        se_produire2 = Se_produire(1, 2, time(1, 0), time(0, 30))
        se_produire3 = Se_produire(4, 3, time(1, 0), time(0, 30))
        se_produire4 = Se_produire(2, 4, time(1, 0), time(0, 30))
        se_produire5 = Se_produire(2, 5, time(1, 0), time(0, 30))
        se_produire6 = Se_produire(2, 6, time(1, 0), time(0, 30))
        se_produire7 = Se_produire(3, 7, time(1, 0), time(0, 30))
        se_produire8 = Se_produire(3, 8, time(1, 0), time(0, 30))
        se_produire9 = Se_produire(3, 9, time(1, 0), time(0, 30))
        try:
            db.session.add(se_produire1)
            db.session.add(se_produire2)
            db.session.add(se_produire3)
            db.session.add(se_produire4)
            db.session.add(se_produire5)
            db.session.add(se_produire6)
            db.session.add(se_produire7)
            db.session.add(se_produire8)
            db.session.add(se_produire9)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print("Erreur lors de l'insertion des se_produire : ", e)
        print("Tout les se_produire ont été implémentés dans la BD")

def ajout_seDerouler():
     with app.app_context():
        db.session.execute(delete(Se_derouler))
        db.session.commit()
        se_derouler1 = Se_derouler(1, 1)
        se_derouler2 = Se_derouler(2, 1)
        se_derouler3 = Se_derouler(3, 1)
        se_derouler4 = Se_derouler(4, 2)
        se_derouler5 = Se_derouler(5, 2)
        se_derouler6 = Se_derouler(6, 2)
        se_derouler7 = Se_derouler(7, 3)
        se_derouler8 = Se_derouler(8, 3)
        se_derouler9 = Se_derouler(9, 3)
        try:
            db.session.add(se_derouler1)
            db.session.add(se_derouler2)
            db.session.add(se_derouler3)
            db.session.add(se_derouler4)
            db.session.add(se_derouler5)
            db.session.add(se_derouler6)
            db.session.add(se_derouler7)
            db.session.add(se_derouler8)
            db.session.add(se_derouler9)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print("Erreur lors de l'insertion des se_derouler : ", e)
        print("Tout les se_derouler ont été implémentés dans la BD")

def ajout_style_musical():
    with app.app_context():
        db.session.execute(delete(AVOIR_TYPE))
        db.session.execute(delete(Style_musical))
        db.session.commit()

        styles = [
            Style_musical(1, 'Musique électronique'),
            Style_musical(2, 'Techno'),
            Style_musical(3, 'IDM'),
            Style_musical(4, 'Rap'),
            Style_musical(5, 'Hip-hop'),
            Style_musical(6, 'Musique alternative'),
            Style_musical(7, 'Musique metal'),
            Style_musical(8, 'Rock'),
            Style_musical(9, 'Hard Rock'),
            Style_musical(10, 'French Touch')
        ]

        styles[1].id_style_parent = 1
        styles[2].id_style_parent = 1
        styles[9].id_style_parent = 1
        styles[4].id_style_parent = 4
        styles[5].id_style_parent = 8
        styles[6].id_style_parent = 8
        styles[8].id_style_parent = 8

        db.session.add_all(styles)
        db.session.commit()
        print("Tous les styles musicaux ont été implémentés dans la BD")


def ajout_avoir_type():
    with app.app_context():
        db.session.execute(delete(AVOIR_TYPE))
        db.session.commit()

        associations = [
            AVOIR_TYPE(1, 2), AVOIR_TYPE(1, 3),
            AVOIR_TYPE(2, 5),
            AVOIR_TYPE(3, 1), AVOIR_TYPE(3, 3),
            AVOIR_TYPE(4, 6),
            AVOIR_TYPE(5, 1), AVOIR_TYPE(5, 10),
            AVOIR_TYPE(6, 10), AVOIR_TYPE(6, 8),
            AVOIR_TYPE(7, 3), AVOIR_TYPE(7, 1),
            AVOIR_TYPE(8, 2),
            AVOIR_TYPE(9, 2),
            AVOIR_TYPE(10, 2),
            AVOIR_TYPE(11, 1), AVOIR_TYPE(11, 10),
            AVOIR_TYPE(12, 2),
            AVOIR_TYPE(13, 2), AVOIR_TYPE(13, 1),
            AVOIR_TYPE(14, 1), AVOIR_TYPE(14, 3),
            AVOIR_TYPE(15, 4), AVOIR_TYPE(15, 5),
            AVOIR_TYPE(16, 4), AVOIR_TYPE(16, 5),
            AVOIR_TYPE(17, 4),
            AVOIR_TYPE(18, 4),
            AVOIR_TYPE(19, 4),
            AVOIR_TYPE(20, 4), AVOIR_TYPE(20, 5),
            AVOIR_TYPE(21, 4), AVOIR_TYPE(21, 5),
            AVOIR_TYPE(22, 5),
            AVOIR_TYPE(23, 8), AVOIR_TYPE(23, 6),
            AVOIR_TYPE(24, 8), AVOIR_TYPE(24, 6), 
            AVOIR_TYPE(25, 6), AVOIR_TYPE(25, 3),
            AVOIR_TYPE(26, 6), AVOIR_TYPE(26, 8),
            AVOIR_TYPE(27, 6),
            AVOIR_TYPE(28, 8), AVOIR_TYPE(28, 1),
            AVOIR_TYPE(29, 8),
            AVOIR_TYPE(35, 8),
            AVOIR_TYPE(30, 7),
            AVOIR_TYPE(31, 7), AVOIR_TYPE(31, 9),
            AVOIR_TYPE(32, 7), AVOIR_TYPE(32, 9),
            AVOIR_TYPE(33, 7), AVOIR_TYPE(33, 6),
            AVOIR_TYPE(34, 7)
        ]

        db.session.add_all(associations)
        db.session.commit()
        print("Toutes les associations de styles ont été implémentées dans la BD")

def ajout_gerer():
     with app.app_context():
        db.session.execute(delete(Gerer))
        db.session.commit()

        gerer1 = Gerer(1, 'ElectroEVan')
        gerer2 = Gerer(2, 'EsusBeat')
        gerer3 = Gerer(3,'CybeRaph')
        gerer4 = Gerer(4, 'Benoisette')

        try:
            db.session.add(gerer1)
            db.session.add(gerer2)
            db.session.add(gerer3)
            db.session.add(gerer4)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print("Erreur lors de l'insertion des gestionnaires : ", e)
        print("Tous les gestionnaires ont été implémentés dans la BD")

def ajout_organiser():
    with app.app_context():
        db.session.execute(delete(Organiser))
        db.session.commit()

        organiser1 = Organiser(1, 'raphael.lebihan37@gmail.com')
        organiser2 = Organiser(2, 'evan.fevrier1310@gmail.com')
        organiser3 = Organiser(3, 'benoit.desard.sco@gmail.com')
        organiser4 = Organiser(1, 'organisateur')
        organiser5 = Organiser(2, 'organisateur')
        organiser6 = Organiser(3, 'organisateur')

        try:
            db.session.add(organiser1)
            db.session.add(organiser2)
            db.session.add(organiser3)
            db.session.add(organiser4)
            db.session.add(organiser5)
            db.session.add(organiser6)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print("Erreur lors de l'insertion des organisateurs : ", e)
        print("Tous les organisateurs ont été implémentés dans la BD")

if __name__ == "__main__":
    with app.app_context():
        Base.metadata.drop_all(db.engine)
        Base.metadata.create_all(db.engine)
    inserer_groupe()
    inserer_membres()
    inserer_appartenir()
    ajout_role()
    ajout_utilisateur()
    ajout_festival()
    ajout_hebergement()
    ajout_habiter()
    ajout_participer()
    ajout_lieu()
    ajout_evenement()
    ajout_seProduire()
    ajout_seDerouler()
    ajout_style_musical()
    ajout_avoir_type()
    ajout_gerer()
    ajout_organiser()