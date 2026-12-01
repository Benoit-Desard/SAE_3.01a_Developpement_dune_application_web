from hashlib import sha256

from app import app, db
from app.models import *
from datetime import date, datetime, time
from sqlalchemy import delete


def inserer_groupe():
    with app.app_context():
        db.session.execute(delete(Groupe))
        db.session.commit()
        if db.session.get(Groupe, 1) is not None:
            print("Le groupe ElectroEVan (id=1) existe deja.")
        else:
            groupe = Groupe(1,"ElectroEVan","contact@electroevan.com",
                        "Duo techno / IDM proposant un live hypnotique",
                        "https://electro-news.eu/wp-content/uploads/2025/10/symphony-2.jpg",
                        "https://instagram.com/electroEVan",
                        "https://youtube.com/watch?v=live1")
            db.session.add(groupe)
            db.session.commit()
            print("ElectroEVan dans la BD")

        if db.session.get(Groupe, 2) is not None:
                    print("Le groupe EsusBeats (id=2) existe deja.")
        else:
            groupeEsusBeats = Groupe(2,"EsusBeats","contact@esusbeats.com",
                                             "Rappeur et producteur de musique urbaine",
                                             "https://img.20mn.fr/7E_1TPkzR8mtEfXeYVpCyA/1444x920_groupe-rap-nimes-vso",
                                             "https://instagram.com/esusbeats",
                                             "https://youtube.com/watch?v=live2")
            db.session.add(groupeEsusBeats)
            db.session.commit()
            print("EsusBeats dans la BD")

        if db.session.get(Groupe, 3) is not None:
                    print("Le groupe CybeRaph (id=3) existe deja.")
        else:
            groupeCybeRaph = Groupe(3,"CybeRaph","contact@cyberaph.com",
                                            "Groupe de musique électronique",
                                            "https://image.jimcdn.com/app/cms/image/transf/dimension=1920x10000:format=jpg/path/s1809a01220d23193/image/i3cdfd7f10400dc3f/version/1775048283/performer-transformers-d%C3%A9ambule-dans-votre-ville-pour-votre-fete-communale-braderie-brocante-foire-salon-robot-fete-foraine-tourn%C3%A9e-promotionelle.jpg",
                                            "https://instagram.com/cyberaph",
                                            "https://youtube.com/watch?v=live3")
            db.session.add(groupeCybeRaph)
            db.session.commit()
            print("CybeRaph dans la BD")

        if db.session.get(Groupe, 4) is not None:
                    print("Le groupe The Benoisette Company (id=4) existe deja.")
        else:
            groupeTheBenoisetteCompany = Groupe(4,"The Benoisette Company","contact@thebenoisettecompany.com",
                                                         "Groupe de musique alternative",
                                                         "https://cdn-images.dzcdn.net/images/artist/b87ca1652ac394f31fa6ec00d1490fc6/1900x1900-000000-81-0-0.jpg",
                                                         "https://instagram.com/thebenoisettecompany",
                                                         "https://youtube.com/watch?v=live4")
            db.session.add(groupeTheBenoisetteCompany)
            db.session.commit()
            print("The Benoisette Company dans la BD")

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
          try:
               db.session.add(utilisateur1)
               db.session.add(utilisateur2)
               db.session.add(utilisateur3)
               db.session.add(utilisateur4)
               db.session.add(utilisateur5)
               db.session.add(utilisateur6)
               db.session.add(utilisateur7)
               db.session.add(utilisateur8)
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
          db.session.commit()
          habiter1 = habiter(1, 1)
          habiter2 = habiter(2, 2)
          habiter3 = habiter(3, 3)
          habiter4 = habiter(4, 4)
          try:
               db.session.add(habiter1)
               db.session.add(habiter2)
               db.session.add(habiter3)
               db.session.add(habiter4)
               db.session.commit()
          except Exception as e:
               db.session.rollback()
               print("Erreur lors de l'insertion des habiter : ", e)
          print("Tout les habiter ont été implémentés dans la BD")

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

        style1 = Style_musical(1, 'Musique électronique')
        style2 = Style_musical(2, 'Techno')
        style3 = Style_musical(3, 'IDM')
        style4 = Style_musical(4, 'Rap')
        style5 = Style_musical(5, 'Hip-hop')
        style6 = Style_musical(6, 'Musique alternative')
        style7 = Style_musical(7, 'Musique metal')

        style2.id_style_parent = style1.id_style_musical
        style3.id_style_parent = style1.id_style_musical
        style5.id_style_parent = style4.id_style_musical
        style7.id_style_parent = style6.id_style_musical

        try:
            db.session.add(style1)
            db.session.add(style2)
            db.session.add(style3)
            db.session.add(style4)
            db.session.add(style5)
            db.session.add(style6)
            db.session.add(style7)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print("Erreur lors de l'insertion des styles musicaux : ", e)
        print("Tous les styles musicaux ont été implémentés dans la BD")

def ajout_avoir_type():
    with app.app_context():
        db.session.execute(delete(AVOIR_TYPE))
        db.session.commit()

        avoir_type1 = AVOIR_TYPE(1, 2)
        avoir_type2 = AVOIR_TYPE(1, 3)
        avoir_type3 = AVOIR_TYPE(2, 5)
        avoir_type4 = AVOIR_TYPE(3, 1)
        avoir_type5 = AVOIR_TYPE(3, 3)
        avoir_type6 = AVOIR_TYPE(4, 6)

        try:
            db.session.add(avoir_type1)
            db.session.add(avoir_type2)
            db.session.add(avoir_type3)
            db.session.add(avoir_type4)
            db.session.add(avoir_type5)
            db.session.add(avoir_type6)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print("Erreur lors de l'insertion des associations de styles : ", e)
        print("Toutes les associations de styles ont été implémentées dans la BD")

def ajout_gerer():
     with app.app_context():
        db.session.execute(delete(Gerer))
        db.session.commit()

        gerer1 = Gerer(3, 'raphael.lebihan37@gmail.com')
        gerer2 = Gerer(1, 'evan.fevrier1310@gmail.com')
        gerer3 = Gerer(2, 'esuscrouet@gmail.com')
        gerer4 = Gerer(4, 'benoit.desard.sco@gmail.com')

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