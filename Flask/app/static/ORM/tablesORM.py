from sqlalchemy import Column, ForeignKey, String, Table
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
  pass

appartenir = Table(
    "Appartenir",
    Base.metadata,
    Column("id_membre", String(42), ForeignKey("Membre.id_membre"), primary_key=True),
    Column("id_groupe", String(42), ForeignKey("Groupe.id_groupe"), primary_key=True),
)

avoir_type = Table(
    "AVOIR_TYPE",
    Base.metadata,
    Column("id_style_musical", String(42), ForeignKey("Style_musical.id_style_musical"), primary_key=True),
    Column("id_groupe", String(42), ForeignKey("Groupe.id_groupe"), primary_key=True),
)

enregistrer_favoris = Table(
    "Enregistrer_favoris",
    Base.metadata,
    Column("id_groupe", String(42), ForeignKey("Groupe.id_groupe"), primary_key=True),
    Column("email_user", String(42), ForeignKey("Utilisateur.email_user"), primary_key=True),
)

gerer = Table(
    "Gerer",
    Base.metadata,
    Column("id_groupe", String(42), ForeignKey("Groupe.id_groupe"), primary_key=True),
    Column("email_user", String(42), ForeignKey("Utilisateur.email_user"), primary_key=True),
)

organiser = Table(
    "Organiser",
    Base.metadata,
    Column("email_user", String(42), ForeignKey("Utilisateur.email_user"), primary_key=True),
    Column("id_festival", String(42), ForeignKey("Festival.id_festival"), primary_key=True),
)

se_derouler = Table(
    "Se_derouler",
    Base.metadata,
    Column("id_evenement", String(42), ForeignKey("Evenement.id_evenement"), primary_key=True),
    Column("id_festival", String(42), ForeignKey("Festival.id_festival"), primary_key=True),
)

se_preinscrire = Table(
    "Se_preinscrire",
    Base.metadata,
    Column("id_evenement", String(42), ForeignKey("Evenement.id_evenement"), primary_key=True),
    Column( "email_user",String(42),ForeignKey("Utilisateur.email_user"),primary_key=True),
)


class Role(Base):
  __tablename__ = "Role"
  id_role: Mapped[str] = mapped_column("id_role", String(42), primary_key=True)
  nom_role: Mapped[str | None] = mapped_column("nom_role", String(42))

  utilisateurs: Mapped[list["Utilisateur"]] = relationship(back_populates="role")


class Utilisateur(Base):
  __tablename__ = "Utilisateur"
  email_user: Mapped[str] = mapped_column("email_user", String(42), primary_key=True)
  mdp_user: Mapped[str | None] = mapped_column("mdp_user", String(42))
  id_role: Mapped[str] = mapped_column("id_role", String(42), ForeignKey("Role.id_role"))

  role: Mapped["Role"] = relationship(back_populates="utilisateurs")
  billets: Mapped[list["Billet"]] = relationship(back_populates="utilisateur", cascade="all, delete-orphan")
  groupes_favoris: Mapped[list["Groupe"]] = relationship(secondary=enregistrer_favoris, back_populates="utilisateurs_favoris")
  groupes_geres: Mapped[list["Groupe"]] = relationship(secondary=gerer, back_populates="gestionnaires")
  festivals_organises: Mapped[list["Festival"]] = relationship(secondary=organiser, back_populates="organisateurs")
  evenements_preinscrits: Mapped[list["Evenement"]] = relationship(secondary=se_preinscrire, back_populates="utilisateurs_inscrits")

class Membre(Base):
  __tablename__ = "Membre"
  id_membre: Mapped[str] = mapped_column("id_membre", String(42), primary_key=True)
  nom_membre: Mapped[str | None] = mapped_column("nom_membre", String(42))
  prenom_membre: Mapped[str | None] = mapped_column("prenom_membre", String(42))
  instrument_membre: Mapped[str | None] = mapped_column("instrument_membre", String(42))

  groupes: Mapped[list["Groupe"]] = relationship(secondary=appartenir, back_populates="membres")

class Groupe(Base):
  __tablename__ = "Groupe"
  id_groupe: Mapped[str] = mapped_column("id_groupe", String(42), primary_key=True)
  nom_groupe: Mapped[str | None] = mapped_column("nom_groupe", String(42))
  email_groupe: Mapped[str | None] = mapped_column("email_groupe", String(42))
  description_groupe: Mapped[str | None] = mapped_column("description_groupe", String(42))
  photos_groupe: Mapped[str | None] = mapped_column("photos_groupe", String(42))
  lien_reseaux_grp: Mapped[str | None] = mapped_column("lien_reseaux_grp", String(42))
  lien_videos_grp: Mapped[str | None] = mapped_column("lien_videos_grp", String(42))

  membres: Mapped[list["Membre"]] = relationship(secondary=appartenir, back_populates="groupes")
  styles: Mapped[list["StyleMusical"]] = relationship(secondary=avoir_type, back_populates="groupes")
  utilisateurs_favoris: Mapped[list["Utilisateur"]] = relationship(secondary=enregistrer_favoris, back_populates="groupes_favoris")
  gestionnaires: Mapped[list["Utilisateur"]] = relationship(secondary=gerer, back_populates="groupes_geres")
  hebergements: Mapped[list["Habiter"]] = relationship(back_populates="groupe", cascade="all, delete-orphan")
  festivals_participants: Mapped[list["Participer"]] = relationship(back_populates="groupe", cascade="all, delete-orphan")
  evenements_produits: Mapped[list["SeProduire"]] = relationship(back_populates="groupe", cascade="all, delete-orphan")

class StyleMusical(Base):
  __tablename__ = "Style_musical"
  id_style_musical: Mapped[str] = mapped_column("id_style_musical", String(42), primary_key=True)
  nom_style: Mapped[str | None] = mapped_column("nom_style", String(42))
  id_style_musical_2: Mapped[str | None] = mapped_column("id_style_musical_2",String(42),ForeignKey("Style_musical.id_style_musical"))

  parent: Mapped["StyleMusical | None"] = relationship(remote_side=[id_style_musical], back_populates="enfants")
  enfants: Mapped[list["StyleMusical"]] = relationship(back_populates="parent")
  groupes: Mapped[list["Groupe"]] = relationship(secondary=avoir_type, back_populates="styles")

class Hebergement(Base):
  __tablename__ = "Hebergement"
  id_hebergement: Mapped[str] = mapped_column("id_hebergement", String(42), primary_key=True)
  nom_hebergement: Mapped[str | None] = mapped_column("nom_hebergement", String(42))
  capacite_max: Mapped[str | None] = mapped_column("capacite_max", String(42))

  groupes: Mapped[list["Habiter"]] = relationship(back_populates="hebergement", cascade="all, delete-orphan")

class Habiter(Base):
  __tablename__ = "habiter"
  id_hebergement: Mapped[str] = mapped_column("id_hebergement", String(42), ForeignKey("Hebergement.id_hebergement"), primary_key=True)
  id_groupe: Mapped[str] = mapped_column("id_groupe", String(42), ForeignKey("Groupe.id_groupe"), primary_key=True)
  date_hab: Mapped[str | None] = mapped_column("date_hab", String(42))
  nb_places_occu: Mapped[str | None] = mapped_column("nb_places_occu", String(42))

  hebergement: Mapped["Hebergement"] = relationship(back_populates="groupes")
  groupe: Mapped["Groupe"] = relationship(back_populates="hebergements")

class Lieu(Base):
  __tablename__ = "Lieu"
  id_lieu: Mapped[str] = mapped_column("id_lieu", String(42), primary_key=True)
  nom_lieu: Mapped[str | None] = mapped_column("nom_lieu", String(42))
  jauge_max: Mapped[str | None] = mapped_column("jauge_max", String(42))

  evenements: Mapped[list["Evenement"]] = relationship(back_populates="lieu", cascade="all, delete-orphan")


class Evenement(Base):
  __tablename__ = "Evenement"
  id_evenement: Mapped[str] = mapped_column("id_evenement", String(42), primary_key=True)
  nom_evenement: Mapped[str | None] = mapped_column("nom_evenement", String(42))
  date_debut_evenement: Mapped[str | None] = mapped_column("date_debut_evenement", String(42))
  duree: Mapped[str | None] = mapped_column("duree", String(42))
  est_gratuit: Mapped[str | None] = mapped_column("est_gratuit", String(42))
  necessite_preinscription: Mapped[str | None] = mapped_column("necessite_preinscription", String(42))
  est_public: Mapped[str | None] = mapped_column("est_public", String(42))
  id_lieu: Mapped[str] = mapped_column("id_lieu", String(42), ForeignKey("Lieu.id_lieu"))

  lieu: Mapped["Lieu"] = relationship(back_populates="evenements")
  festivals: Mapped[list["Festival"]] = relationship(secondary=se_derouler, back_populates="evenements")
  utilisateurs_inscrits: Mapped[list["Utilisateur"]] = relationship(secondary=se_preinscrire, back_populates="evenements_preinscrits")
  groupes_produits: Mapped[list["SeProduire"]] = relationship(back_populates="evenement", cascade="all, delete-orphan")

class Festival(Base):
  __tablename__ = "Festival"
  id_festival: Mapped[str] = mapped_column("id_festival", String(42), primary_key=True)
  nom_festival: Mapped[str | None] = mapped_column("nom_festival", String(42))
  date_debut_festival: Mapped[str | None] = mapped_column("date_debut_festival", String(42))
  date_fin_festival: Mapped[str | None] = mapped_column("date_fin_festival", String(42))
  nb_billet_max: Mapped[str | None] = mapped_column("nb_billet_max", String(42))

  evenements: Mapped[list["Evenement"]] = relationship(secondary=se_derouler, back_populates="festivals")
  organisateurs: Mapped[list["Utilisateur"]] = relationship(secondary=organiser, back_populates="festivals_organises")
  billets: Mapped[list["Billet"]] = relationship(back_populates="festival", cascade="all, delete-orphan")
  groupes_participants: Mapped[list["Participer"]] = relationship(back_populates="festival", cascade="all, delete-orphan")

class Participer(Base):
  __tablename__ = "Participer"
  id_festival: Mapped[str] = mapped_column( "id_festival",String(42),ForeignKey("Festival.id_festival"),primary_key=True)
  id_groupe: Mapped[str] = mapped_column( "id_groupe",String(42),ForeignKey("Groupe.id_groupe"),primary_key=True)
  date_heure_arrive_grp: Mapped[str | None] = mapped_column("date_heure_arrive_grp", String(42))
  date_heure_depart_grp: Mapped[str | None] = mapped_column("date_heure_depart_grp", String(42))

  festival: Mapped["Festival"] = relationship(back_populates="groupes_participants")
  groupe: Mapped["Groupe"] = relationship(back_populates="festivals_participants")

class SeProduire(Base):
  __tablename__ = "Se_produire"
  id_groupe: Mapped[str] = mapped_column( "id_groupe",String(42),ForeignKey("Groupe.id_groupe"),primary_key=True)
  id_evenement: Mapped[str] = mapped_column( "id_evenement",String(42),ForeignKey("Evenement.id_evenement"),primary_key=True)
  temps_montage: Mapped[str | None] = mapped_column("temps_montage", String(42))
  temps_demontage: Mapped[str | None] = mapped_column("temps_demontage", String(42))

  groupe: Mapped["Groupe"] = relationship(back_populates="evenements_produits")
  evenement: Mapped["Evenement"] = relationship(back_populates="groupes_produits")

class DateBillet(Base):
  __tablename__ = "Date_Billet"
  id_date_validite: Mapped[str] = mapped_column("id_date_validite", String(42), primary_key=True)
  date_deb: Mapped[str | None] = mapped_column("date_deb", String(42))
  date_fin: Mapped[str | None] = mapped_column("date_fin", String(42))

  billets: Mapped[list["Billet"]] = relationship(back_populates="date_validite")


class Billet(Base):
  __tablename__ = "Billet"
  id_billet: Mapped[str] = mapped_column("id_billet", String(42), primary_key=True)
  type_billet: Mapped[str | None] = mapped_column("type_billet", String(42))
  prix: Mapped[str | None] = mapped_column("prix", String(42))
  id_festival: Mapped[str] = mapped_column("id_festival", String(42), ForeignKey("Festival.id_festival"))
  email_user: Mapped[str] = mapped_column("email_user", String(42), ForeignKey("Utilisateur.email_user"))
  id_date_validite: Mapped[str] = mapped_column( "id_date_validite",String(42),ForeignKey("Date_Billet.id_date_validite"))

  festival: Mapped["Festival"] = relationship(back_populates="billets")
  utilisateur: Mapped["Utilisateur"] = relationship(back_populates="billets")
  date_validite: Mapped["DateBillet"] = relationship(back_populates="billets")