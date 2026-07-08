from datetime import datetime

import pytest

from flask_app import create_app, db
from flask_app.models import Document


@pytest.fixture
def app():
    application = create_app(
        {
            'TESTING': True,
            'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
            'ELASTICSEARCH_INDEX': 'documents_test',
        }
    )

    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_documents(app):
    documents = [
        Document(
            text='Python tutorial for beginners',
            created_date=datetime(2024, 1, 15, 10, 0, 0),
            rubrics=['IT', 'Python'],
        ),
        Document(
            text='Advanced Python patterns',
            created_date=datetime(2024, 3, 20, 12, 0, 0),
            rubrics=['IT'],
        ),
        Document(
            text='JavaScript frontend guide',
            created_date=datetime(2024, 2, 10, 9, 0, 0),
            rubrics=['IT', 'JS'],
        ),
    ]
    db.session.add_all(documents)
    db.session.commit()
    return documents
