import os
from datetime import datetime

import pytest

from flask_app import create_app, db
from flask_app import elasticsearch_client as es_client
from flask_app.models import Document


@pytest.mark.integration
@pytest.mark.skipif(
    os.getenv('RUN_INTEGRATION_TESTS') != '1',
    reason='Set RUN_INTEGRATION_TESTS=1 to run integration tests',
)
def test_search_with_real_elasticsearch():
    app = create_app(
        {
            'TESTING': True,
            'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
            'ELASTICSEARCH_INDEX': 'documents_integration_test',
        }
    )

    with app.app_context():
        db.create_all()
        document = Document(
            text='интеграционный тест elasticsearch',
            created_date=datetime(2024, 5, 1, 12, 0, 0),
            rubrics=['test'],
        )
        db.session.add(document)
        db.session.commit()

        es_client.bulk_index_documents([document])
        es_client.get_client().indices.refresh(index=es_client.get_index())

        client = app.test_client()
        response = client.get('/search?q=интеграционный')

        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]['id'] == document.id

        es_client.get_client().indices.delete(
            index=es_client.get_index(),
            ignore=[404],
        )
        db.drop_all()
