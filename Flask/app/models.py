from .app import db, login_manager
from flask_login import UserMixin
from sqlalchemy import Boolean, DateTime, create_engine
from sqlalchemy import Column, Integer, Text, Date
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql.schema import ForeignKey
from sqlalchemy import func
import time
from datetime import date
from sqlalchemy.orm import registry

mapper_registry = registry()
Base = mapper_registry.generate_base()
from sqlalchemy import select
from sqlalchemy.orm import Session


class User(db.Model, UserMixin):
    Login = db.Column(db.String(50), primary_key=True)
    Password = db.Column(db.String(64))

    def get_id(self):
        return self.Login


@login_manager.user_loader
def load_user(username):
    return db.session.get(User, username)

class Groupe(Base):
    __tablename__ = 'Groupe'
    id_groupe = Column(Integer, primary_key=True)
    nom_groupe = Column(Text)
    email_groupe = Column(Text)
    description_groupe = Column(Text)
    photos_groupe = Column(Text)
    lien_reseaux_grp = Column(Text)
    lien_videos_grp = Column(Text)
    appartenances = relationship("Appartenir", back_populates="groupe")
    habiter = relationship("habiter", back_populates="groupe")
    participer = relationship("Participer", back_populates="groupe")
    se_produire = relationship("Se_Produire", back_populates="groupe")

    def __init__(self, id_groupe, nom_groupe, email_groupe, description_groupe, photos_groupe, lien_reseaux_grp, lien_videos_grp):
        self.id_groupe = id_groupe
        self.nom_groupe = nom_groupe
        self.email_groupe = email_groupe
        self.description_groupe = description_groupe
        self.photos_groupe = photos_groupe
        self.lien_reseaux_grp = lien_reseaux_grp
        self.lien_videos_grp = lien_videos_grp

    def __str__(self):
        res = str(self.id_groupe) + ' - ' + self.nom_groupe + ' - ' + self.email_groupe + ' - ' + self.description_groupe + ' - ' + self.photos_groupe + ' - ' + self.lien_reseaux_grp + ' - ' + self.lien_videos_grp + ''
        return res

class Membre(Base):
    __tablename__ = 'Membre'
    id_membre = Column(Integer, primary_key=True)
    nom_membre = Column(Text)
    prenom_membre = Column(Text)
    instrument_membre = Column(Text)
    appartenances = relationship("Appartenir", back_populates="membre")

    def __init__(self, id_membre, nom_membre, prenom_membre, instrument_membre):
        self.id_membre = id_membre
        self.nom_membre = nom_membre
        self.prenom_membre = prenom_membre
        self.instrument_membre = instrument_membre

    def __str__(self):
        return f"{self.nom_membre} {self.prenom_membre} - {self.instrument_membre}"

class Appartenir(Base):
    __tablename__ = 'Appartenir'
    id_membre = Column(Integer, ForeignKey('Membre.id_membre'), primary_key=True)
    id_groupe = Column(Integer, ForeignKey('Groupe.id_groupe'), primary_key=True)
    groupe = relationship("Groupe", back_populates="appartenances")
    membre = relationship("Membre", back_populates="appartenances")

    def __init__(self, id_membre, id_groupe):
        self.id_membre = id_membre
        self.id_groupe = id_groupe

    def __str__(self):
        return f"Appartenir: {self.id_membre} - {self.id_groupe}"

class Hebergement(Base):
    __tablename__ = 'Hebergement'
    id_hebergement = Column(Integer, primary_key=True)
    nom_hebergement = Column(Text)
    capacite_max = Column(Integer)
    habiter = relationship("habiter", back_populates="hebergement")

    def __init__(self, id_hebergement, nom_hebergement, capacite_max):
        self.id_hebergement = id_hebergement
        self.nom_hebergement = nom_hebergement
        self.capacite_max = capacite_max

    def __str__(self):
        return f"{self.nom_hebergement} - Capacité: {self.capacite_max}"

class habiter(Base):
    __tablename__ = 'habiter'
    id_groupe = Column(Integer, ForeignKey('Groupe.id_groupe'), primary_key=True)
    id_hebergement = Column(Integer, ForeignKey('Hebergement.id_hebergement'), primary_key=True)
    groupe = relationship("Groupe", back_populates="habiter")
    hebergement = relationship("Hebergement", back_populates="habiter")

    def __init__(self, id_groupe, id_hebergement):
        self.id_groupe = id_groupe
        self.id_hebergement = id_hebergement

    def __str__(self):
        return f"habiter: {self.id_groupe} - {self.id_hebergement}"

class Festival(Base):
    __tablename__ = 'Festival'
    id_festival = Column(Integer, primary_key=True)
    nom_festival = Column(Text)
    date_debut_festival = Column(Date)
    date_fin_festival = Column(Date)
    nb_billet_max = Column(Integer)
    participer = relationship("Participer", back_populates="festival")

    def __init__(self, id_festival, nom_festival, date_debut_festival, date_fin_festival, nb_billet_max):
        self.id_festival = id_festival
        self.nom_festival = nom_festival
        self.date_debut_festival = date_debut_festival
        self.date_fin_festival = date_fin_festival
        self.nb_billet_max = nb_billet_max

    def __str__(self):
        return f"{self.nom_festival} - {self.date_debut_festival} to {self.date_fin_festival}"

class Participer(Base):
    __tablename__ = 'Participer'
    id_festival = Column(Integer, ForeignKey('Festival.id_festival'), primary_key=True)
    id_groupe = Column(Integer, ForeignKey('Groupe.id_groupe'), primary_key=True)
    date_heure_arrive_grp = Column(DateTime)
    date_heure_depart_grp = Column(DateTime)
    festival = relationship("Festival", back_populates="participer")
    groupe = relationship("Groupe", back_populates="participer")

    def __init__(self, id_festival, id_groupe, date_heure_arrive_grp, date_heure_depart_grp):
        self.id_festival = id_festival
        self.id_groupe = id_groupe
        self.date_heure_arrive_grp = date_heure_arrive_grp
        self.date_heure_depart_grp = date_heure_depart_grp

    def __str__(self):
        return f"Participer: {self.id_festival} - {self.id_groupe} - {self.date_heure_arrive_grp} - {self.date_heure_depart_grp}"

class Lieu(Base):
    __tablename__ = 'Lieu'
    id_lieu = Column(Integer, primary_key=True)
    nom_lieu = Column(Text)
    jauge_max = Column(Integer)
    evenement = relationship("Evenement", back_populates="lieu")

    def __init__(self, id_lieu, nom_lieu, jauge_max):
        self.id_lieu = id_lieu
        self.nom_lieu = nom_lieu
        self.jauge_max = jauge_max

    def __str__(self):
        return f"{self.nom_lieu} - Jauge: {self.jauge_max}"

class Evenement(Base):
    __tablename__ = 'Evenement'
    id_evenement = Column(Integer, primary_key=True)
    nom_evenement = Column(Text)
    date_debut_evenement = Column(Date)
    duree = Column(Integer)
    est_gratuit = Column(Boolean)
    necessite_preinscription = Column(Boolean)
    est_public = Column(Boolean)
    id_lieu = Column(Integer, ForeignKey('Lieu.id_lieu'))
    lieu = relationship("Lieu", back_populates="evenement")
    se_produire = relationship("Se_Produire", back_populates="evenement")

    def __init__(self, id_evenement, nom_evenement, date_debut_evenement, duree, est_gratuit, necessite_preinscription, est_public, id_lieu):
        self.id_evenement = id_evenement
        self.nom_evenement = nom_evenement
        self.date_debut_evenement = date_debut_evenement
        self.duree = duree
        self.est_gratuit = est_gratuit
        self.necessite_preinscription = necessite_preinscription
        self.est_public = est_public
        self.id_lieu = id_lieu

    def __str__(self):
        return f"{self.nom_evenement} - {self.date_debut_evenement}"

class Se_produire(Base):
    __tablename__ = 'Se_Produire'
    id_groupe = Column(Integer, ForeignKey('Groupe.id_groupe'), primary_key=True)
    id_evenement = Column(Integer , ForeignKey('Evenement.id_evenement'), primary_key=True)
    temps_montage = Column(Integer)
    temps_demontage = Column(Integer)
    groupe = relationship("Groupe", back_populates="se_produire")
    evenement = relationship("Evenement", back_populates="se_produire")

    def __init__(self, id_groupe, id_evenement, temps_montage, temps_demontage):
        self.id_groupe = id_groupe
        self.id_evenement = id_evenement
        self.temps_montage = temps_montage
        self.temps_demontage = temps_demontage

    def __str__(self):
        return f"Se_Produire: {self.id_groupe} - {self.id_evenement} - {self.temps_montage} - {self.temps_demontage}"