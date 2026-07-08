from . import db
from .models import Document


def documents_to_dicts(documents):
    return [document.to_dict() for document in documents]


def fetch_documents_by_ids(ids):
    if not ids:
        return []
    return (
        Document.query.filter(Document.id.in_(ids))
        .order_by(Document.created_date.desc())
        .limit(20)
        .all()
    )


def delete_document_from_db(document_id):
    document = db.session.get(Document, document_id)
    if document is None:
        return False
    db.session.delete(document)
    db.session.commit()
    return True
