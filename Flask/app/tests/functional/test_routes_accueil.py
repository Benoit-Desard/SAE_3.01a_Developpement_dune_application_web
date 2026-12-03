import pytest


@pytest.mark.parametrize("path", ["/", "/accueil/", "/menu/", "/connexion/", "/inscription/"])
def test_public_routes_are_accessible(client, path):
    response = client.get(path)
    assert response.status_code == 200


def test_artists_route_is_accessible(client):
    assert client.get("/Accueilartistes/").status_code == 200


def test_group_detail_route_handles_existing_and_missing_groups(client):
    assert client.get("/groupes/1/").status_code == 200
    assert client.get("/groupes/999999/").status_code == 404


def test_favorite_action_requires_authentication(client):
    response = client.post("/groupe/1/favoris/")
    assert response.status_code == 302
    assert "/connexion/" in response.headers["Location"]


def test_artists_route_loads_favorites_for_authenticated_user(client):
    with client.session_transaction() as session:
        session["_user_id"] = "user"
        session["_fresh"] = True

    assert client.get("/Accueilartistes/").status_code == 200


def test_favorite_action_toggles_for_authenticated_user(client):
    with client.session_transaction() as session:
        session["_user_id"] = "user"
        session["_fresh"] = True

    first = client.post("/groupe/1/favoris/")
    second = client.post("/groupe/1/favoris/")

    assert first.status_code == 302
    assert second.status_code == 302


def test_accueil_aliases_use_the_same_endpoint(testapp):
    routes = {
        rule.rule: rule.endpoint
        for rule in testapp.url_map.iter_rules()
        if rule.rule in {"/", "/accueil/"}
    }
    assert routes["/"] == routes["/accueil/"] == "accueil.accueil"
