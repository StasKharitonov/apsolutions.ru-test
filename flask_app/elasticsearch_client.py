import aiohttp
from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk
from flask import current_app


def get_client():
    return Elasticsearch([current_app.config['ELASTICSEARCH_URL']])


def get_index():
    return current_app.config['ELASTICSEARCH_INDEX']


def _search_body(query, size=10000):
    return {
        'query': {'match': {'text': query}},
        'size': size,
        '_source': ['id'],
    }


def _extract_ids(data):
    return [hit['_source']['id'] for hit in data['hits']['hits']]


def create_index():
    es = get_client()
    index = get_index()
    if es.indices.exists(index=index):
        return
    es.indices.create(
        index=index,
        body={
            'mappings': {
                'properties': {
                    'id': {'type': 'integer'},
                    'text': {'type': 'text'},
                }
            }
        },
    )


def index_document(document_id, text):
    get_client().index(
        index=get_index(),
        id=document_id,
        body={'id': document_id, 'text': text},
    )


def bulk_index_documents(documents):
    create_index()
    actions = [
        {
            '_index': get_index(),
            '_id': doc.id,
            '_source': {'id': doc.id, 'text': doc.text},
        }
        for doc in documents
    ]
    bulk(get_client(), actions)


def search_ids(query, size=10000):
    response = get_client().search(
        index=get_index(),
        body=_search_body(query, size=size),
    )
    return _extract_ids(response)


def delete_document(document_id):
    get_client().delete(
        index=get_index(),
        id=document_id,
        ignore=[404],
    )


async def search_ids_async(query, size=10000):
    url = (
        f"{current_app.config['ELASTICSEARCH_URL']}"
        f"/{get_index()}/_search"
    )
    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=_search_body(query, size=size)) as response:
            response.raise_for_status()
            data = await response.json()
    return _extract_ids(data)


async def delete_document_async(document_id):
    url = (
        f"{current_app.config['ELASTICSEARCH_URL']}"
        f"/{get_index()}/_doc/{document_id}"
    )
    async with aiohttp.ClientSession() as session:
        async with session.delete(url) as response:
            if response.status not in (200, 404):
                response.raise_for_status()
