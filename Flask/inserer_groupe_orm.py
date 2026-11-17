from app import app, db
from app.models import Groupe, Membre, Appartenir, Utilisateur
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
          utilisateur1 = Utilisateur('raphael.lebihan37@gmail.com', 'mdp1234', 1)
          utilisateur2 = Utilisateur('evan.fevrier1310@gmail.com', 'mdp1234', 1)
          utilisateur3 = Utilisateur('esuscrouet@gmail.com', 'mdp1234', 1)
          utilisateur4= Utilisateur('benoit.desard.sco@gmail.com', 'mdp1234', 1)
          try:
               db.session.add(utilisateur1)
               db.session.add(utilisateur2)
               db.session.add(utilisateur3)
               db.session.add(utilisateur4)
               db.session.commit()
          except Exception as e:
               db.session.rollback()
               print("Erreur lors de l'insertion des utilisateurs : ", e)
          print("Tout les utilisateurs ont été implémentés dans la BD")


if __name__ == "__main__":
    inserer_groupe()
    inserer_membres()
    inserer_appartenir()
    ajout_utilisateur()
