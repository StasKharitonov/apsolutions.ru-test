from unittest.mock import AsyncMock, patch

import pytest


@pytest.mark.parametrize('query', ['', None])
def test_search_empty_query_returns_empty_list(client, sample_documents, query):
    url = '/search' if query is None else f'/search?q={query}'
    response = client.get(url)

    assert response.status_code == 200
    assert response.get_json() == []


@patch(
    'flask_app.elasticsearch_client.search_ids_async',
    new_callable=AsyncMock,
)
def test_search_returns_matching_documents(mock_search, client, sample_documents):
    mock_search.return_value = [1, 2]

    response = client.get('/search?q=python')

    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 2
    assert data[0]['id'] == 2
    assert data[1]['id'] == 1
    assert 'Python' in data[1]['rubrics']


@patch(
    'flask_app.elasticsearch_client.search_ids_async',
    new_callable=AsyncMock,
)
def test_search_limits_results_to_twenty(mock_search, client, app):
    from datetime import datetime

    from flask_app import db
    from flask_app.models import Document

    documents = [
        Document(
            text=f'Python document {index}',
            created_date=datetime(2024, 1, index + 1),
            rubrics=['IT'],
        )
        for index in range(25)
    ]
    db.session.add_all(documents)
    db.session.commit()
    mock_search.return_value = [document.id for document in documents]

    response = client.get('/search?q=python')

    assert response.status_code == 200
    assert len(response.get_json()) == 20


@patch(
    'flask_app.elasticsearch_client.search_ids_async',
    new_callable=AsyncMock,
)
def test_search_no_matches(mock_search, client, sample_documents):
    mock_search.return_value = []

    response = client.get('/search?q=rust')

    assert response.status_code == 200
    assert response.get_json() == []


@patch(
    'flask_app.elasticsearch_client.delete_document_async',
    new_callable=AsyncMock,
)
def test_delete_document_success(mock_delete, client, sample_documents, app):
    from flask_app import db
    from flask_app.models import Document

    response = client.delete('/documents/1')

    assert response.status_code == 204
    assert response.data == b''
    mock_delete.assert_awaited_once_with(1)

    with app.app_context():
        assert db.session.get(Document, 1) is None
        assert db.session.get(Document, 2) is not None


@patch(
    'flask_app.elasticsearch_client.delete_document_async',
    new_callable=AsyncMock,
)
def test_delete_document_not_found(mock_delete, client, sample_documents):
    response = client.delete('/documents/999')

    assert response.status_code == 404
    mock_delete.assert_not_awaited()
