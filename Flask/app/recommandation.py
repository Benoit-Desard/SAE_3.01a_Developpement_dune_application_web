from datetime import datetime, timedelta
from .app import db
from .models import *

def transcriptionTemps(t):
    if not t:
        return timedelta(0)
    return timedelta(hours=t.hour, minutes=t.minute, seconds=t.second)

def checkChevauchement(debut1, fin1, debut2, fin2):
    return debut1 < fin2 and debut2 < fin1

def getCoefStyle(style_id, prefs_styles, styles_dict):
    """
    Remonte l'arbre des styles via id_style_parent.
    Retourne le coefficient du style le plus précis trouvé (ex: Hard Rock à 0.5 avant Rock à 1.0).
    """
    id_actuel = style_id
    styles_visites = set()
    while id_actuel is not None and id_actuel not in styles_visites:
        styles_visites.add(id_actuel)
        if id_actuel in prefs_styles:
            return prefs_styles[id_actuel]
        style_obj = styles_dict.get(id_actuel)
        id_actuel = style_obj.id_style_parent if style_obj else None
    return 1.0

def calculer_score_groupe(groupe, prefs_styles, prefs_groupes, styles_dict):
    styles_groupe = [type.id_style_musical for type in groupe.avoir_type]
    if styles_groupe:
        coeffs = [getCoefStyle(s_id, prefs_styles, styles_dict) for s_id in styles_groupe]
        if 0.0 in coeffs:
            score = -1.0
        else:
            score = sum(coeffs) / len(coeffs)
    else:
        score = 1.0

    note = prefs_groupes.get(groupe.id_groupe)
    if note == 0:
        return -1.0
    if note == 1:
        return 100.0
    if note == -1:
        score *= 0.5
    return score

def invalider_cache_recommandations(email_user):
    cache = db.session.get(Cache_Recommandation, email_user)
    if cache:
        cache.est_valide = False

def invalider_tous_caches_recommandations():
    caches = db.session.execute(db.select(Cache_Recommandation)).scalars()
    for cache in caches:
        cache.est_valide = False

def recommandations(email_user):
    cache = db.session.get(Cache_Recommandation, email_user)
    if (
        cache
        and cache.est_valide
        and cache.groupes_ids is not None
        and cache.evenements_ids is not None
        and cache.festivals_ids is not None
    ):
        return cache.groupes_ids, cache.evenements_ids, cache.festivals_ids

    styles_dict = {s.id_style_musical: s for s in db.session.execute(db.select(Style_musical)).scalars().all()}
    prefs_styles = {
        p.id_style_musical: p.coefficient
        for p in db.session.execute(db.select(Preference_Style).where(Preference_Style.email_user == email_user)).scalars().all()
    }
    prefs_groupes = {
        p.id_groupe: p.note
        for p in db.session.execute(db.select(Preference_Groupe).where(Preference_Groupe.email_user == email_user)).scalars().all()
    }
    favoris_ids = set(db.session.execute(db.select(Enregistrer_favoris.id_groupe).where(Enregistrer_favoris.email_user == email_user)).scalars().all())
    groupes_favoris = db.session.execute(
        db.select(Groupe).where(Groupe.id_groupe.in_(favoris_ids))
    ).scalars().all()
    for groupe in groupes_favoris:
        for type_groupe in groupe.avoir_type:
            style_id = type_groupe.id_style_musical
            styles_visites = set()
            while style_id is not None and style_id in styles_dict and style_id not in styles_visites:
                styles_visites.add(style_id)
                if style_id not in prefs_styles:
                    prefs_styles[style_id] = 2.0 if style_id == type_groupe.id_style_musical else 1.25
                style_id = styles_dict[style_id].id_style_parent

    # Recommandation des groupes
    tous_groupes = db.session.execute(db.select(Groupe)).scalars().all()
    scores_groupes = {}
    for g in tous_groupes:
        score = calculer_score_groupe(g, prefs_styles, prefs_groupes, styles_dict)
        if score > 0:
            scores_groupes[g.id_groupe] = score
    # On exclut les favoris uniquement de la liste des groupes recommandés à afficher
    groupes_recommandes = sorted( [gid for gid in scores_groupes.keys() if gid not in favoris_ids], key=lambda gid: scores_groupes[gid], reverse=True)

    #Recommandations des events
    festivals_billets = db.session.execute(db.select(Billet.id_festival).where(Billet.email_user == email_user)).scalars().all()

    evenements_candidats = db.session.execute(
        db.select(Evenement)
        .join(Se_derouler)
        .where(
            Se_derouler.id_festival.in_(festivals_billets),
            Evenement.est_public.is_(True),
            Evenement.date_debut_evenement.is_not(None),
        )
    ).scalars().all()

    events_notes = []
    for ev in evenements_candidats:
        groupes_ev = [sp.id_groupe for sp in ev.se_produire]
        if not groupes_ev:
            continue
        score_ev = max([scores_groupes.get(gid, 0) for gid in groupes_ev])
        if score_ev > 0:
            debut = ev.date_debut_evenement
            fin = debut +transcriptionTemps(ev.duree)
            events_notes.append((ev.id_evenement, score_ev, debut, fin))
    events_notes.sort(key=lambda x: x[1], reverse=True)
    evenements_recommandes = []
    creneaux_pris = []

    for ev_id, score, debut, fin in events_notes:
        if not any(checkChevauchement(debut, fin, d, f) for d, f in creneaux_pris):
            evenements_recommandes.append(ev_id)
            creneaux_pris.append((debut, fin))

    #Recommendations des festivals
    mes_festivals = db.session.execute(db.select(Festival).where(Festival.id_festival.in_(festivals_billets))).scalars().all()
    periodes_prises = [(f.date_debut_festival, f.date_fin_festival) for f in mes_festivals]

    autres_festivals = db.session.execute(db.select(Festival).where(~Festival.id_festival.in_(festivals_billets))).scalars().all()

    festivals_notes = []
    for fest in autres_festivals:
        if any(checkChevauchement(fest.date_debut_festival, fest.date_fin_festival, d, f) for d, f in periodes_prises):
            continue
        g_ids = [p.id_groupe for p in fest.participer]
        score_f = sum(scores_groupes.get(gid, 0) for gid in g_ids) / len(g_ids) if g_ids else 0
        if score_f > 0:
            festivals_notes.append((fest.id_festival, score_f))

    festivals_notes.sort(key=lambda x: x[1], reverse=True)
    festivals_recommandes = [fid for fid, _ in festivals_notes]

    #MAJ du cache
    if not cache:
        cache = Cache_Recommandation(email_user=email_user)
        db.session.add(cache)
    cache.groupes_ids = groupes_recommandes
    cache.evenements_ids = evenements_recommandes
    cache.festivals_ids = festivals_recommandes
    cache.est_valide = True
    db.session.commit()

    return groupes_recommandes, evenements_recommandes, festivals_recommandes