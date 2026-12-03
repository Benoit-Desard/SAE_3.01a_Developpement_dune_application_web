from flask_login import UserMixin
from .app import db, login_manager
from sqlalchemy import VARCHAR, Boolean, Column, Date, DateTime, Integer, Numeric, Text, Time, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql.schema import ForeignKey
from sqlalchemy.orm import registry

mapper_registry = registry()
Base = mapper_registry.generate_base()

class Groupe(Base):
    __tablename__ = 'Groupe'
    id_groupe = Column(Integer, primary_key=True)
    nom_groupe = Column(Text)
    email_groupe = Column(Text)
    description_groupe = Column(VARCHAR(140))
    photos_groupe = Column(Text)
    lien_reseaux_grp = Column(Text)
    lien_videos_grp = Column(Text)
    appartenances = relationship("Appartenir", back_populates="groupe")
    habiter = relationship("habiter", back_populates="groupe")
    affectations_hebergement = relationship(
        "Affectation_Hebergement",
        back_populates="groupe",
        cascade="all, delete-orphan",
    )
    participer = relationship("Participer", back_populates="groupe")
    se_produire = relationship("Se_produire", back_populates="groupe")
    enregistrer_favoris = relationship("Enregistrer_favoris", back_populates="groupe")
    avoir_type = relationship("AVOIR_TYPE", back_populates="groupe")
    gerer = relationship("Gerer", back_populates="groupe")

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
    adresse_hebergement = Column(Text)
    capacite_max = Column(Integer)
    habiter = relationship("habiter", back_populates="hebergement", cascade="all, delete-orphan")
    affectations = relationship(
        "Affectation_Hebergement",
        back_populates="hebergement",
        cascade="all, delete-orphan",
    )

    def __init__(self, id_hebergement, nom_hebergement, adresse_hebergement, capacite_max):
        self.id_hebergement = id_hebergement
        self.nom_hebergement = nom_hebergement
        self.adresse_hebergement = adresse_hebergement
        self.capacite_max = capacite_max

    def __str__(self):
        return f"{self.nom_hebergement} - {self.adresse_hebergement} - Capacité: {self.capacite_max}"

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

class Affectation_Hebergement(Base):
    __tablename__ = 'Affectation_Hebergement'
    id_groupe = Column(Integer, ForeignKey('Groupe.id_groupe'), primary_key=True)
    date_hebergement = Column(Date, primary_key=True)
    id_hebergement = Column(Integer, ForeignKey('Hebergement.id_hebergement'), nullable=False)

    groupe = relationship("Groupe", back_populates="affectations_hebergement")
    hebergement = relationship("Hebergement", back_populates="affectations")

    def __init__(self, id_groupe, id_hebergement, date_hebergement):
        self.id_groupe = id_groupe
        self.id_hebergement = id_hebergement
        self.date_hebergement = date_hebergement

    def __str__(self):
        return (
            f"Affectation_Hebergement: {self.id_groupe} - "
            f"{self.id_hebergement} - {self.date_hebergement}"
        )

class Festival(Base):
    __tablename__ = 'Festival'
    id_festival = Column(Integer, primary_key=True)
    nom_festival = Column(Text)
    date_debut_festival = Column(Date)
    date_fin_festival = Column(Date)
    nb_billet_max = Column(Integer)
    prixBillet = Column(Numeric(10, 2))
    lienPhoto = Column(Text)
    participer = relationship("Participer", back_populates="festival", cascade="all, delete-orphan")
    se_derouler = relationship("Se_derouler", back_populates="festival", cascade="all, delete-orphan")
    billet = relationship("Billet", back_populates="festival", cascade="all, delete-orphan")
    organiser = relationship("Organiser", back_populates="festival", cascade="all, delete-orphan")

    def __init__(self, id_festival, nom_festival, date_debut_festival, date_fin_festival, nb_billet_max, prixBillet, lienPhoto=None):
        self.id_festival = id_festival
        self.nom_festival = nom_festival
        self.date_debut_festival = date_debut_festival
        self.date_fin_festival = date_fin_festival
        self.nb_billet_max = nb_billet_max
        self.prixBillet = prixBillet
        self.lienPhoto = lienPhoto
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
    evenement = relationship("Evenement", back_populates="lieu", cascade="all, delete-orphan")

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
    date_debut_evenement = Column(DateTime)
    duree = Column(Time)
    est_gratuit = Column(Boolean)
    necessite_preinscription = Column(Boolean)
    est_public = Column(Boolean)
    id_lieu = Column(Integer, ForeignKey('Lieu.id_lieu'))
    lieu = relationship("Lieu", back_populates="evenement")
    se_produire = relationship("Se_produire", back_populates="evenement", cascade="all, delete-orphan")
    se_derouler = relationship("Se_derouler", back_populates="evenement", cascade="all, delete-orphan")
    se_preinscrire = relationship("Se_preinscrire", back_populates="evenement", cascade="all, delete-orphan")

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
    __tablename__ = 'Se_produire'
    id_groupe = Column(Integer, ForeignKey('Groupe.id_groupe'), primary_key=True)
    id_evenement = Column(Integer , ForeignKey('Evenement.id_evenement'), primary_key=True)
    temps_montage = Column(Time)
    temps_demontage = Column(Time)
    groupe = relationship("Groupe", back_populates="se_produire")
    evenement = relationship("Evenement", back_populates="se_produire")

    def __init__(self, id_groupe, id_evenement, temps_montage, temps_demontage):
        self.id_groupe = id_groupe
        self.id_evenement = id_evenement
        self.temps_montage = temps_montage
        self.temps_demontage = temps_demontage

    def __str__(self):
        return f"Se_Produire: {self.id_groupe} - {self.id_evenement} - {self.temps_montage} - {self.temps_demontage}"

class Se_derouler(Base):
    __tablename__ = 'Se_derouler'
    id_evenement = Column(Integer, ForeignKey('Evenement.id_evenement'), primary_key=True)
    id_festival = Column(Integer, ForeignKey('Festival.id_festival'), primary_key=True)
    evenement = relationship("Evenement", back_populates="se_derouler")
    festival = relationship("Festival", back_populates="se_derouler")

    def __init__(self, id_evenement, id_festival):
        self.id_evenement = id_evenement
        self.id_festival = id_festival

    def __str__(self):
        return f"Se_derouler: {self.id_evenement} - {self.id_festival}"

class Role(Base):
    __tablename__ = 'Role'
    id_role = Column(Integer, primary_key=True)
    nom_role = Column(Text)
    lesUtilisateurs = relationship('Utilisateur', back_populates='enroler')

    def __init__(self, id_role, nom_role):
        self.id_role = id_role
        self.nom_role = nom_role

    def __str__(self):
        return f"{self.nom_role} - {self.id_role}"

class Utilisateur(Base, UserMixin):
    __tablename__ = 'Utilisateur'
    email_user = Column(Text, primary_key=True)
    mdp_user = Column(Text)
    id_role = Column(Integer, ForeignKey('Role.id_role'))

    enroler = relationship('Role', back_populates='lesUtilisateurs')
    enregistrer_favoris = relationship("Enregistrer_favoris", back_populates="utilisateur")
    se_preinscrire = relationship("Se_preinscrire", back_populates="utilisateur")
    billet = relationship("Billet", back_populates="utilisateur", cascade="all, delete-orphan")
    gerer = relationship("Gerer", back_populates="utilisateur")
    organiser = relationship("Organiser", back_populates="utilisateur")
    def __init__(self, email_user, mdp_user, id_role):
        self.email_user = email_user
        self.mdp_user = mdp_user
        self.id_role = id_role

    def get_id(self):
        return self.email_user

    def __str__(self):
        return f"{self.email_user} - rôle {self.id_role}"


@login_manager.user_loader
def load_user(email_user: str) -> Utilisateur | None:
    return db.session.get(Utilisateur, email_user)

class Enregistrer_favoris(Base):
    __tablename__ = 'Enregistrer_favoris'
    id_groupe = Column(Integer, ForeignKey('Groupe.id_groupe'), primary_key=True)
    email_user = Column(Text, ForeignKey('Utilisateur.email_user'), primary_key=True)
    groupe = relationship("Groupe", back_populates="enregistrer_favoris")
    utilisateur = relationship("Utilisateur", back_populates="enregistrer_favoris")

    def __init__(self, id_groupe, email_user):
        self.id_groupe = id_groupe
        self.email_user = email_user

    def __str__(self):
        return f"Enregistrer_favoris: {self.id_groupe} - {self.email_user}"

class Se_preinscrire(Base):
    __tablename__ = 'Se_preinscrire'
    id_evenement = Column(Integer, ForeignKey('Evenement.id_evenement'), primary_key=True)
    email_user = Column(Text, ForeignKey('Utilisateur.email_user'), primary_key=True)
    evenement = relationship("Evenement", back_populates="se_preinscrire")
    utilisateur = relationship("Utilisateur", back_populates="se_preinscrire")

    def __init__(self, id_evenement, email_user):
        self.id_evenement = id_evenement
        self.email_user = email_user

    def __str__(self):
        return f"Se_preinscrire: {self.id_evenement} - {self.email_user}"

class Planning_Client(Base):
    __tablename__ = 'Planning_Client'
    email_user = Column(Text, ForeignKey('Utilisateur.email_user'), primary_key=True)
    id_festival = Column(Integer, ForeignKey('Festival.id_festival'), primary_key=True)
    id_evenement = Column(Integer, ForeignKey('Evenement.id_evenement'), primary_key=True)

class Billet(Base):
    __tablename__ = 'Billet'
    id_billet = Column(Integer, primary_key=True, autoincrement=True)
    id_festival = Column(Integer, ForeignKey('Festival.id_festival'))
    email_user = Column(Text, ForeignKey('Utilisateur.email_user'))
    utilisateur = relationship("Utilisateur", back_populates="billet")
    festival = relationship("Festival", back_populates="billet")

    def __init__(self, id_billet, id_festival, email_user):
        self.id_billet = id_billet
        self.id_festival = id_festival
        self.email_user = email_user

    def __str__(self):
        return f"Billet: {self.id_billet}"

class Style_musical(Base):
    __tablename__ = 'Style_musical'
    id_style_musical = Column(Integer, primary_key=True)
    nom_style = Column(Text)
    id_style_parent = Column(Integer, ForeignKey('Style_musical.id_style_musical'))
    avoir_type = relationship("AVOIR_TYPE", back_populates="style_musical")
    style_parent = relationship("Style_musical", back_populates="sous_styles", remote_side=[id_style_musical]) #remote_side permet d'indiquer que le parent est sur la même table
    sous_styles = relationship("Style_musical", back_populates="style_parent")

    def __init__(self, id_style_musical, nom_style):
        self.id_style_musical = id_style_musical
        self.nom_style = nom_style

    def __str__(self):
        return f"Style_musical: {self.id_style_musical} - {self.nom_style}"

class AVOIR_TYPE(Base):
    __tablename__ = 'AVOIR_TYPE'
    id_groupe = Column(Integer, ForeignKey('Groupe.id_groupe'), primary_key=True)
    id_style_musical = Column(Integer, ForeignKey('Style_musical.id_style_musical'), primary_key=True)
    groupe = relationship("Groupe", back_populates="avoir_type")
    style_musical = relationship("Style_musical", back_populates="avoir_type")

    def __init__(self, id_groupe, id_style_musical):
        self.id_groupe = id_groupe
        self.id_style_musical = id_style_musical

    def __str__(self):
        return f"AVOIR_TYPE: {self.id_groupe} - {self.id_style_musical}"

class Gerer(Base):
    __tablename__= 'Gerer'
    id_groupe = Column(Integer, ForeignKey('Groupe.id_groupe'), primary_key=True)
    email_user = Column(Text, ForeignKey('Utilisateur.email_user'), primary_key=True)
    groupe = relationship('Groupe', back_populates="gerer")
    utilisateur = relationship("Utilisateur", back_populates="gerer")

    def __init__(self, id_groupe, email_user):
        self.id_groupe = id_groupe
        self.email_user = email_user

    def __str__(self):
        return f"Gerer: {self.id_groupe} - {self.email_user}"

class Organiser(Base):
    __tablename__ = 'Organiser'
    id_festival = Column(Integer, ForeignKey('Festival.id_festival'), primary_key=True)
    email_user = Column(Text, ForeignKey('Utilisateur.email_user'), primary_key=True)
    festival = relationship('Festival', back_populates="organiser")
    utilisateur = relationship("Utilisateur", back_populates="organiser")

    def __init__(self, id_festival, email_user):
        self.id_festival = id_festival
        self.email_user = email_user

    def __str__(self):
        return f"Organiser: {self.id_festival} - {self.email_user}"

class Preference_Style(Base):
    __tablename__ = 'Preference_Style'
    email_user = Column(Text, ForeignKey('Utilisateur.email_user'), primary_key=True)
    id_style_musical = Column(Integer, ForeignKey('Style_musical.id_style_musical'), primary_key=True)
    coefficient = Column(Float, default=1.0)

    utilisateur = relationship("Utilisateur")
    style_musical = relationship("Style_musical")

    def __init__(self, email_user, id_style_musical, coefficient=1.0):
        self.email_user = email_user
        self.id_style_musical = id_style_musical
        self.coefficient = coefficient

class Preference_Groupe(Base):
    __tablename__ = 'Preference_Groupe'
    id_groupe = Column(Integer, ForeignKey('Groupe.id_groupe'), primary_key=True)
    email_user = Column(Text, ForeignKey('Utilisateur.email_user'), primary_key=True)
    note = Column(Integer)

    groupe = relationship("Groupe")
    utilisateur = relationship("Utilisateur")

    def __init__(self, id_groupe, email_user, note):
        self.id_groupe = id_groupe
        self.email_user = email_user
        self.note = note

class Cache_Recommandation(Base):
    __tablename__ = 'Cache_Recommandation'
    email_user = Column(Text, ForeignKey('Utilisateur.email_user'), primary_key=True)
    est_valide = Column(Boolean, default=False)
    groupes_ids = Column(JSON)
    evenements_ids = Column(JSON)
    festivals_ids = Column(JSON)

    utilisateur = relationship("Utilisateur")
