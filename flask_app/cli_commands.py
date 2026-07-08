import ast
import csv
from datetime import datetime
import click

from . import db
from . import elasticsearch_client as es_client
from .models import Document


def register_commands(app):

    @app.cli.command('load-documents')
    @click.argument('csv_path', default='posts.csv')
    def load_documents_command(csv_path):
        """Загрузка документов из CSV в БД и индекс Elasticsearch."""
        documents = []
        with open(csv_path, encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                document = Document(
                    text=row['text'],
                    created_date=datetime.fromisoformat(row['created_date']),
                    rubrics=ast.literal_eval(row['rubrics']),
                )
                db.session.add(document)
                documents.append(document)
        db.session.commit()
        es_client.bulk_index_documents(documents)
        click.echo(f'Загружено документов: {len(documents)}')


    @app.cli.command('index-documents')
    def index_documents_command():
        """Переиндексация всех документов из БД в Elasticsearch."""
        documents = Document.query.all()
        es_client.bulk_index_documents(documents)
        click.echo(f'Проиндексировано документов: {len(documents)}')
