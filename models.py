from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    role = db.Column(db.String(50))


class Compliance(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(200), nullable=False)
    due_date = db.Column(db.String(100), nullable=False)

    month = db.Column(db.String(20))
    year = db.Column(db.Integer)
    category = db.Column(db.String(50))

    payment_date = db.Column(db.String(50))
    challan_number = db.Column(db.String(100))

    status = db.Column(db.String(50), nullable=False)
    criticality = db.Column(db.String(50), nullable=False)
    remarks = db.Column(db.String(500))

    finance_head_approval = db.Column(
        db.String(100),
        default="Pending"
    )

    ceo_remarks = db.Column(db.String(500))
    observations = db.Column(db.String(500))


class AuditQuery(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    compliance_name = db.Column(db.String(200))
    question = db.Column(db.String(500))
    reply = db.Column(db.String(500))


class Revenue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(200))
    amount = db.Column(db.Float)
    date = db.Column(db.String(100))
    description = db.Column(db.String(500))


class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    expense_name = db.Column(db.String(200))
    amount = db.Column(db.Float)
    date = db.Column(db.String(100))
    description = db.Column(db.String(500))


class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    document_name = db.Column(db.String(200))
    filename = db.Column(db.String(500))
    upload_date = db.Column(db.String(100))