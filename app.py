import pandas as pd
from flask import Flask, render_template, request, redirect, send_file, session
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from models import db, User, Compliance, AuditQuery, Revenue, Expense, Document
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)
app.secret_key = "freshlabs_secret_key"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///finance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
with app.app_context():

    db.create_all()

    if Compliance.query.count() == 0:

        months = [
            "January","February","March",
            "April","May","June",
            "July","August","September",
            "October","November","December"
        ]

        compliances = []

        for year in [datetime.now().year]:
 
            for month in months:

                compliances.append(
                    Compliance(
                        name="GST Return GSTR-1",
                        due_date=f"11-{month}-{year}",
                        month=month,
                        year=year,
                        category="Monthly",
                        status="Pending",
                        criticality="High",
                        remarks=""
                    )
                )

                compliances.append(
                    Compliance(
                        name="GST Return GSTR-3B",
                        due_date=f"20-{month}-{year}",
                        month=month,
                        year=year,
                        category="Monthly",
                        status="Pending",
                        criticality="High",
                        remarks=""
                    )
                )

                compliances.append(
                    Compliance(
                        name="TDS Payment",
                        due_date=f"07-{month}-{year}",
                        month=month,
                        year=year,
                        category="Monthly",
                        status="Pending",
                        criticality="High",
                        remarks=""
                    )
                )

                compliances.append(
                    Compliance(
                        name="PF Contribution",
                        due_date=f"15-{month}-{year}",
                        month=month,
                        year=year,
                        category="Monthly",
                        status="Pending",
                        criticality="High",
                        remarks=""
                    )
                )

                compliances.append(
                    Compliance(
                        name="ESI Contribution",
                        due_date=f"15-{month}-{year}",
                        month=month,
                        year=year,
                        category="Monthly",
                        status="Pending",
                        criticality="High",
                        remarks=""
                    )
                )

                compliances.append(
                    Compliance(
                        name="Professional Tax",
                        due_date=f"20-{month}-{year}",
                        month=month,
                        year=year,
                        category="Monthly",
                        status="Pending",
                        criticality="Medium",
                        remarks=""
                    )
                )

            compliances.append(
                Compliance(
                    name="Income Tax Return",
                    due_date=f"31-July-{year}",
                    month="July",
                    year=year,
                    category="Annual",
                    status="Pending",
                    criticality="High",
                    remarks=""
                )
            )

            compliances.append(
                Compliance(
                    name="Tax Audit",
                    due_date=f"30-September-{year}",
                    month="September",
                    year=year,
                    category="Annual",
                    status="Pending",
                    criticality="High",
                    remarks=""
                )
            )

            compliances.append(
                Compliance(
                    name="ROC Annual Return",
                    due_date=f"30-November-{year}",
                    month="November",
                    year=year,
                    category="Annual",
                    status="Pending",
                    criticality="High",
                    remarks=""
                )
            )

            compliances.append(
                Compliance(
                    name="Financial Statement Filing",
                    due_date=f"30-October-{year}",
                    month="October",
                    year=year,
                    category="Annual",
                    status="Pending",
                    criticality="High",
                    remarks=""
                )
            )

        db.session.add_all(compliances)
        db.session.commit()
    # db.session.add_all(compliances)
    # db.session.commit()

    # Create Default Users

    if not User.query.first():

        users = [

            User(
                email="finance@company.com",
                password="finance123",
                role="finance"
            ),

            User(
                email="auditor@company.com",
                password="auditor123",
                role="auditor"
            ),

            User(
                email="ceo@company.com",
                password="ceo123",
                role="ceo"
            )

        ]

        db.session.add_all(users)
        db.session.commit()


# ---------------- HOME ----------------

@app.route("/")
def home():
    return render_template("login.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():

    email = request.form["email"]
    password = request.form["password"]

    user = User.query.filter_by(
        email=email,
        password=password
    ).first()

    if user:

        session["role"] = user.role

        if user.role == "finance":
            return redirect("/finance")

        elif user.role == "auditor":
            return redirect("/auditor")

        elif user.role == "ceo":
            return redirect("/ceo")

    return render_template(
        "login.html",
        error="Invalid Email or Password"
    )

# ---------------- DASHBOARDS ----------------

@app.route("/finance")
def finance():

    if session.get("role") != "finance":
        return redirect("/")
    total_revenue = sum(
        item.amount
        for item in Revenue.query.all()
    )

    total_expense = sum(
        item.amount
        for item in Expense.query.all()
    )

    pending_count = Compliance.query.filter_by(
        status="Pending"
    ).count()

    compliance_count = Compliance.query.count()

    return render_template(
        "finance_dashboard.html",
        total_revenue=total_revenue,
        total_expense=total_expense,
        pending_count=pending_count,
        compliance_count=compliance_count
    )


@app.route("/auditor")
def auditor():

    if session.get("role") != "auditor":
        return redirect("/")

    compliances = Compliance.query.all()

    total_compliances = len(compliances)

    audit_reviews = Compliance.query.filter(
        Compliance.status == "Pending"
    ).count()

    active_records = Compliance.query.filter(
        Compliance.status != "Completed"
    ).count()

    return render_template(
        "auditor_dashboard.html",
        compliances=compliances,
        total_compliances=total_compliances,
        audit_reviews=audit_reviews,
        active_records=active_records
    )

@app.route("/ceo")
def ceo():
    if session.get("role") != "ceo":
         return redirect("/")

    total_revenue = sum(
        item.amount
        for item in Revenue.query.all()
    )

    total_expense = sum(
        item.amount
        for item in Expense.query.all()
    )

    net_profit = total_revenue - total_expense

    compliance_count = Compliance.query.count()
    compliances = Compliance.query.all()

    audit_count = AuditQuery.query.count()

    paid_count = Compliance.query.filter_by(
        status="Paid"
    ).count()

    pending_count = Compliance.query.filter_by(
        status="Pending"
    ).count()

    overdue_count = Compliance.query.filter_by(
        status="Overdue"
    ).count()

    return render_template(
        "ceo_dashboard.html",

        total_revenue=total_revenue,
        total_expense=total_expense,
        net_profit=net_profit,

        compliance_count=compliance_count,
        audit_count=audit_count,

        paid_count=paid_count,
        pending_count=pending_count,
        overdue_count=overdue_count,
compliances=compliances
)
# ---------------- COMPLIANCE ----------------
@app.route("/compliance")
def compliance():

    month = request.args.get("month")
    year = request.args.get("year")
    search = request.args.get("search")

    query = Compliance.query

    current_year = 2026

    if not year:
        query = query.filter_by(year=current_year)

    if month:
        query = query.filter_by(month=month)

    if year:
        query = query.filter_by(year=int(year))

    if search:
        query = query.filter(
            Compliance.name.ilike(f"%{search}%")
        )

    today = datetime.today()

    for item in Compliance.query.all():

        try:
            due = datetime.strptime(
                item.due_date,
                "%d-%m-%Y"
            )

            if due < today and item.status == "Pending":
                item.status = "Overdue"

        except:
            pass

    db.session.commit()

    compliances = query.all()

    paid_count = query.filter_by(status="Paid").count()
    pending_count = query.filter_by(status="Pending").count()
    overdue_count = query.filter_by(status="Overdue").count()
    return render_template(
        "compliance.html",
        compliances=compliances,
        paid_count=paid_count,
        pending_count=pending_count,
        overdue_count=overdue_count
    )
@app.route("/add-compliance", methods=["POST"])
def add_compliance():

    compliance = Compliance(
    name=request.form["name"],
    due_date=request.form["due_date"],

    month=request.form["month"],
    year=int(request.form["year"]),
    category=request.form["category"],

    payment_date=request.form["payment_date"],
    challan_number=request.form["challan_number"],

    status=request.form["status"],
    criticality=request.form["criticality"],
    remarks=request.form["remarks"]
)

    db.session.add(compliance)
    db.session.commit()

    return redirect("/compliance")


@app.route("/delete-compliance/<int:id>")
def delete_compliance(id):

    compliance = Compliance.query.get(id)

    if compliance:
        db.session.delete(compliance)
        db.session.commit()

    return redirect("/compliance")


@app.route("/edit-compliance/<int:id>", methods=["GET", "POST"])
def edit_compliance(id):

    compliance = Compliance.query.get_or_404(id)

    if request.method == "POST":

            
        compliance.status = request.form["status"]
        compliance.month = request.form["month"]
        compliance.year = int(request.form["year"])
        compliance.category = request.form["category"]
        compliance.payment_date = request.form["payment_date"]
        compliance.challan_number = request.form["challan_number"]
        compliance.remarks = request.form["remarks"]

        db.session.commit()

        return redirect("/compliance")

    return render_template(
        "edit_compliance.html",
        compliance=compliance
    )

# ---------------- AUDIT QUERIES ----------------

# ---------------- AUDIT QUERIES ----------------

@app.route("/audit")
def audit():

    if session.get("role") not in ["finance", "auditor", "ceo"]:
        return redirect("/")

    queries = AuditQuery.query.all()

    return render_template(
        "audit_queries.html",
        queries=queries
    )


@app.route("/add-query", methods=["POST"])
def add_query():

    if session.get("role") != "auditor":
        return redirect("/")

    query = AuditQuery(
        compliance_name=request.form["compliance_name"],
        question=request.form["question"],
        reply="Pending"
    )

    db.session.add(query)
    db.session.commit()

    return redirect("/audit")

    query = AuditQuery(
        compliance_name=request.form["compliance_name"],
        question=request.form["question"],
        reply="Pending"
    )

    db.session.add(query)
    db.session.commit()

    return redirect("/audit")


@app.route("/reply-query/<int:id>", methods=["GET", "POST"])
def reply_query(id):

    query = AuditQuery.query.get_or_404(id)

    if request.method == "POST":

        query.reply = request.form["reply"]

        db.session.commit()

        return redirect("/audit")

    return render_template(
        "reply_query.html",
        query=query
    )
@app.route("/delete-query/<int:id>")
def delete_query(id):

    if session.get("role") != "auditor":
        return redirect("/")

    query = AuditQuery.query.get_or_404(id)

    db.session.delete(query)
    db.session.commit()

    return redirect("/audit")
# ---------------- REVENUE ----------------

@app.route("/revenue")
def revenue():

    revenues = Revenue.query.all()

    return render_template(
        "revenue.html",
        revenues=revenues
    )


@app.route("/add-revenue", methods=["POST"])
def add_revenue():

    revenue = Revenue(
        source=request.form["source"],
        amount=float(request.form["amount"]),
        date=request.form["date"],
        description=request.form["description"]
    )

    db.session.add(revenue)
    db.session.commit()

    return redirect("/revenue")


# ---------------- EXPENSE ----------------

@app.route("/expense")
def expense():

    expenses = Expense.query.all()

    return render_template(
        "expense.html",
        expenses=expenses
    )


@app.route("/add-expense", methods=["POST"])
def add_expense():

    expense = Expense(
        expense_name=request.form["expense_name"],
        amount=float(request.form["amount"]),
        date=request.form["date"],
        description=request.form["description"]
    )

    db.session.add(expense)
    db.session.commit()

    return redirect("/expense")


# ---------------- RUN APP ----------------
# ---------------- DOCUMENT MANAGEMENT ----------------

@app.route("/documents")
def documents():

    docs = Document.query.all()

    return render_template(
        "documents.html",
        docs=docs
    )


@app.route("/upload-document", methods=["POST"])
def upload_document():

    file = request.files["file"]

    if file:

        filename = secure_filename(file.filename)

        upload_path = os.path.join(
            "uploads",
            filename
        )

        file.save(upload_path)

        document = Document(

            document_name=request.form["document_name"],

            filename=filename,

            upload_date=datetime.now().strftime(
                "%d-%m-%Y"
            )

        )

        db.session.add(document)

        db.session.commit()

    return redirect("/documents")

@app.route(
    "/review-compliance/<int:id>",
    methods=["GET","POST"]
)
def review_compliance(id):

    compliance = Compliance.query.get_or_404(id)

    if request.method == "POST":

        compliance.finance_head_approval = request.form["approval"]
        compliance.ceo_remarks = request.form["remarks"]
        compliance.observations = request.form["observations"]

        db.session.commit()

        return redirect("/ceo-compliance")

    return render_template(
        "review_compliance.html",
        compliance=compliance
    )
@app.route("/ceo-compliance")
def ceo_compliance():

    compliances = Compliance.query.all()

    return render_template(
        "ceo_compliance.html",
        compliances=compliances
    )

@app.route("/revenue-report")
def revenue_report():

    revenues = Revenue.query.all()

    pdf_file = "reports/revenue_report.pdf"

    doc = SimpleDocTemplate(pdf_file)

    styles = getSampleStyleSheet()

    content = []

    content.append(
        Paragraph(
            "Revenue Report",
            styles["Title"]
        )
    )

    for item in revenues:

        text = f"""
        Source: {item.source}<br/>
        Amount: Rs. {item.amount}<br/>
        Date: {item.date}<br/>
        Description: {item.description}<br/><br/>
        """

        content.append(
            Paragraph(
                text,
                styles["BodyText"]
            )
        )

    doc.build(content)

    return send_file(
        pdf_file,
        as_attachment=True
    )

    content.append(
        Paragraph(
            "Revenue Report",
            styles["Title"]
        )
    )

    for item in revenues:

        text = f"""
        Source: {item.source}<br/>
        Amount: ₹{item.amount}<br/>
        Date: {item.date}<br/>
        Description: {item.description}<br/><br/>
        """

        content.append(
            Paragraph(
                text,
                styles["BodyText"]
            )
        )

    doc.build(content)

    return "Revenue Report Generated Successfully!"
@app.route("/compliance-report")
def compliance_report():

    compliances = Compliance.query.all()

    pdf_file = "reports/compliance_report.pdf"

    doc = SimpleDocTemplate(pdf_file)

    styles = getSampleStyleSheet()

    content = []

    content.append(
        Paragraph(
            "Compliance Report",
            styles["Title"]
        )
    )

    for item in compliances:

        text = f"""
        Compliance: {item.name}<br/>
        Due Date: {item.due_date}<br/>
        Status: {item.status}<br/>
        Criticality: {item.criticality}<br/>
        Remarks: {item.remarks}<br/>
        Approval: {item.finance_head_approval}<br/>
        CEO Remarks: {item.ceo_remarks}<br/>
        Observations: {item.observations}<br/><br/>
        """

        content.append(
            Paragraph(
                text,
                styles["BodyText"]
            )
        )

    doc.build(content)

    return send_file(
        pdf_file,
        as_attachment=True
    )
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")
@app.route("/export-compliance")
def export_compliance():

    compliances = Compliance.query.all()

    data = []

    for item in compliances:

        data.append({

            "ID": item.id,
            "Compliance": item.name,
            "Due Date": item.due_date,
            "Status": item.status,
            "Criticality": item.criticality,
            "Remarks": item.remarks,
            "Approval": item.finance_head_approval,
            "CEO Remarks": item.ceo_remarks,
            "Observations": item.observations

        })

    df = pd.DataFrame(data)

    file_path = "reports/compliance_report.xlsx"

    df.to_excel(file_path, index=False)

    return send_file(
        file_path,
        as_attachment=True
    )
if __name__ == "__main__":
    app.run(debug=True)