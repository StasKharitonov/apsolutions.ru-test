from . import db


class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    rubrics = db.Column(db.JSON)
    text = db.Column(db.Text, nullable=False)
    created_date = db.Column(db.DateTime, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'rubrics': self.rubrics,
            'text': self.text,
            'created_date': self.created_date.isoformat(),
        }
