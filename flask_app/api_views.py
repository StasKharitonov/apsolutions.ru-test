import asyncio

from flask import Blueprint, abort, jsonify, request

from . import elasticsearch_client as es_client
from .services import (
    delete_document_from_db,
    documents_to_dicts,
    fetch_documents_by_ids,
)

api_bp = Blueprint('api', __name__)


@api_bp.route('/search')
async def search_view():
    query = request.args.get('q', '')
    if not query:
        return jsonify([])

    ids = await es_client.search_ids_async(query)
    if not ids:
        return jsonify([])

    documents = await asyncio.to_thread(fetch_documents_by_ids, ids)
    return jsonify(documents_to_dicts(documents))


@api_bp.route('/documents/<int:document_id>', methods=['DELETE'])
async def delete_document_view(document_id):
    deleted = await asyncio.to_thread(delete_document_from_db, document_id)
    if not deleted:
        abort(404)

    await es_client.delete_document_async(document_id)
    return '', 204
