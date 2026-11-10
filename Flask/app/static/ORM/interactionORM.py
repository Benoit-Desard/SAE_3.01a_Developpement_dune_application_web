import os
from typing import Any, TypeVar

import sqlalchemy
from sqlalchemy import URL, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from sql import tables_ORM
from sql.tables_ORM import (
    Billet,
    DateBillet,
    Evenement,
    Festival,
    Groupe,
    Habiter,
    Hebergement,
    Lieu,
    Membre,
    Participer,
    Role,
    SeProduire,
    StyleMusical,
    Utilisateur,
)

Model = TypeVar("Model")


class InteractBD:

  def __init__( self,user: str | Engine,password: str | None = None,database: str | None = None):
    if isinstance(user, Engine):
      engine = user
    else:
      if password is None or database is None:
        raise ValueError("Le mot de passe et le nom de la base sont requis.")
      engine = self.__get_engine(user, password, database)
    tables_ORM.Base.metadata.create_all(engine)
    self.session = Session(engine)

  @staticmethod
  def __get_engine(user: str, password: str, database: str) -> Engine:
    """Crée et retourne un moteur SQLAlchemy pour se connecter à la base de données.
    Args:
        user (str): Le nom d'utilisateur pour la base de données.
        password (str): Le mot de passe pour la base de données.
        database (str): Le nom de la base de données.
    Returns:
        Engine: Un moteur SQLAlchemy pour la connexion à la base de données.
    """
    return sqlalchemy.create_engine(
        URL.create(
            drivername="mysql+pymysql",
            username=user,
            password=password,
            host=os.environ.get("DATABASE_HOST", "servinfo-maria"),
            port=int(os.environ.get("DATABASE_PORT", "3306")),
            database=database,
        ),
        pool_pre_ping=True,
    )

  def get_all(self, table: type[Model]) -> list[Model]:
    """
    Récupère toutes les instances d'une table donnée.
    Args:
        table (type[Model]): La classe de la table à interroger.
    Returns:
        list[Model]: Une liste d'instances de la table.
    """
    return list(self.session.scalars(select(table)).all())

  def get_by_pk(self, table: type[Model], primary_key: Any) -> Model | None:
    """Récupère une instance d'une table donnée en utilisant sa clé primaire.
    Args:
        table (type[Model]): La classe de la table à interroger.
        primary_key (Any): La clé primaire de l'instance à récupérer.
    Returns:
        Model | None: L'instance trouvée, ou None si elle n'existe pas.
    """
    return self.session.get(table, primary_key)

  def get_roles(self) -> list[Role]:
    """Récupère toutes les instances de la table Role.
    Returns:
        list[Role]: Une liste d'instances de la table Role.
    """
    return self.get_all(Role)

  def get_utilisateurs(self) -> list[Utilisateur]:
    """Récupère toutes les instances de la table Utilisateur.
    Returns:
        list[Utilisateur]: Une liste d'instances de la table Utilisateur.
    """
    return self.get_all(Utilisateur)

  def get_membres(self) -> list[Membre]:
    """Récupère toutes les instances de la table Membre.
    Returns:
        list[Membre]: Une liste d'instances de la table Membre.
    """
    return self.get_all(Membre)

  def get_groupes(self) -> list[Groupe]:
    """Récupère toutes les instances de la table Groupe.
    Returns:
        list[Groupe]: Une liste d'instances de la table Groupe.
    """
    return self.get_all(Groupe)

  def get_styles_musicaux(self) -> list[StyleMusical]:
    """Récupère toutes les instances de la table StyleMusical.
    Returns:
        list[StyleMusical]: Une liste d'instances de la table StyleMusical.
    """
    return self.get_all(StyleMusical)

  def get_hebergements(self) -> list[Hebergement]:
    """Récupère toutes les instances de la table Hebergement.
    Returns:
        list[Hebergement]: Une liste d'instances de la table Hebergement.
    """
    return self.get_all(Hebergement)

  def get_habiter(self) -> list[Habiter]:
    """Récupère toutes les instances de la table Habiter.
    Returns:
        list[Habiter]: Une liste d'instances de la table Habiter."""
    return self.get_all(Habiter)

  def get_lieux(self) -> list[Lieu]:
    """Récupère toutes les instances de la table Lieu.
    Returns:
        list[Lieu]: Une liste d'instances de la table Lieu."""
    return self.get_all(Lieu)

  def get_evenements(self) -> list[Evenement]:
    """Récupère toutes les instances de la table Evenement.
    Returns:
        list[Evenement]: Une liste d'instances de la table Evenement."""
    return self.get_all(Evenement)

  def get_festivals(self) -> list[Festival]:
    """Récupère toutes les instances de la table Festival.
    Returns:
        list[Festival]: Une liste d'instances de la table Festival."""
    return self.get_all(Festival)

  def get_participer(self) -> list[Participer]:
    """Récupère toutes les instances de la table Participer.
    Returns:
        list[Participer]: Une liste d'instances de la table Participer."""
    return self.get_all(Participer)

  def get_se_produire(self) -> list[SeProduire]:
    """Récupère toutes les instances de la table SeProduire.
    Returns:
        list[SeProduire]: Une liste d'instances de la table SeProduire."""
    return self.get_all(SeProduire)

  def get_dates_billet(self) -> list[DateBillet]:
    """Récupère toutes les instances de la table DateBillet.
    Returns:
        list[DateBillet]: Une liste d'instances de la table DateBillet."""
    return self.get_all(DateBillet)

  def get_billets(self) -> list[Billet]:
    """Récupère toutes les instances de la table Billet.
    Returns:
        list[Billet]: Une liste d'instances de la table Billet."""
    return self.get_all(Billet)

  def insert(self, table: type[Model], **values: Any) -> Model:
    """Insère une nouvelle instance dans la table spécifiée.
    Args:
        table (type[Model]): La classe de la table dans laquelle insérer l'instance.
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        Model: L'instance nouvellement créée.
    """
    instance = table(**values)
    self.session.add(instance)
    self.session.flush()
    self.session.refresh(instance)
    return instance

  def insert_role(self, **values: Any) -> Role:
    """Insère une nouvelle instance dans la table Role.
    Args:
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        Role: L'instance nouvellement créée.
    """
    return self.insert(Role, **values)

  def insert_utilisateur(self, **values: Any) -> Utilisateur:
    """Insère une nouvelle instance dans la table Utilisateur.
    Args:
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        Utilisateur: L'instance nouvellement créée.
    """
    return self.insert(Utilisateur, **values)

  def insert_membre(self, **values: Any) -> Membre:
    """Insère une nouvelle instance dans la table Membre.
    Args:
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        Membre: L'instance nouvellement créée.
    """
    return self.insert(Membre, **values)

  def insert_groupe(self, **values: Any) -> Groupe:
    """Insère une nouvelle instance dans la table Groupe.
    Args:
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        Groupe: L'instance nouvellement créée.
    """
    return self.insert(Groupe, **values)

  def insert_style_musical(self, **values: Any) -> StyleMusical:
    """Insère une nouvelle instance dans la table StyleMusical.
    Args:
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        StyleMusical: L'instance nouvellement créée.
    """
    return self.insert(StyleMusical, **values)

  def insert_hebergement(self, **values: Any) -> Hebergement:
    """Insère une nouvelle instance dans la table Hebergement.
    Args:
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        Hebergement: L'instance nouvellement créée.
    """
    return self.insert(Hebergement, **values)

  def insert_habiter( self, id_hebergement: str, id_groupe: str, **values: Any ) -> Habiter:
    """Insère une nouvelle instance dans la table Habiter.
    Args:
        id_hebergement (str): L'identifiant de l'hébergement.
        id_groupe (str): L'identifiant du groupe.
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        Habiter: L'instance nouvellement créée.
    """
    return self.insert(
        Habiter,
        id_hebergement=id_hebergement,
        id_groupe=id_groupe,
        **values,
    )

  def insert_lieu(self, **values: Any) -> Lieu:
    """Insère une nouvelle instance dans la table Lieu.
    Args:
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        Lieu: L'instance nouvellement créée.
    """
    return self.insert(Lieu, **values)

  def insert_evenement(self, **values: Any) -> Evenement:
    """Insère une nouvelle instance dans la table Evenement.
    Args:
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        Evenement: L'instance nouvellement créée.
    """
    return self.insert(Evenement, **values)

  def insert_festival(self, **values: Any) -> Festival:
    """Insère une nouvelle instance dans la table Festival.
    Args:
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        Festival: L'instance nouvellement créée.
    """
    return self.insert(Festival, **values)

  def insert_participer( self, id_festival: str, id_groupe: str, **values: Any) -> Participer:
    """Insère une nouvelle instance dans la table Participer.
    Args:
        id_festival (str): L'identifiant du festival.
        id_groupe (str): L'identifiant du groupe.
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        Participer: L'instance nouvellement créée.
    """
    return self.insert(Participer,id_festival=id_festival,id_groupe=id_groupe,**values)

  def insert_se_produire(self, id_groupe: str, id_evenement: str, **values: Any) -> SeProduire:
    """Insère une nouvelle instance dans la table SeProduire.
    Args:
        id_groupe (str): L'identifiant du groupe.
        id_evenement (str): L'identifiant de l'événement.
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        SeProduire: L'instance nouvellement créée.
    """
    return self.insert(SeProduire, id_groupe=id_groupe, id_evenement=id_evenement, **values)

  def insert_date_billet(self, **values: Any) -> DateBillet:
    """Insère une nouvelle instance dans la table DateBillet.
    Args:
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        DateBillet: L'instance nouvellement créée.
    """
    return self.insert(DateBillet, **values)

  def insert_billet(self, **values: Any) -> Billet:
    """Insère une nouvelle instance dans la table Billet.
    Args:
        **values (Any): Les valeurs des colonnes pour la nouvelle instance.
    Returns:
        Billet: L'instance nouvellement créée.
    """
    return self.insert(Billet, **values)

  def close(self) -> None:
    """Ferme la session de la base de données."""
    self.session.close()