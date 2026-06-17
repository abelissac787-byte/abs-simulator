import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
import numpy as np
import io
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, Image, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import Flowable
from PIL import Image as PILImage

# ── Colour palette ──────────────────────────────────────────────────────────
NAVY    = colors.HexColor('#0D2B5E')
TEAL    = colors.HexColor('#1D9E75')
BLUE    = colors.HexColor('#378ADD')
AMBER   = colors.HexColor('#BA7517')
RED     = colors.HexColor('#E24B4A')
LGRAY   = colors.HexColor('#F4F4F2')
MGRAY   = colors.HexColor('#888780')
DGRAY   = colors.HexColor('#3D3D3A')
WHITE   = colors.white

W, H = A4

# ── Helper: matplotlib fig -> ReportLab Image ───────────────────────────────
def fig_to_image(fig, width_pt=480, dpi=150):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=dpi, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close(fig)
    buf.seek(0)
    with PILImage.open(buf) as pil_img:
        px_w, px_h = pil_img.size
    buf.seek(0)
    height_pt = min(width_pt * px_h / max(px_w, 1), 235)
    img = Image(buf, width=width_pt, height=height_pt)
    img.hAlign = 'CENTER'
    return img

# ── Style sheet ─────────────────────────────────────────────────────────────
def make_styles():
    base = getSampleStyleSheet()
    def S(name, parent='Normal', **kw):
        s = ParagraphStyle(name, parent=base[parent], **kw)
        return s

    return {
        'cover_title': S('cover_title', 'Title',
            fontSize=28, textColor=WHITE, leading=36,
            fontName='Helvetica-Bold', alignment=TA_LEFT),
        'cover_sub': S('cover_sub', 'Normal',
            fontSize=13, textColor=colors.HexColor('#B5D4F4'),
            leading=20, fontName='Helvetica', alignment=TA_LEFT),
        'cover_meta': S('cover_meta', 'Normal',
            fontSize=10, textColor=colors.HexColor('#9FE1CB'),
            fontName='Helvetica', alignment=TA_LEFT),
        'h1': S('h1', 'Heading1',
            fontSize=16, textColor=NAVY, fontName='Helvetica-Bold',
            spaceBefore=18, spaceAfter=6, leading=20),
        'h2': S('h2', 'Heading2',
            fontSize=12, textColor=NAVY, fontName='Helvetica-Bold',
            spaceBefore=12, spaceAfter=4, leading=16),
        'h3': S('h3', 'Heading2',
            fontSize=10, textColor=DGRAY, fontName='Helvetica-Bold',
            spaceBefore=8, spaceAfter=3, leading=14),
        'body': S('body', 'Normal',
            fontSize=9.5, textColor=DGRAY, leading=15,
            fontName='Helvetica', spaceAfter=6, alignment=TA_JUSTIFY),
        'bullet': S('bullet', 'Normal',
            fontSize=9.5, textColor=DGRAY, leading=15,
            fontName='Helvetica', leftIndent=14, spaceAfter=3,
            bulletIndent=4),
        'caption': S('caption', 'Normal',
            fontSize=8.5, textColor=MGRAY, leading=12,
            fontName='Helvetica-Oblique', alignment=TA_CENTER,
            spaceAfter=8),
        'table_hdr': S('table_hdr', 'Normal',
            fontSize=8.5, textColor=WHITE, fontName='Helvetica-Bold',
            alignment=TA_CENTER),
        'table_cell': S('table_cell', 'Normal',
            fontSize=8.5, textColor=DGRAY, fontName='Helvetica',
            alignment=TA_CENTER),
        'table_left': S('table_left', 'Normal',
            fontSize=8.5, textColor=DGRAY, fontName='Helvetica',
            alignment=TA_LEFT),
        'kpi_label': S('kpi_label', 'Normal',
            fontSize=8, textColor=MGRAY, fontName='Helvetica',
            alignment=TA_CENTER),
        'kpi_value': S('kpi_value', 'Normal',
            fontSize=20, textColor=NAVY, fontName='Helvetica-Bold',
            alignment=TA_CENTER, leading=24),
        'kpi_sub': S('kpi_sub', 'Normal',
            fontSize=7.5, textColor=MGRAY, fontName='Helvetica',
            alignment=TA_CENTER),
        'highlight': S('highlight', 'Normal',
            fontSize=9.5, textColor=DGRAY, leading=15,
            fontName='Helvetica', leftIndent=10, rightIndent=10,
            spaceAfter=6),
        'toc_entry': S('toc_entry', 'Normal',
            fontSize=10, textColor=DGRAY, fontName='Helvetica',
            leading=18),
        'section_label': S('section_label', 'Normal',
            fontSize=8, textColor=TEAL, fontName='Helvetica-Bold',
            spaceAfter=2, leading=12),
    }

# ── Cover page flowable ─────────────────────────────────────────────────────
class CoverPage(Flowable):
    def __init__(self, styles):
        Flowable.__init__(self)
        self.styles = styles
        self.width = W
        self.height = H

    def draw(self):
        c = self.canv
        # Background
        c.setFillColor(NAVY)
        c.rect(0, 0, W, H, fill=1, stroke=0)
        # Teal accent bar
        c.setFillColor(TEAL)
        c.rect(0, H * 0.38, W, 5, fill=1, stroke=0)
        # Light blue decorative rectangle
        c.setFillColor(colors.HexColor('#0A2050'))
        c.rect(W * 0.6, H * 0.42, W * 0.5, H * 0.58, fill=1, stroke=0)
        # Diagonal accent
        c.setFillColor(colors.HexColor('#0F3070'))
        c.rect(0, 0, W, H * 0.38, fill=1, stroke=0)

        # Report type label
        c.setFillColor(TEAL)
        c.setFont('Helvetica-Bold', 8)
        c.drawString(40, H - 80, 'RESEARCH REPORT  |  AGENT-BASED SIMULATION')

        # Title block
        c.setFillColor(WHITE)
        c.setFont('Helvetica-Bold', 30)
        c.drawString(40, H - 140, 'DARMM-Calibrated')
        c.drawString(40, H - 175, 'ABS Simulation')
        c.setFont('Helvetica-Bold', 22)
        c.setFillColor(colors.HexColor('#B5D4F4'))
        c.drawString(40, H - 210, 'Comprehensive Analysis Report')

        # Divider
        c.setStrokeColor(TEAL)
        c.setLineWidth(1.5)
        c.line(40, H - 225, 200, H - 225)

        # Subtitle block
        c.setFillColor(colors.HexColor('#9FE1CB'))
        c.setFont('Helvetica', 11)
        c.drawString(40, H - 250, 'Digital Transformation Adoption in MSMEs')
        c.drawString(40, H - 265, 'Two-Dimensional DARMM State Space: Digital Maturity x LSS Maturity')

        # Meta info block (lower section)
        meta_y = H * 0.38 - 50
        c.setFillColor(WHITE)
        c.setFont('Helvetica-Bold', 9)
        items = [
            ('Population', '100 Synthetic MSMEs'),
            ('Horizon', '12 Months'),
            ('Scenario', 'Baseline + 10 Variants'),
            ('Target State', 'C / L4 (DARMM)'),
            ('Generated', '2026-06-14'),
            ('Seed', '42 (Reproducible)'),
        ]
        col_w = (W - 80) / 3
        for i, (label, value) in enumerate(items):
            col = i % 3
            row = i // 3
            x = 40 + col * col_w
            y = meta_y - row * 36
            c.setFillColor(colors.HexColor('#1A3A6E'))
            c.roundRect(x, y - 22, col_w - 12, 32, 4, fill=1, stroke=0)
            c.setFillColor(colors.HexColor('#9FE1CB'))
            c.setFont('Helvetica', 7)
            c.drawString(x + 8, y + 5, label.upper())
            c.setFillColor(WHITE)
            c.setFont('Helvetica-Bold', 9)
            c.drawString(x + 8, y - 12, value)

        # Footer
        c.setFillColor(colors.HexColor('#B5D4F4'))
        c.setFont('Helvetica', 8)
        c.drawString(40, 30, 'All data is synthetic and generated for academic research purposes only.')
        c.drawRightString(W - 40, 30, 'DARMM-ABS Simulation V2  |  Confidential Draft')

    def wrap(self, w, h):
        return (W, H)

# ── Section header band ─────────────────────────────────────────────────────
class SectionBand(Flowable):
    def __init__(self, title, subtitle='', color=NAVY):
        Flowable.__init__(self)
        self.title = title
        self.subtitle = subtitle
        self.color = color
        self._width = W - 80

    def wrap(self, w, h):
        return (self._width, 36)

    def draw(self):
        c = self.canv
        c.setFillColor(self.color)
        c.roundRect(0, 0, self._width, 32, 4, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont('Helvetica-Bold', 12)
        c.drawString(12, 18, self.title)
        if self.subtitle:
            c.setFont('Helvetica', 8)
            c.setFillColor(colors.HexColor('#B5D4F4'))
            c.drawString(12, 6, self.subtitle)

# ── KPI card row ────────────────────────────────────────────────────────────
def kpi_table(kpis, styles):
    """kpis = list of (label, value, sub)"""
    col_w = (W - 80) / len(kpis)
    rows = [[]]
    for label, value, sub in kpis:
        cell = [
            Paragraph(value, styles['kpi_value']),
            Paragraph(label, styles['kpi_label']),
            Paragraph(sub, styles['kpi_sub']),
        ]
        rows[0].append(cell)

    t = Table(rows, colWidths=[col_w] * len(kpis))
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), LGRAY),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [LGRAY]),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#D3D1C7')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#D3D1C7')),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    return t

# ── Chart generators ────────────────────────────────────────────────────────
CHART_STYLE = {
    'font.family': 'DejaVu Sans',
    'font.size': 9,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.grid': True,
    'grid.color': '#E8E8E4',
    'grid.linewidth': 0.6,
    'axes.labelcolor': '#3D3D3A',
    'xtick.color': '#888780',
    'ytick.color': '#888780',
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
}

def make_maturity_growth_chart():
    months = list(range(1, 13))
    avg = [24.58, 28.28, 35.14, 44.35, 51.2, 58.18, 63.38, 66.17, 67.69, 69.33, 70.79, 71.66]
    med = [19.14, 25.39, 34.44, 44.1, 52.07, 59.94, 66.93, 69.73, 71.94, 74.24, 75.29, 76.0]
    dig = [0.41, 0.41, 0.43, 0.47, 0.59, 0.85, 1.08, 1.18, 1.23, 1.32, 1.36, 1.38]
    lss = [1.03, 1.09, 1.44, 1.88, 2.19, 2.53, 2.72, 2.84, 2.87, 2.90, 2.96, 3.0]

    with plt.rc_context(CHART_STYLE):
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
        ax1.fill_between(months, avg, alpha=0.12, color='#0D2B5E')
        ax1.plot(months, avg, 'o-', color='#0D2B5E', lw=2, ms=5, label='Average composite')
        ax1.plot(months, med, 's--', color='#1D9E75', lw=1.5, ms=4, label='Median composite')
        ax1.set_xlabel('Month')
        ax1.set_ylabel('Composite Maturity Score')
        ax1.set_title('Composite Maturity Growth Over 12 Months', fontweight='bold', fontsize=10)
        ax1.set_xlim(1, 12)
        ax1.set_ylim(0, 100)
        ax1.legend(fontsize=8)
        ax1.annotate('Start: 24.6', xy=(1, 24.58), xytext=(2.5, 15),
                     arrowprops=dict(arrowstyle='->', color='#888780', lw=0.8),
                     fontsize=7.5, color='#888780')
        ax1.annotate('End: 71.7', xy=(12, 71.66), xytext=(10, 80),
                     arrowprops=dict(arrowstyle='->', color='#0D2B5E', lw=0.8),
                     fontsize=7.5, color='#0D2B5E')

        ax2.plot(months, dig, 'o-', color='#378ADD', lw=2, ms=5, label='Digital index')
        ax2.plot(months, lss, 's-', color='#BA7517', lw=2, ms=5, label='LSS index')
        ax2.set_xlabel('Month')
        ax2.set_ylabel('Average Index Value')
        ax2.set_title('Digital vs LSS Index Growth', fontweight='bold', fontsize=10)
        ax2.set_xlim(1, 12)
        ax2.legend(fontsize=8)

        plt.tight_layout(pad=1.5)
    return fig

def make_scenario_chart():
    scenarios = [
        ('Industry 4.0 incentive', 80.16, '#1D9E75'),
        ('Rapid tech adoption', 78.88, '#1D9E75'),
        ('National digitalization', 78.2, '#378ADD'),
        ('Tech vendor boom', 78.01, '#378ADD'),
        ('Market expansion', 76.89, '#378ADD'),
        ('Govt funding increase', 76.79, '#378ADD'),
        ('Baseline', 71.66, '#888780'),
        ('Supply chain disruptions', 67.16, '#BA7517'),
        ('Economic downturn', 64.29, '#E24B4A'),
        ('Workforce shortage', 63.1, '#E24B4A'),
        ('Skilled labour crisis', 58.94, '#E24B4A'),
    ]
    labels = [s[0] for s in scenarios]
    values = [s[1] for s in scenarios]
    clrs = [s[2] for s in scenarios]

    with plt.rc_context(CHART_STYLE):
        fig, ax = plt.subplots(figsize=(10, 5.5))
        bars = ax.barh(range(len(labels)), values, color=clrs, height=0.65, edgecolor='white', linewidth=0.5)
        ax.set_yticks(range(len(labels)))
        ax.set_yticklabels(labels, fontsize=8.5)
        ax.set_xlabel('Average Composite Maturity Score')
        ax.set_title('Scenario Comparison — Average Composite Maturity', fontweight='bold', fontsize=10)
        ax.set_xlim(0, 95)
        ax.invert_yaxis()
        # Baseline line
        ax.axvline(71.66, color='#888780', lw=1, ls='--', alpha=0.7)
        ax.text(71.66 + 0.5, -0.6, 'Baseline\n71.7', fontsize=7, color='#888780')
        for bar, val in zip(bars, values):
            ax.text(val + 0.5, bar.get_y() + bar.get_height()/2,
                    f'{val:.1f}', va='center', fontsize=8, color='#3D3D3A')
        plt.tight_layout(pad=1.2)
    return fig

def make_adoption_chart():
    categories = [
        'Visual Management', 'Spreadsheet Tracking', 'Manual OEE Tracking',
        'Awareness Workshops', '5S', 'Paper Checklists',
        'Workforce Training', 'Digital Inventory', 'Kaizen',
        'Digital Checklists', 'Digital Defect Logs', 'DMAIC',
        'Data Analytics', 'Supply Chain Digitization'
    ]
    adoption = [0.4767, 0.456, 0.3887, 0.3518, 0.3091, 0.2724,
                0.2647, 0.2011, 0.1985, 0.1942, 0.1679, 0.1506, 0.0859, 0.0579]
    success  = [0.4132, 0.4182, 0.4118, 0.5287, 0.5581, 0.4512,
                0.5263, 0.5522, 0.52, 0.6, 0.4545, 0.4848, 0.3846, 0.3]

    x = np.arange(len(categories))
    w = 0.38

    with plt.rc_context(CHART_STYLE):
        fig, ax = plt.subplots(figsize=(11, 5))
        b1 = ax.bar(x - w/2, [a*100 for a in adoption], w, label='Adoption rate (%)',
                    color='#378ADD', edgecolor='white', linewidth=0.4)
        b2 = ax.bar(x + w/2, [s*100 for s in success], w, label='Success rate (%)',
                    color='#1D9E75', edgecolor='white', linewidth=0.4)
        ax.set_xticks(x)
        ax.set_xticklabels(categories, rotation=40, ha='right', fontsize=7.5)
        ax.set_ylabel('Rate (%)')
        ax.set_title('Category Adoption Rate vs Project Success Rate', fontweight='bold', fontsize=10)
        ax.legend(fontsize=8)
        ax.set_ylim(0, 75)
        plt.tight_layout(pad=1.2)
    return fig

def make_sensitivity_chart():
    adopt_mult = [0.75, 0.8333, 0.9167, 1.0, 1.083, 1.167, 1.25]
    adopt_mat  = [69.31, 69.88, 71.8, 71.66, 73.88, 72.15, 72.31]
    cost_mult  = [0.75, 0.8333, 0.9167, 1.0, 1.083, 1.167, 1.25]
    cost_mat   = [76.02, 74.34, 72.01, 71.66, 70.25, 69.39, 67.43]

    with plt.rc_context(CHART_STYLE):
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
        ax1.plot([x*100 for x in adopt_mult], adopt_mat, 'o-', color='#378ADD', lw=2, ms=6)
        ax1.axhline(71.66, color='#888780', lw=1, ls='--', alpha=0.7)
        ax1.fill_between([x*100 for x in adopt_mult], adopt_mat, 71.66, alpha=0.1, color='#378ADD')
        ax1.set_xlabel('Adoption multiplier (%)')
        ax1.set_ylabel('Avg composite maturity')
        ax1.set_title('Sensitivity: Adoption Multiplier', fontweight='bold', fontsize=10)
        ax1.annotate('Baseline', xy=(100, 71.66), xytext=(82, 74),
                     arrowprops=dict(arrowstyle='->', color='#888780', lw=0.8),
                     fontsize=7.5, color='#888780')

        ax2.plot([x*100 for x in cost_mult], cost_mat, 'o-', color='#E24B4A', lw=2, ms=6)
        ax2.axhline(71.66, color='#888780', lw=1, ls='--', alpha=0.7)
        ax2.fill_between([x*100 for x in cost_mult], cost_mat, 71.66, alpha=0.1, color='#E24B4A')
        ax2.set_xlabel('Cost multiplier (%)')
        ax2.set_ylabel('Avg composite maturity')
        ax2.set_title('Sensitivity: Cost Multiplier', fontweight='bold', fontsize=10)
        ax2.annotate('Baseline', xy=(100, 71.66), xytext=(82, 74),
                     arrowprops=dict(arrowstyle='->', color='#888780', lw=0.8),
                     fontsize=7.5, color='#888780')
        plt.tight_layout(pad=1.5)
    return fig

def make_bottleneck_chart():
    labels = ['Low affordability', 'High complexity', 'Low readiness',
              'High risk', 'Low skills', 'Low capacity']
    values = [81.44, 13.08, 10.06, 4.762, 2.502, 0.2152]
    clrs   = ['#E24B4A', '#BA7517', '#BA7517', '#888780', '#888780', '#888780']

    with plt.rc_context(CHART_STYLE):
        fig, ax = plt.subplots(figsize=(8, 3.5))
        bars = ax.barh(labels, values, color=clrs, height=0.55, edgecolor='white')
        ax.set_xlabel('Share of blocked decisions (%)')
        ax.set_title('Adoption Bottlenecks — Share of Non-Adoption Reasons', fontweight='bold', fontsize=10)
        ax.invert_yaxis()
        for bar, val in zip(bars, values):
            ax.text(val + 0.4, bar.get_y() + bar.get_height()/2,
                    f'{val:.1f}%', va='center', fontsize=8.5, color='#3D3D3A')
        ax.set_xlim(0, 95)
        plt.tight_layout(pad=1.2)
    return fig

def make_roi_chart():
    cats = ['Manual OEE', 'Awareness W/shops', 'Visual Mgmt', 'Spreadsheet',
            '5S', 'Digital Checklists', 'Kaizen', 'DMAIC',
            'Digital Inventory', 'Paper Checklists', 'Workforce Train.',
            'Digital Defect Logs', 'Data Analytics', 'Supply Chain']
    roi = [0.000385, 0.000336, 0.000304, 0.00028, 0.000272, 0.000252,
           0.000242, 0.000211, 0.000197, 0.000186, 0.000156, 0.000122, 0.000099, 0.000092]
    roi_scaled = [r * 1000 for r in roi]

    with plt.rc_context(CHART_STYLE):
        fig, ax = plt.subplots(figsize=(10, 4.5))
        clrs = ['#1D9E75' if r > 0.28 else '#378ADD' if r > 0.18 else '#888780' for r in roi_scaled]
        bars = ax.bar(range(len(cats)), roi_scaled, color=clrs, edgecolor='white', linewidth=0.4)
        ax.set_xticks(range(len(cats)))
        ax.set_xticklabels(cats, rotation=38, ha='right', fontsize=7.5)
        ax.set_ylabel('ROI Proxy (gain per unit cost × 10⁻³)')
        ax.set_title('ROI Proxy Estimates by Category', fontweight='bold', fontsize=10)
        for bar, val in zip(bars, roi_scaled):
            ax.text(bar.get_x() + bar.get_width()/2, val + 0.003,
                    f'{val:.3f}', ha='center', fontsize=6.5, color='#3D3D3A')
        plt.tight_layout(pad=1.2)
    return fig

def make_outcomes_pie():
    labels = ['Success\n48.4%', 'Partial success\n26.4%', 'Failure\n25.3%']
    sizes  = [48.35, 26.37, 25.27]
    clrs   = ['#1D9E75', '#BA7517', '#E24B4A']
    with plt.rc_context(CHART_STYLE):
        fig, ax = plt.subplots(figsize=(5, 4))
        wedges, texts = ax.pie(sizes, labels=labels, colors=clrs,
                               startangle=120, wedgeprops=dict(edgecolor='white', linewidth=1.5),
                               textprops=dict(fontsize=9))
        ax.set_title('Overall Project Outcomes', fontweight='bold', fontsize=10)
        plt.tight_layout()
    return fig

def make_scenario_prob_chart():
    scenarios = [
        ('Industry 4.0', 0.58), ('Rapid tech', 0.55),
        ('Natl digitalization', 0.56), ('Tech vendor', 0.55),
        ('Market expansion', 0.54), ('Govt funding', 0.54),
        ('Baseline', 0.43),
        ('Supply chain', 0.33), ('Economic downturn', 0.32),
        ('Workforce shortage', 0.24), ('Skilled labour crisis', 0.22),
    ]
    labels = [s[0] for s in scenarios]
    probs  = [s[1]*100 for s in scenarios]
    clrs   = ['#1D9E75']*6 + ['#888780'] + ['#E24B4A']*4

    with plt.rc_context(CHART_STYLE):
        fig, ax = plt.subplots(figsize=(9, 4.5))
        bars = ax.bar(range(len(labels)), probs, color=clrs, edgecolor='white', linewidth=0.4)
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=38, ha='right', fontsize=8)
        ax.set_ylabel('Probability of Reaching Target C/L4 (%)')
        ax.set_title('Target Attainment Probability by Scenario', fontweight='bold', fontsize=10)
        ax.axhline(43, color='#888780', lw=1, ls='--', alpha=0.7)
        ax.text(6.5, 44.5, 'Baseline 43%', fontsize=7.5, color='#888780')
        for bar, val in zip(bars, probs):
            ax.text(bar.get_x() + bar.get_width()/2, val + 0.5,
                    f'{val:.0f}%', ha='center', fontsize=8, color='#3D3D3A')
        plt.tight_layout(pad=1.2)
    return fig

# ── Highlighted call-out box ─────────────────────────────────────────────────
def callout(text, styles, bg=colors.HexColor('#E6F1FB'), border=BLUE):
    t = Table([[Paragraph(text, styles['highlight'])]], colWidths=[W - 80])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LINEBEFORE', (0, 0), (0, -1), 3, border),
        ('ROUNDEDCORNERS', [4]),
    ]))
    return t

# ── Generic styled data table ────────────────────────────────────────────────
def data_table(headers, rows, styles, col_widths=None):
    header_row = [Paragraph(h, styles['table_hdr']) for h in headers]
    data_rows = []
    for row in rows:
        data_rows.append([Paragraph(str(c), styles['table_cell']) for c in row])
    all_rows = [header_row] + data_rows

    if col_widths is None:
        col_widths = [(W - 80) / len(headers)] * len(headers)

    t = Table(all_rows, colWidths=col_widths, repeatRows=1)
    row_bg = []
    for i in range(1, len(data_rows) + 1):
        bg = LGRAY if i % 2 == 0 else WHITE
        row_bg.append(('BACKGROUND', (0, i), (-1, i), bg))

    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8.5),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWHEIGHT', (0, 0), (-1, -1), 18),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#D3D1C7')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LGRAY]),
    ] + row_bg))
    return t

# ── Page number footer callback ──────────────────────────────────────────────
def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(MGRAY)
    canvas.setFont('Helvetica', 7.5)
    canvas.drawString(40, 20, 'DARMM-ABS Simulation — Comprehensive Analysis Report  |  Synthetic Data')
    canvas.drawRightString(W - 40, 20, f'Page {doc.page}')
    canvas.setStrokeColor(colors.HexColor('#D3D1C7'))
    canvas.setLineWidth(0.5)
    canvas.line(40, 28, W - 40, 28)
    canvas.restoreState()

# ── Build document ───────────────────────────────────────────────────────────
def build_report(output_path):
    styles = make_styles()
    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=40, rightMargin=40,
        topMargin=40, bottomMargin=40,
        title='DARMM-ABS Simulation Comprehensive Analysis Report',
        author='DARMM Research Team',
    )

    story = []
    def SP(n=6): return Spacer(1, n)
    def HR(): return HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#D3D1C7'), spaceAfter=6)
    def H1(t): return Paragraph(t, styles['h1'])
    def H2(t): return Paragraph(t, styles['h2'])
    def H3(t): return Paragraph(t, styles['h3'])
    def Body(t): return Paragraph(t, styles['body'])
    def Bullet(t): return Paragraph(f'&#8226;  {t}', styles['bullet'])
    def Cap(t): return Paragraph(t, styles['caption'])
    def SL(t): return Paragraph(t, styles['section_label'])

    # ── COVER (drawn directly via a canvas callback on page 1) ────────────
    from reportlab.platypus import NextPageTemplate, FrameBreak
    # We draw cover manually on first page via onFirstPage
    story.append(NextPageTemplate('Later'))
    story.append(PageBreak())

    # ── TABLE OF CONTENTS ──────────────────────────────────────────────────
    story.append(SectionBand('Table of Contents', 'Navigation overview'))
    story.append(SP(12))
    toc_items = [
        ('1.', 'Executive Summary', '3'),
        ('2.', 'Simulation Overview & Context', '3'),
        ('3.', 'Methodology — How It Works', '4'),
        ('4.', 'Agent Definitions & Behaviour', '5'),
        ('5.', 'Recommendation Library & Decision Model', '5'),
        ('6.', 'Executive Metrics & Key Performance Indicators', '6'),
        ('7.', 'Composite Maturity Growth Over Time', '7'),
        ('8.', 'Scenario Analysis', '8'),
        ('9.', 'Sensitivity Analysis', '9'),
        ('10.', 'Category Adoption & Project Success Rates', '10'),
        ('11.', 'ROI Proxy Estimates & Adoption Bottlenecks', '11'),
        ('12.', 'Project Outcomes', '12'),
        ('13.', 'Network Effects', '12'),
        ('14.', 'Inferences & Policy Implications', '13'),
        ('15.', 'Limitations & Real-World Applicability', '14'),
        ('16.', 'Output Inventory', '14'),
    ]
    for num, title, page in toc_items:
        row = Table(
            [[Paragraph(f'{num}  {title}', styles['toc_entry']),
              Paragraph(page, styles['toc_entry'])]],
            colWidths=[W - 120, 40]
        )
        row.setStyle(TableStyle([
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('TOPPADDING', (0, 0), (-1, -1), 2),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
            ('LINEBELOW', (0, 0), (-1, -1), 0.3, colors.HexColor('#E8E8E4')),
        ]))
        story.append(row)
    story.append(PageBreak())

    # ── 1. EXECUTIVE SUMMARY ───────────────────────────────────────────────
    story.append(SectionBand('1. Executive Summary', 'High-level findings at a glance'))
    story.append(SP(10))
    story.append(Body(
        'This report presents a comprehensive analysis of the DARMM-Calibrated Agent-Based Simulation (ABS) V2, '
        'a standalone digital transformation adoption simulator built on the two-dimensional DARMM state space '
        '(Digital Maturity × Lean Six Sigma Maturity). The simulation ran 100 synthetic MSME agents over a '
        '12-month horizon under a baseline scenario and 10 alternative environments, generating rich data on '
        'adoption behaviour, maturity progression, bottlenecks, scenario sensitivity, and ROI proxies. '
        'All underlying data is synthetic and generated for academic research and hypothesis generation purposes.'
    ))
    story.append(SP(8))
    story.append(kpi_table([
        ('Avg composite maturity', '71.7', 'Min start: 24.6'),
        ('Digital level gain', '+0.97', 'Average over 12 months'),
        ('LSS level gain', '+1.97', 'Average over 12 months'),
        ('Target attainment', '43%', 'Reaching C/L4 baseline'),
        ('Budget utilisation', '90.9%', 'Avg spend ~18,300'),
        ('Adoption rate', '22.6%', 'Overall decision rate'),
    ], styles))
    story.append(SP(10))
    story.append(callout(
        '<b>Key finding:</b> Low affordability is the dominant barrier to digital transformation adoption, '
        'blocking 81.4% of non-adoption decisions. Policy interventions that reduce implementation costs '
        '(subsidies, vendor ecosystem support) will have far greater impact than awareness campaigns alone. '
        'The Industry 4.0 Incentive Program scenario raised target attainment probability from 43% to 58%.',
        styles, bg=colors.HexColor('#E1F5EE'), border=TEAL
    ))
    story.append(SP(6))

    # ── 2. SIMULATION OVERVIEW ─────────────────────────────────────────────
    story.append(H1('2. Simulation Overview & Context'))
    story.append(HR())
    story.append(Body(
        'The DARMM-ABS Simulator is a standalone academic tool that studies how synthetic MSME decision-makers '
        'respond to digital transformation recommendations. It uses the DARMM framework as an external conceptual '
        'reference — a two-dimensional state space combining Digital Maturity levels (A through E) with '
        'Lean Six Sigma Maturity levels (L1 through L5), yielding 25 possible DARMM states.'
    ))

    config_data = [
        ['Parameter', 'Value'],
        ['Number of MSMEs', '100'],
        ['Simulation horizon', '12 months'],
        ['Primary scenario', 'Baseline (stable market conditions)'],
        ['Random seed', '42 (fully reproducible)'],
        ['Target DARMM state', 'C / L4'],
        ['Recommendation library', 'Synthetically generated'],
        ['Organisation sizes', 'Micro, small, medium'],
        ['Industries covered', 'Manufacturing, Retail, Food Processing, Logistics, Services, Construction, Healthcare, Agriculture'],
    ]
    t = data_table(config_data[0], config_data[1:], styles,
                   col_widths=[180, W - 80 - 180])
    story.append(SP(6))
    story.append(t)
    story.append(Cap('Table 1: Simulation configuration parameters'))
    story.append(SP(4))
    story.append(Body(
        'The simulator is completely isolated from any production system. It does not connect to any external '
        'database, modify any application code, or use real MSME data. Its purpose is academic experimentation, '
        'scenario analysis, sensitivity testing, and digital maturity forecasting under controlled conditions.'
    ))
    story.append(PageBreak())

    # ── 3. METHODOLOGY ────────────────────────────────────────────────────
    story.append(SectionBand('3. Methodology — How It Works', 'Technical design of the simulation engine'))
    story.append(SP(10))
    story.append(H2('3.1 Unit of Analysis'))
    story.append(Body(
        'The primary unit of analysis is a virtual MSME represented by an autonomous decision-maker agent. '
        'Each agent evaluates synthetic digital transformation recommendations monthly and decides whether to '
        'adopt them based on a weighted utility score.'
    ))
    story.append(H2('3.2 Monthly Simulation Procedure'))
    steps = [
        ('Step 1', 'Agents complete projects whose implementation time has elapsed.'),
        ('Step 2', 'Completed projects increase digital maturity by realized gain with diminishing returns near maturity 100.'),
        ('Step 3', 'Budgets and implementation capacity refresh partially.'),
        ('Step 4', 'Each agent receives a sampled set of candidate recommendations.'),
        ('Step 5', 'Each recommendation is evaluated using the weighted utility model.'),
        ('Step 6', 'Agents decide whether to adopt based on feasibility and stochastic adoption probability.'),
        ('Step 7', 'Adopted projects consume budget and implementation capacity.'),
        ('Step 8', 'All decisions, active projects, completions, maturity, and budget states are recorded.'),
    ]
    step_rows = [[Paragraph(s[0], styles['table_hdr']), Paragraph(s[1], styles['table_left'])] for s in steps]
    st = Table(step_rows, colWidths=[65, W - 80 - 65])
    st.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), NAVY),
        ('BACKGROUND', (1, 0), (1, -1), WHITE),
        ('ROWBACKGROUNDS', (1, 0), (1, -1), [WHITE, LGRAY]),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (1, 0), (1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#D3D1C7')),
    ]))
    story.append(SP(4))
    story.append(st)
    story.append(Cap('Table 2: Monthly simulation procedure'))

    story.append(H2('3.3 Decision Model'))
    story.append(Body('For each recommendation, each agent computes the following normalised decision factors:'))
    factors = [
        'Affordability = min(1, available_budget / adjusted_implementation_cost)',
        'Risk fit = 1 − max(0, adjusted_risk − agent_risk_tolerance)',
        'Capacity fit = min(1, implementation_capacity / adjusted_complexity)',
        'Maturity value = min(1, expected_gain / remaining_maturity_room × 8)',
        'Industry fit = 1.0 for high relevance, 0.55 otherwise',
    ]
    for f in factors:
        story.append(Bullet(f))
    story.append(SP(4))
    story.append(callout(
        '<b>Utility formula:</b> utility = w_cost × affordability + w_gain × maturity_value + w_risk × risk_fit '
        '+ w_complexity × (1 − adjusted_complexity) + w_capacity × capacity_fit + w_industry × industry_fit '
        '+ strategic_priority_terms<br/><br/>'
        '<b>Adoption probability:</b> logistic((utility − 0.52) × 6) × agent_tempo × scenario_adoption_multiplier<br/>'
        'where logistic(x) = 1 / (1 + exp(−x))',
        styles
    ))

    story.append(H2('3.4 Maturity Update'))
    story.append(Body(
        'Maturity gains are not applied immediately. Each adopted recommendation becomes an active project and '
        'realises value after its implementation_time elapses. The realised gain is adjusted for diminishing returns:'
    ))
    story.append(Bullet('diminishing_return = max(0.20, (100 − current_maturity) / 100)'))
    story.append(Bullet('realized_gain = expected_maturity_gain × scenario_success_multiplier × diminishing_return'))
    story.append(Bullet('new_maturity = min(100, current_maturity + realized_gain)'))
    story.append(Body(
        'This means businesses already close to full maturity gain less from each additional project, '
        'accurately reflecting the "last mile" difficulty of advanced digital transformation.'
    ))
    story.append(PageBreak())

    # ── 4. AGENT DEFINITIONS ───────────────────────────────────────────────
    story.append(SectionBand('4. Agent Definitions & Behaviour', 'Decision-maker personality types'))
    story.append(SP(10))
    story.append(Body(
        'Each of the 100 virtual MSMEs is assigned one of four agent types, each with distinct behavioural assumptions '
        'that determine how they weigh costs, risks, and strategic priorities.'
    ))
    agent_data = [
        ['Agent Type', 'Risk Tolerance', 'Cost Sensitivity', 'Adoption Tempo', 'Strategic Focus'],
        ['Growth-Oriented Owner', 'High', 'Low', 'Fast', 'Scalability & growth'],
        ['Operations Manager', 'Medium', 'Medium', 'Medium', 'Efficiency & automation'],
        ['Quality Manager', 'Medium', 'Medium', 'Medium', 'Standardisation & LSS'],
        ['Conservative Owner', 'Low', 'High', 'Slow', 'Cost minimisation'],
    ]
    story.append(SP(6))
    story.append(data_table(agent_data[0], agent_data[1:], styles,
                            col_widths=[130, 70, 80, 70, W-80-350]))
    story.append(Cap('Table 3: Agent type behavioural assumptions'))
    story.append(SP(6))
    story.append(Body(
        'Each agent possesses attributes including: budget, risk_tolerance, implementation_capacity, digital_level, '
        'lss_level, leadership_commitment, employee_resistance, digital_skills_index, change_fatigue, '
        'competitive_pressure, government_support_access, vendor_ecosystem_availability, management_quality, '
        'technology_readiness, peer_influence, and adoption_history. The maximum observed composite maturity '
        'across all agents was 87.3, achieved by Growth-Oriented Owner profiles.'
    ))

    # ── 5. RECOMMENDATION LIBRARY ──────────────────────────────────────────
    story.append(H1('5. Recommendation Library & ROI Proxy'))
    story.append(HR())
    story.append(Body(
        'The recommendation library is synthetically generated using a fixed random seed, ensuring full reproducibility. '
        'A sample of 12 representative recommendations is shown below, covering the main transformation categories.'
    ))
    rec_data = [
        ['ID', 'Category', 'Cost', 'Dig. Gain', 'LSS Gain', 'Target States'],
        ['REC-001', '5S', '2,890', '0.053', '0.972', 'A/B, L1/L2'],
        ['REC-002', 'Visual Management', '1,591', '0.037', '0.767', 'A/B, L1/L2'],
        ['REC-003', 'Awareness Workshops', '1,111', '0.403', '0.503', 'A, L1/L2'],
        ['REC-004', 'Paper Checklists', '1,387', '0.004', '0.412', 'A, L2/L3'],
        ['REC-005', 'Kaizen', '3,078', '0.078', '0.628', 'A/B, L2/L3'],
        ['REC-006', 'Manual OEE Tracking', '1,806', '0.197', '0.852', 'A/B, L3'],
        ['REC-007', 'DMAIC', '3,577', '0.168', '1.432', 'B/C, L3/L4'],
        ['REC-008', 'Digital Defect Logs', '5,409', '0.686', '0.526', 'B, L2/L3'],
        ['REC-009', 'Spreadsheet Tracking', '996', '0.525', '0.169', 'B, L2/L3'],
        ['REC-010', 'Digital Checklists', '6,701', '0.829', '0.564', 'B/C, L3'],
        ['REC-011', 'Digital Inventory', '3,355', '1.256', '0.215', 'A/B, L2/L3'],
        ['REC-012', 'Data Analytics', '7,269', '1.091', '0.395', 'B/C, L3/L4'],
    ]
    story.append(SP(6))
    story.append(data_table(rec_data[0], rec_data[1:], styles,
                            col_widths=[50, 110, 50, 55, 55, W-80-320]))
    story.append(Cap('Table 4: Sample recommendation library (12 of the full set)'))
    story.append(SP(4))
    story.append(Body(
        'ROI Proxy is calculated as: realized_maturity_gain / implementation_cost. '
        'Manual OEE Tracking (0.000385) and Awareness Workshops (0.000336) deliver the highest ROI per unit cost, '
        'while Supply Chain Digitization (0.000092) delivers the lowest — partly explaining its low adoption rate.'
    ))
    story.append(PageBreak())

    # ── 6. EXECUTIVE METRICS ───────────────────────────────────────────────
    story.append(SectionBand('6. Executive Metrics & KPIs', 'Baseline scenario headline numbers'))
    story.append(SP(10))
    metrics_data = [
        ['Metric', 'Value', 'Interpretation'],
        ['Average composite maturity (month 12)', '71.66', 'Up from 24.6 min at start'],
        ['Average digital level improvement', '+0.97', 'Digital maturity gained per agent'],
        ['Average LSS level improvement', '+1.97', 'LSS maturity gained per agent (2× digital)'],
        ['Digital transition rate', '0.65', '65% of agents improved digital level'],
        ['LSS transition rate', '0.91', '91% of agents improved LSS level'],
        ['Probability reaching target C/L4', '0.43 (43%)', 'Moderate — target is aspirational'],
        ['Overall adoption rate', '22.56%', 'Share of offered recommendations adopted'],
        ['Average budget utilisation', '18,300 units', 'Avg spend per agent over 12 months'],
        ['Budget utilisation ratio', '90.85%', 'Near-full budget deployment'],
        ['Max composite maturity observed', '87.3', 'Growth-Oriented Owner agents'],
        ['Min composite maturity (start)', '24.6', 'Lowest starting point across agents'],
    ]
    story.append(data_table(metrics_data[0], metrics_data[1:], styles,
                            col_widths=[220, 90, W-80-310]))
    story.append(Cap('Table 5: Full executive metrics — baseline scenario'))
    story.append(PageBreak())

    # ── 7. MATURITY GROWTH ────────────────────────────────────────────────
    story.append(SectionBand('7. Composite Maturity Growth Over Time', 'Monthly progression of the simulated population'))
    story.append(SP(10))
    story.append(fig_to_image(make_maturity_growth_chart(), width_pt=460))
    story.append(Cap('Figure 1: Left — Average and median composite maturity growth over 12 months. '
                     'Right — Digital index vs LSS index growth trajectories.'))
    story.append(SP(8))
    story.append(Body(
        'The simulation demonstrates rapid early-stage maturity gains followed by progressive deceleration, '
        'consistent with diminishing returns built into the maturity update formula. The steepest growth occurs '
        'in months 1–6 (composite maturity rising from 24.6 to 58.2), with growth slowing substantially in '
        'months 7–12 (58.2 to 71.7). This pattern mirrors real-world digital transformation experience where '
        'initial "low-hanging fruit" improvements are fastest, while advanced capability development requires '
        'disproportionately more effort.'
    ))
    story.append(SP(6))
    monthly_data = [
        ['Month', 'Avg Composite', 'Median Composite', 'Avg Digital Idx', 'Avg LSS Idx', 'Active Projects', 'Avg Budget Rem.'],
        ['1',  '24.58', '19.14', '0.41', '1.03', '301', '13,400'],
        ['2',  '28.28', '25.39', '0.41', '1.09', '458', '8,966'],
        ['3',  '35.14', '34.44', '0.43', '1.44', '492', '5,939'],
        ['4',  '44.35', '44.10', '0.47', '1.88', '417', '4,016'],
        ['5',  '51.20', '52.07', '0.59', '2.19', '365', '2,613'],
        ['6',  '58.18', '59.94', '0.85', '2.53', '263', '2,033'],
        ['7',  '63.38', '66.93', '1.08', '2.72', '182', '1,733'],
        ['8',  '66.17', '69.73', '1.18', '2.84', '136', '1,830'],
        ['9',  '67.69', '71.94', '1.23', '2.87', '113', '1,904'],
        ['10', '69.33', '74.24', '1.32', '2.90', '95',  '1,883'],
        ['11', '70.79', '75.29', '1.36', '2.96', '77',  '1,982'],
        ['12', '71.66', '76.00', '1.38', '3.00', '82',  '1,772'],
    ]
    story.append(SP(4))
    story.append(data_table(monthly_data[0], monthly_data[1:], styles,
                            col_widths=[38, 68, 75, 72, 68, 75, 84]))
    story.append(Cap('Table 6: Monthly timeline data — full 12-month progression'))
    story.append(PageBreak())

    # ── 8. SCENARIO ANALYSIS ──────────────────────────────────────────────
    story.append(SectionBand('8. Scenario Analysis', 'How different operating environments affect outcomes'))
    story.append(SP(10))
    story.append(Body(
        'Eleven scenarios were tested, modifying the operating environment through six multipliers: '
        'cost_multiplier, risk_multiplier, complexity_multiplier, gain_multiplier, adoption_multiplier, '
        'success_multiplier, and budget_refresh_multiplier. Results show a 21-point maturity gap between '
        'the best (Industry 4.0 Incentive, 80.2) and worst (Skilled Labour Crisis, 58.9) scenarios.'
    ))
    story.append(SP(6))
    story.append(fig_to_image(make_scenario_chart(), width_pt=450))
    story.append(Cap('Figure 2: Scenario comparison — average composite maturity. Green = positive environments, '
                     'grey = baseline, red = adverse conditions.'))
    story.append(SP(8))
    story.append(PageBreak())
    story.append(fig_to_image(make_scenario_prob_chart(), width_pt=450))
    story.append(Cap('Figure 3: Probability of reaching target DARMM state C/L4 by scenario.'))
    story.append(SP(8))
    scen_data = [
        ['Scenario', 'Avg Maturity', 'Dig. Gain', 'LSS Gain', 'P(Target)'],
        ['Industry 4.0 incentive program', '80.16', '1.37', '2.43', '58%'],
        ['Rapid technology adoption', '78.88', '1.33', '2.26', '55%'],
        ['National digitalization push', '78.20', '1.28', '2.34', '56%'],
        ['Technology vendor boom', '78.01', '1.29', '2.32', '55%'],
        ['Market expansion opportunities', '76.89', '1.20', '2.26', '54%'],
        ['Increased government funding', '76.79', '1.24', '2.28', '54%'],
        ['Baseline (stable conditions)', '71.66', '0.97', '1.97', '43%'],
        ['Supply chain disruptions', '67.16', '0.86', '1.79', '33%'],
        ['Economic downturn', '64.29', '0.69', '1.69', '32%'],
        ['Workforce shortages', '63.10', '0.66', '1.59', '24%'],
        ['Skilled labour crisis', '58.94', '0.59', '1.38', '22%'],
    ]
    story.append(data_table(scen_data[0], scen_data[1:], styles,
                            col_widths=[200, 75, 60, 60, 65]))
    story.append(Cap('Table 7: Full scenario comparison results'))
    story.append(PageBreak())

    # ── 9. SENSITIVITY ────────────────────────────────────────────────────
    story.append(SectionBand('9. Sensitivity Analysis', 'Which parameters move the needle most?'))
    story.append(SP(10))
    story.append(Body(
        'Sensitivity analysis systematically varies two core parameters — adoption_multiplier and cost_multiplier '
        '— across a ±25% range to quantify their influence on average composite maturity. The cost multiplier '
        'proves to be the more powerful lever, with a 25% cost reduction yielding a +4.4 point maturity gain '
        'compared to only +0.6 points from a 25% increase in adoption speed.'
    ))
    story.append(SP(6))
    story.append(fig_to_image(make_sensitivity_chart(), width_pt=450))
    story.append(Cap('Figure 4: Sensitivity analysis — effect of adoption multiplier (left) and cost multiplier (right) '
                     'on average composite maturity. Dashed line = baseline value (71.66).'))
    story.append(SP(8))
    sens_data = [
        ['Parameter', 'Multiplier Value', 'Avg Composite Maturity', 'Dig. Level Gain', 'LSS Level Gain'],
        ['Adoption multiplier', '0.75×', '69.31', '0.91', '1.94'],
        ['Adoption multiplier', '0.83×', '69.88', '0.99', '1.92'],
        ['Adoption multiplier', '0.92×', '71.80', '0.98', '2.06'],
        ['Adoption multiplier', '1.00× (baseline)', '71.66', '0.97', '1.97'],
        ['Adoption multiplier', '1.08×', '73.88', '1.06', '2.01'],
        ['Adoption multiplier', '1.17×', '72.15', '1.02', '2.03'],
        ['Adoption multiplier', '1.25×', '72.31', '1.12', '1.94'],
        ['Cost multiplier', '0.75×', '76.02', '1.22', '2.18'],
        ['Cost multiplier', '0.83×', '74.34', '1.13', '2.19'],
        ['Cost multiplier', '0.92×', '72.01', '0.97', '2.08'],
        ['Cost multiplier', '1.00× (baseline)', '71.66', '0.97', '1.97'],
        ['Cost multiplier', '1.08×', '70.25', '0.96', '1.97'],
        ['Cost multiplier', '1.17×', '69.39', '0.90', '1.92'],
        ['Cost multiplier', '1.25×', '67.43', '0.78', '1.94'],
    ]
    story.append(data_table(sens_data[0], sens_data[1:], styles,
                            col_widths=[130, 100, 120, 80, 80]))
    story.append(Cap('Table 8: Full sensitivity analysis results'))
    story.append(SP(6))
    story.append(callout(
        '<b>Key insight:</b> The cost multiplier range (0.75×–1.25×) produces a maturity swing of 8.6 points '
        '(67.4 to 76.0). The adoption multiplier range produces only a 4.6-point swing (69.3 to 73.9). '
        'Cost is the dominant parameter — subsidy-based interventions will outperform behavioural nudges.',
        styles, bg=colors.HexColor('#FAEEDA'), border=AMBER
    ))
    story.append(PageBreak())

    # ── 10. ADOPTION & SUCCESS RATES ──────────────────────────────────────
    story.append(SectionBand('10. Category Adoption & Project Success Rates'))
    story.append(SP(10))
    story.append(fig_to_image(make_adoption_chart(), width_pt=450))
    story.append(Cap('Figure 5: Adoption rate (blue) vs project success rate (green) by category. '
                     'Note that high-adoption tools do not always have the highest success rates.'))
    story.append(SP(8))
    adoption_data = [
        ['Category', 'Adoption Rate', 'Success Rate', 'Rank (Adoption)'],
        ['Visual Management', '47.67%', '41.32%', '1st'],
        ['Spreadsheet Tracking', '45.60%', '41.82%', '2nd'],
        ['Manual OEE Tracking', '38.87%', '41.18%', '3rd'],
        ['Awareness Workshops', '35.18%', '52.87%', '4th'],
        ['5S', '30.91%', '55.81%', '5th'],
        ['Paper Checklists', '27.24%', '45.12%', '6th'],
        ['Workforce Training', '26.47%', '52.63%', '7th'],
        ['Digital Inventory', '20.11%', '55.22%', '8th'],
        ['Kaizen', '19.85%', '52.00%', '9th'],
        ['Digital Checklists', '19.42%', '60.00%', '10th — highest success'],
        ['Digital Defect Logs', '16.79%', '45.45%', '11th'],
        ['DMAIC', '15.06%', '48.48%', '12th'],
        ['Data Analytics', '8.59%', '38.46%', '13th'],
        ['Supply Chain Digitization', '5.79%', '30.00%', '14th — lowest both'],
    ]
    story.append(data_table(adoption_data[0], adoption_data[1:], styles,
                            col_widths=[150, 80, 80, W-80-310]))
    story.append(Cap('Table 9: Category-wise adoption and success rates — full breakdown'))
    story.append(SP(6))
    story.append(Body(
        'A notable finding is the inverse relationship between adoption rate and success rate for several categories. '
        'Digital Checklists has the highest project success rate (60.0%) yet only the 10th highest adoption rate (19.4%), '
        'suggesting MSMEs are reluctant to start but succeed when they do. Visual Management has the highest adoption (47.7%) '
        'but a comparatively modest success rate (41.3%), suggesting it is overselected relative to its delivery.'
    ))
    story.append(PageBreak())

    # ── 11. ROI & BOTTLENECKS ─────────────────────────────────────────────
    story.append(SectionBand('11. ROI Proxy Estimates & Adoption Bottlenecks'))
    story.append(SP(10))
    story.append(fig_to_image(make_roi_chart(), width_pt=450))
    story.append(Cap('Figure 6: ROI proxy estimates by category (realized maturity gain per unit cost × 10⁻³). '
                     'Higher = better value per investment.'))
    story.append(SP(8))
    story.append(fig_to_image(make_bottleneck_chart(), width_pt=440))
    story.append(Cap('Figure 7: Adoption bottlenecks — share of non-adoption decisions attributed to each barrier.'))
    story.append(SP(6))
    bottleneck_data = [
        ['Bottleneck Type', 'Share of Non-Adoption Decisions', 'Policy Implication'],
        ['Low affordability', '81.44%', 'Dominant barrier — subsidies critical'],
        ['High complexity', '13.08%', 'Simplification & support services needed'],
        ['Low readiness', '10.06%', 'Capacity building & training required'],
        ['High risk perception', '4.76%', 'Pilot programs to reduce perceived risk'],
        ['Low skills', '2.50%', 'Digital skills development programs'],
        ['Low capacity', '0.22%', 'Marginal — less urgent'],
    ]
    story.append(data_table(bottleneck_data[0], bottleneck_data[1:], styles,
                            col_widths=[130, 120, W-80-250]))
    story.append(Cap('Table 10: Adoption bottlenecks with policy implications'))
    story.append(PageBreak())

    # ── 12. PROJECT OUTCOMES ──────────────────────────────────────────────
    story.append(SectionBand('12. Project Outcomes & Network Effects'))
    story.append(SP(10))
    story.append(Body(
        'Overall project outcomes across all agents and all 12 months show a roughly even split between success, '
        'partial success, and failure, with success being the plurality outcome.'
    ))

    col1 = fig_to_image(make_outcomes_pie(), width_pt=240)
    outcomes_table_data = [
        ['Outcome', 'Share', 'Description'],
        ['Success', '48.35%', 'Full maturity gain realised'],
        ['Partial success', '26.37%', 'Reduced gain realised'],
        ['Failure', '25.27%', 'No maturity gain'],
    ]
    ot = data_table(outcomes_table_data[0], outcomes_table_data[1:], styles,
                    col_widths=[90, 60, 130])
    combined = Table([[col1, ot]], colWidths=[260, W-80-260])
    combined.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (1, 0), (1, 0), 16),
    ]))
    story.append(combined)
    story.append(Cap('Figure 8 & Table 11: Project outcome distribution'))
    story.append(SP(10))
    story.append(H2('Network Effects'))
    story.append(Body(
        'The simulation tracked peer influence and network-exposed adoption decisions. Only 7 decisions were '
        'network-exposed (triggered by observing peers), compared to the majority being driven by individual '
        'utility calculation. The non-exposed adoption rate was 22.6%, while the network-exposed adoption rate '
        'was 0% — indicating that, under baseline synthetic parameters, peer influence did not produce additional '
        'adoption. This may reflect the conservative weighting of network factors in the decision model and '
        'represents an area for future calibration against empirical MSME data.'
    ))
    story.append(PageBreak())

    # ── 13. INFERENCES ───────────────────────────────────────────────────
    story.append(SectionBand('13. Inferences & Policy Implications', 'What the simulation tells us'))
    story.append(SP(10))
    inferences = [
        ('Affordability is the real constraint, not willingness',
         '81.4% of non-adoption is cost-driven. Policy programs focused solely on training, awareness, or advocacy '
         'will fail to move adoption rates meaningfully. Financial instruments — subsidies, tax credits, co-investment '
         'schemes, vendor negotiated pricing — are the highest-leverage intervention.'),
        ('LSS matures faster than digital capability',
         'LSS gained +1.97 levels vs digital +0.97 over 12 months. This suggests a natural sequencing: MSMEs are '
         'more comfortable adopting process discipline (5S, Kaizen, DMAIC) before fully embracing digital tools. '
         'Policy roadmaps should respect this sequence rather than forcing premature digital adoption.'),
        ('Simple tools first, complex tools follow',
         'Adoption rates drop sharply for costlier, more complex tools (Digital Checklists 19.4%, Data Analytics 8.6%, '
         'Supply Chain Digitization 5.8%). A scaffold approach — subsidising entry-level tools to build confidence '
         'and internal capability — is more likely to succeed than pushing advanced tools onto unprepared organisations.'),
        ('Government programmes have measurable leverage',
         'The Industry 4.0 Incentive scenario raised average maturity by 8.5 points (71.7 to 80.2) and target '
         'attainment from 43% to 58%. The National Digitalization Push similarly lifted maturity to 78.2. '
         'This quantifies the return on structured public investment in MSME digital transformation.'),
        ('The target C/L4 is achievable but demanding',
         '43% target attainment under baseline over 12 months. With targeted cost reduction or ecosystem support, '
         'this rises to 54–58%. Reaching 80%+ would require sustained multi-year intervention well beyond 12 months.'),
        ('Labour and skills crises are disproportionately damaging',
         'The Skilled Labour Crisis scenario drops average maturity to 58.9 (vs 71.7 baseline) — a 12.8-point loss. '
         'This is the single largest downside scenario, suggesting that human capital is a critical enabler and that '
         'digital transformation programmes must be paired with workforce development.'),
        ('Cost sensitivity dominates over adoption tempo',
         'The sensitivity analysis confirms that cost is the dominant model parameter. A 25% cost reduction yields '
         '+4.4 maturity points; a 25% adoption speed increase yields only +0.6. Programmes should prioritise '
         'making transformation affordable over trying to change decision-making speed.'),
    ]
    for i, (title, body) in enumerate(inferences):
        story.append(KeepTogether([
            H2(f'Inference {i+1}: {title}'),
            Body(body),
            SP(4),
        ]))
    story.append(PageBreak())

    # ── 14. LIMITATIONS ──────────────────────────────────────────────────
    story.append(SectionBand('14. Limitations & Real-World Applicability'))
    story.append(SP(10))
    story.append(callout(
        '<b>Important disclaimer:</b> This simulation uses entirely synthetic data. No real MSMEs were surveyed. '
        'All cost figures, maturity gains, risk levels, and agent behaviours are based on calibrated assumptions, '
        'not empirical measurement. The model is appropriate for academic exploration and hypothesis generation, '
        'NOT for operational forecasting or policy design without further empirical calibration.',
        styles, bg=colors.HexColor('#FCEBEB'), border=RED
    ))
    story.append(SP(8))
    limitations = [
        ('Synthetic data only',
         'All MSME profiles, costs, maturity values, and recommendation parameters are artificially generated. '
         'Real-world adoption patterns may differ significantly from the synthetic assumptions embedded in the model.'),
        ('No cultural or organisational dynamics',
         'The model cannot capture human emotion, internal politics, leadership changes, sudden market disruptions, '
         'or the informal networks and trust relationships that profoundly influence real MSME decision-making.'),
        ('Static recommendation library',
         'The library is fixed for each simulation run. In reality, the available technology landscape evolves '
         'continuously, with new tools appearing and old ones becoming obsolete.'),
        ('Network effects underrepresented',
         'Peer influence produced zero additional adoption events under baseline parameters. Real MSME ecosystems '
         'exhibit strong peer influence and cluster effects that are not yet adequately captured.'),
        ('Requires empirical calibration for forecasting',
         'To move from academic prototype to operational tool, the model requires: (a) survey data on real MSME '
         'adoption decisions, (b) measured cost and maturity gain distributions by category, (c) expert validation '
         'of agent behavioural parameters, and (d) longitudinal outcome tracking across cohorts.'),
    ]
    for title, body_text in limitations:
        story.append(KeepTogether([
            H3(title),
            Body(body_text),
            SP(4),
        ]))

    story.append(H2('What the simulation does well'))
    story.append(Body(
        'Despite its synthetic foundations, the simulation faithfully captures several dynamics observed in '
        'real MSME research: the primacy of cost barriers, the preference for low-complexity tools, the '
        'importance of external support environments, and the diminishing returns of late-stage transformation. '
        'These structural patterns make it a credible thinking tool for researchers, policymakers, and '
        'educators exploring MSME digital transformation strategy.'
    ))
    story.append(PageBreak())

    # ── 15. OUTPUT INVENTORY ─────────────────────────────────────────────
    story.append(SectionBand('15. Output Inventory', 'Files generated by the simulation'))
    story.append(SP(10))
    story.append(Body(
        'The simulation generates a comprehensive set of output files covering all dimensions of the analysis. '
        'All CSV and JSON files remain available in the outputs directory for deeper inspection and reproducibility.'
    ))
    output_data = [
        ['File', 'Size', 'Description'],
        ['agents.csv', '22.3 KB', 'Full agent profile data for all 100 MSMEs'],
        ['decisions.csv', '806.4 KB', 'Every adoption decision made across 12 months'],
        ['completed_projects.csv', '132.8 KB', 'All completed projects with outcomes'],
        ['matrix_evolution.csv', '29.1 KB', 'DARMM state evolution per agent per month'],
        ['metrics.json', '9.3 KB', 'All computed metrics in structured JSON'],
        ['scenario_analysis.csv', '0.8 KB', 'Scenario comparison results'],
        ['sensitivity_analysis.csv', '1.2 KB', 'Sensitivity analysis results table'],
        ['monthly.csv', '0.9 KB', 'Monthly aggregated timeline data'],
        ['recommendations.csv', '11.7 KB', 'Full recommendation library'],
        ['recommendation_pathway_report.csv', '19.2 KB', 'Per-agent recommendation pathways'],
        ['transformation_pathway_report.csv', '0.9 KB', 'DARMM state transition summaries'],
        ['maturity_transition_heatmap.csv', '0.1 KB', 'Transition frequency matrix'],
        ['dashboard.html', '4.7 KB', 'Interactive HTML dashboard'],
        ['config.json', '0.5 KB', 'Full simulation configuration'],
        ['research_summary.md', '3.0 KB', 'Markdown research summary'],
        ['darmm_abs_simulation_methodology.pdf', '8.7 KB', 'This methodology document'],
    ]
    story.append(SP(6))
    story.append(data_table(output_data[0], output_data[1:], styles,
                            col_widths=[200, 55, W-80-255]))
    story.append(Cap('Table 12: Full output inventory generated by the DARMM-ABS Simulation V2'))

    story.append(SP(16))
    story.append(HR())
    story.append(SP(4))
    story.append(Paragraph(
        'End of Report — DARMM-ABS Simulation Comprehensive Analysis Report V2  |  '
        'Generated 2026-06-14  |  All data is synthetic and for academic research purposes only.',
        styles['caption']
    ))

    # ── Build ─────────────────────────────────────────────────────────────
    def on_first_page(canvas, doc):
        canvas.saveState()
        # Background
        canvas.setFillColor(NAVY)
        canvas.rect(0, 0, W, H, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor('#0A2050'))
        canvas.rect(W * 0.6, H * 0.42, W * 0.5, H * 0.58, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor('#0F3070'))
        canvas.rect(0, 0, W, H * 0.38, fill=1, stroke=0)
        canvas.setFillColor(TEAL)
        canvas.rect(0, H * 0.38, W, 5, fill=1, stroke=0)
        # Label
        canvas.setFillColor(TEAL)
        canvas.setFont('Helvetica-Bold', 8)
        canvas.drawString(40, H - 80, 'RESEARCH REPORT  |  AGENT-BASED SIMULATION')
        # Title
        canvas.setFillColor(WHITE)
        canvas.setFont('Helvetica-Bold', 30)
        canvas.drawString(40, H - 140, 'DARMM-Calibrated')
        canvas.drawString(40, H - 175, 'ABS Simulation')
        canvas.setFont('Helvetica-Bold', 22)
        canvas.setFillColor(colors.HexColor('#B5D4F4'))
        canvas.drawString(40, H - 210, 'Comprehensive Analysis Report')
        canvas.setStrokeColor(TEAL)
        canvas.setLineWidth(1.5)
        canvas.line(40, H - 225, 200, H - 225)
        canvas.setFillColor(colors.HexColor('#9FE1CB'))
        canvas.setFont('Helvetica', 11)
        canvas.drawString(40, H - 250, 'Digital Transformation Adoption in MSMEs')
        canvas.drawString(40, H - 265, 'Two-Dimensional DARMM State Space: Digital Maturity x LSS Maturity')
        # Meta info
        meta_y = H * 0.38 - 50
        items = [
            ('Population', '100 Synthetic MSMEs'),
            ('Horizon', '12 Months'),
            ('Scenario', 'Baseline + 10 Variants'),
            ('Target State', 'C / L4 (DARMM)'),
            ('Generated', '2026-06-14'),
            ('Seed', '42 (Reproducible)'),
        ]
        col_w = (W - 80) / 3
        for i, (label, value) in enumerate(items):
            col = i % 3
            row = i // 3
            x = 40 + col * col_w
            y = meta_y - row * 36
            canvas.setFillColor(colors.HexColor('#1A3A6E'))
            canvas.roundRect(x, y - 22, col_w - 12, 32, 4, fill=1, stroke=0)
            canvas.setFillColor(colors.HexColor('#9FE1CB'))
            canvas.setFont('Helvetica', 7)
            canvas.drawString(x + 8, y + 5, label.upper())
            canvas.setFillColor(WHITE)
            canvas.setFont('Helvetica-Bold', 9)
            canvas.drawString(x + 8, y - 12, value)
        # Footer
        canvas.setFillColor(colors.HexColor('#B5D4F4'))
        canvas.setFont('Helvetica', 8)
        canvas.drawString(40, 30, 'All data is synthetic and generated for academic research purposes only.')
        canvas.drawRightString(W - 40, 30, 'DARMM-ABS Simulation V2  |  Confidential Draft')
        canvas.restoreState()

    doc.build(story, onFirstPage=on_first_page, onLaterPages=on_page)
    print(f'PDF written to {output_path}')

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(__file__), 'outputs', 'DARMM_ABS_Simulation_Comprehensive_Report.pdf')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    build_report(out)
