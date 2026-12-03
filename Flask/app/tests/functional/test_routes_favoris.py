def test_favorites_route_redirects_anonymous_users(client):
    response = client.get("/favoris/")
    assert response.status_code == 302
    assert "/connexion/" in response.headers["Location"]


def test_favorites_route_is_accessible_to_authenticated_user(client):
    with client.session_transaction() as session:
        session["_user_id"] = "user"
        session["_fresh"] = True

    assert client.get("/favoris/").status_code == 200
