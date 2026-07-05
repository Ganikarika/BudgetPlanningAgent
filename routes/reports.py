import csv
from io import StringIO, BytesIO
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, request, flash, session, make_response
from utils.db import db
from models.user import User
from models.income import Income
from models.expense import Expense
from models.budget import Budget
from models.saving import Saving
from utils.helpers import login_required, get_logged_in_user
from services.analysis import get_monthly_summary, get_category_wise_analysis, get_financial_highlights

# ReportLab libraries for PDF export
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/')
@login_required
def index():
    user_id = session['user_id']
    
    # Load analysis data using services
    summary = get_monthly_summary(user_id)
    category_ranking = get_category_wise_analysis(user_id)
    highlights = get_financial_highlights(user_id)
    
    return render_template(
        'reports.html',
        summary=summary,
        category_ranking=category_ranking,
        highlights=highlights
    )

@reports_bp.route('/export/csv/<report_type>')
@login_required
def export_csv(report_type):
    user_id = session['user_id']
    si = StringIO()
    cw = csv.writer(si)
    
    if report_type == 'expenses':
        cw.writerow(['Expense ID', 'Category', 'Amount (INR)', 'Description', 'Date'])
        expenses = Expense.query.filter_by(user_id=user_id).order_by(Expense.date.desc()).all()
        for e in expenses:
            cw.writerow([e.expense_id, e.category, float(e.amount), e.description or '', e.date.strftime('%Y-%m-%d')])
        filename = f"expense_report_{datetime.today().strftime('%Y%m%d')}.csv"
        
    elif report_type == 'income':
        cw.writerow(['Income ID', 'Source', 'Amount (INR)', 'Date'])
        incomes = Income.query.filter_by(user_id=user_id).order_by(Income.date.desc()).all()
        for i in incomes:
            cw.writerow([i.income_id, i.source, float(i.amount), i.date.strftime('%Y-%m-%d')])
        filename = f"income_report_{datetime.today().strftime('%Y%m%d')}.csv"
        
    else:
        cw.writerow(['Financial Summary Metric', 'Value'])
        summary = get_monthly_summary(user_id)
        cw.writerow(['Monthly Income Baseline', summary['current_month_income']])
        cw.writerow(['Total Expenses logged', summary['current_month_expenses']])
        cw.writerow(['Remaining Balance (Savings)', summary['remaining_budget']])
        cw.writerow(['Savings Percentage', f"{summary['savings_percentage']}%"])
        cw.writerow(['Average Spend per transaction', summary['average_transaction_spend']])
        filename = f"financial_summary_{datetime.today().strftime('%Y%m%d')}.csv"
        
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = f"attachment; filename={filename}"
    output.headers["Content-type"] = "text/csv"
    return output

@reports_bp.route('/export/pdf')
@login_required
def export_pdf():
    user_id = session['user_id']
    user = User.query.get(user_id)
    budget = Budget.query.filter_by(user_id=user_id).first()
    summary = get_monthly_summary(user_id)
    categories = get_category_wise_analysis(user_id)
    goals = Saving.query.filter_by(user_id=user_id).all()
    highlights = get_financial_highlights(user_id)
    
    try:
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )
        story = []
        
        styles = getSampleStyleSheet()
        
        # Color palette
        primary_color = colors.HexColor("#1A365D")  # Dark Blue
        secondary_color = colors.HexColor("#2B6CB0") # Medium Blue
        accent_color = colors.HexColor("#C53030")   # Crimson
        neutral_light = colors.HexColor("#EDF2F7")  # Cool Grey
        
        # Paragraph styles
        title_style = ParagraphStyle(
            'DocTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=22,
            textColor=primary_color,
            spaceAfter=5
        )
        subtitle_style = ParagraphStyle(
            'DocSubTitle',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=11,
            textColor=colors.HexColor("#4A5568"),
            spaceAfter=20
        )
        h2_style = ParagraphStyle(
            'H2',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=14,
            textColor=primary_color,
            spaceBefore=15,
            spaceAfter=8
        )
        body_style = ParagraphStyle(
            'Body',
            parent=styles['BodyText'],
            fontName='Helvetica',
            fontSize=10,
            spaceAfter=6
        )
        
        story.append(Paragraph("AI-POWERED BUDGET PLANNING AGENT", title_style))
        story.append(Paragraph(f"Monthly Financial Report | Prepared for: {user.name} | Generated: {datetime.today().strftime('%B %d, %Y')}", subtitle_style))
        story.append(Spacer(1, 10))
        
        # Summary Overview
        story.append(Paragraph("1. Monthly Overview Summary", h2_style))
        summary_data = [
            ["Metric Detail", "Value"],
            ["Monthly Income Target", f"Rs. {float(budget.monthly_income if budget else 0.00):,.2f}"],
            ["Current Monthly Expenses", f"Rs. {summary['current_month_expenses']:,.2f}"],
            ["Remaining Balance (Net Savings)", f"Rs. {summary['remaining_budget']:,.2f}"],
            ["Savings Percentage Achieved", f"{summary['savings_percentage']}%"],
            ["Average Expense Transaction Value", f"Rs. {summary['average_transaction_spend']:,.2f}"]
        ]
        t_summary = Table(summary_data, colWidths=[280, 180])
        t_summary.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (1,0), primary_color),
            ('TEXTCOLOR', (0,0), (1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('BOTTOMPADDING', (0,0), (-1,0), 6),
            ('BACKGROUND', (0,1), (-1,-1), neutral_light),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
            ('FONTNAME', (0,0), (1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('BOTTOMPADDING', (0,1), (-1,-1), 5),
        ]))
        story.append(t_summary)
        story.append(Spacer(1, 15))
        
        # Category Aggregates
        story.append(Paragraph("2. Expense Breakdown by Category", h2_style))
        if categories:
            cat_data = [["Expense Category", "Total Logged (INR)", "Percentage Share"]]
            for c in categories:
                cat_data.append([c['category'], f"Rs. {c['total']:,.2f}", f"{c['percentage']}%"])
            t_cat = Table(cat_data, colWidths=[180, 140, 140])
            t_cat.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (2,0), secondary_color),
                ('TEXTCOLOR', (0,0), (2,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
                ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F7FAFC")]),
                ('FONTSIZE', (0,0), (-1,-1), 9),
                ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ]))
            story.append(t_cat)
        else:
            story.append(Paragraph("No expenses recorded yet for the current reporting period.", body_style))
        story.append(Spacer(1, 15))
        
        # Highlights & Savings Goals
        story.append(Paragraph("3. Transaction Highlights & Savings Goals", h2_style))
        story.append(Paragraph(f"• <b>Highest Single Expense:</b> {highlights['highest_expense']['category']} - Rs. {highlights['highest_expense']['amount']:,.2f} ({highlights['highest_expense']['description']})", body_style))
        story.append(Paragraph(f"• <b>Lowest Single Expense:</b> {highlights['lowest_expense']['category']} - Rs. {highlights['lowest_expense']['amount']:,.2f} ({highlights['lowest_expense']['description']})", body_style))
        story.append(Spacer(1, 10))
        
        if goals:
            goal_data = [["Savings Goal Objective", "Target Goal (INR)", "Current Saved (INR)", "Target Deadline", "Status"]]
            for g in goals:
                goal_data.append([g.goal, f"Rs. {float(g.target_amount):,.2f}", f"Rs. {float(g.current_amount):,.2f}", g.deadline.strftime('%b %d, %Y'), f"{g.completion_percentage}%"])
            t_goals = Table(goal_data, colWidths=[140, 85, 85, 90, 60])
            t_goals.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (4,0), accent_color),
                ('TEXTCOLOR', (0,0), (4,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E0")),
                ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#FFF5F5")]),
                ('FONTSIZE', (0,0), (-1,-1), 9),
                ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ]))
            story.append(t_goals)
        else:
            story.append(Paragraph("No active savings goals found.", body_style))
            
        doc.build(story)
        buffer.seek(0)
        
        response = make_response(buffer.getvalue())
        response.headers["Content-Disposition"] = f"attachment; filename=financial_report_{user.name.replace(' ', '_')}.pdf"
        response.headers["Content-type"] = "application/pdf"
        return response
        
    except Exception as pdf_ex:
        # Fallback to general HTML printed version if PDF library crashes
        return f"<h2>PDF Generation Error</h2><p>{pdf_ex}</p><p>Please use browser standard printing settings (Ctrl+P) on the Reports page to save as PDF.</p>", 500
