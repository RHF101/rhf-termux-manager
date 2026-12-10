from app import create_app


def test_status_endpoint(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = create_app()
    client = app.test_client()
    response = client.get('/api/status')
    assert response.status_code == 200
    assert response.json['recipient']
