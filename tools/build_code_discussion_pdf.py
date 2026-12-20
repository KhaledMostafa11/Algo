"""Build the five-member code discussion assignment sheet."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "peptide_dp" / "deliverables" / "code_discussion_assignments.pdf"

NAVY = colors.HexColor("#183B56")
BLUE = colors.HexColor("#2563A6")
PALE = colors.HexColor("#EEF4FA")
INK = colors.HexColor("#243746")
MUTED = colors.HexColor("#536878")

MEMBERS = [
    {
        "name": "Member 1 — Spectrum input and mass handling",
        "files": [
            "main.py (project entry point)",
            "peptide_dp/masses.py",
            "peptide_dp/simulator.py",
            "peptide_dp/real_data.py",
            "peptide_dp/data/ (prepared spectra and sample metadata)",
            "tools/restore_handoff_data.py",
        ],
        "explain": "How residue masses and tolerance are used, how the simulator makes test spectra, and how the experimental MGF is converted into the project JSON format.",
        "question": "What information is lost or simplified when converting a real spectrum?",
    },
    {
        "name": "Member 2 — Spectrum graph",
        "files": [
            "peptide_dp/graph.py",
            "peptide_dp/masses.py (edge labels)",
        ],
        "explain": "How peaks create complementary x/y nodes, how node order is set, and how an edge receives every residue string that matches its mass difference.",
        "question": "Why can one graph path produce more than one sequence, and why are I and L ambiguous?",
    },
    {
        "name": "Member 3 — Dynamic programming and reconstruction",
        "files": [
            "peptide_dp/dp_core.py",
            "peptide_dp/dp_scored.py",
            "peptide_dp/dp_scored_topk.py (optional experiment)",
            "peptide_dp/brute_force.py",
            "tools/compare_topk.py",
        ],
        "explain": "The clean M table, scored Q table, predecessor records, backtracking, and the independent small-graph comparison. Describe Top-K as an optional experiment.",
        "question": "How does scored DP handle missing or noisy peaks, and what does its score mean?",
    },
    {
        "name": "Member 4 — Command line and desktop GUI",
        "files": [
            "peptide_dp/main.py",
            "peptide_dp/gui.py",
            "peptide_dp/gui_bridge.py",
            "peptide_dp/ui_kit.py",
            "peptide_dp/gui_smoke.py",
            "peptide_dp/tests/test_gui_bridge.py",
        ],
        "explain": "How a spectrum reaches the solver, how edits are validated, and how the GUI shows candidates, the graph, the DP table, confidence information, and replay controls.",
        "question": "How does the interface keep displayed graph and table results tied to the solver output?",
    },
    {
        "name": "Member 5 — Confidence model, experiments and project checks",
        "files": [
            "peptide_dp/ml/ (features, training, inference and saved models)",
            "peptide_dp/experiments.py",
            "peptide_dp/run_all_checks.py",
            "peptide_dp/tests/ (project and regression tests)",
            "peptide_dp/make_documents.py",
            "tools/ (data export, figures, guides, presentation and packaging)",
        ],
        "explain": "What candidate-set confidence estimates, how synthetic and experimental results are evaluated, what the tests check, and which scripts create the submission materials.",
        "question": "Why is the experimental real-pilot score exploratory, and why can confidence not add a missing sequence?",
    },
]


def build():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="DocTitle", parent=styles["Title"], fontName="Helvetica-Bold",
                              fontSize=23, leading=27, alignment=TA_CENTER, textColor=NAVY, spaceAfter=6))
    styles.add(ParagraphStyle(name="SubtitleCustom", parent=styles["Normal"], fontSize=10,
                              leading=14, alignment=TA_CENTER, textColor=MUTED, spaceAfter=15))
    styles.add(ParagraphStyle(name="MemberTitle", parent=styles["Heading2"], fontSize=13,
                              leading=16, textColor=NAVY, spaceAfter=5))
    styles.add(ParagraphStyle(name="BodyCustom", parent=styles["BodyText"], fontSize=9.3,
                              leading=13, textColor=INK, spaceAfter=4))
    styles.add(ParagraphStyle(name="FileCustom", parent=styles["BodyText"], fontName="Courier",
                              fontSize=8.1, leading=11, textColor=BLUE, leftIndent=7, spaceAfter=1))
    styles.add(ParagraphStyle(name="LabelCustom", parent=styles["BodyText"], fontName="Helvetica-Bold",
                              fontSize=8.7, leading=12, textColor=NAVY))

    doc = SimpleDocTemplate(str(OUTPUT), pagesize=letter, leftMargin=0.65*inch, rightMargin=0.65*inch,
                            topMargin=0.6*inch, bottomMargin=0.6*inch, title="Code discussion assignments")
    story = [Paragraph("Code Discussion Assignments", styles["DocTitle"]),
             Paragraph("De novo peptide sequencing project · five members", styles["SubtitleCustom"]),
             Paragraph("Member numbers are placeholders. Replace them with your names before presenting.", styles["BodyCustom"]),
             Spacer(1, 8)]

    for index, member in enumerate(MEMBERS):
        if index == 3:
            story.append(PageBreak())
            story.extend([Paragraph("Member Assignments", styles["DocTitle"]),
                          Paragraph("Code ownership and discussion notes", styles["SubtitleCustom"])])

        files = "<br/>".join("• " + item.replace("&", "&amp;") for item in member["files"])
        content = [Paragraph(member["name"], styles["MemberTitle"]),
                   Paragraph("<b>Files</b><br/>" + files, styles["FileCustom"]),
                   Spacer(1, 4),
                   Paragraph("<b>Explain:</b> " + member["explain"], styles["BodyCustom"]),
                   Paragraph("<b>Be ready for:</b> " + member["question"], styles["BodyCustom"])]
        card = Table([[content]], colWidths=[7.2*inch])
        card.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), PALE),
            ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#D6E2ED")),
            ("LINEBEFORE", (0, 0), (0, -1), 3, BLUE),
            ("LEFTPADDING", (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))
        story.extend([KeepTogether([card]), Spacer(1, 10)])

    story.extend([Spacer(1, 2), Paragraph("Discussion order", styles["MemberTitle"]),
                  Paragraph("Spectrum and masses → graph → dynamic programming → GUI → experiments and confidence model.", styles["BodyCustom"]),
                  Paragraph("Shared limit to remember: DP returns candidate sequences from the observed mass evidence. The confidence model estimates whether the reference is somewhere in that returned set; it does not generate candidates or prove a unique biological sequence.", styles["BodyCustom"])])

    def footer(canvas, _doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#D6E2ED"))
        canvas.line(0.65*inch, 0.42*inch, 7.85*inch, 0.42*inch)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(0.65*inch, 0.27*inch, "SBES 252 · project code discussion")
        canvas.drawRightString(7.85*inch, 0.27*inch, f"Page {_doc.page}")
        canvas.restoreState()

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    build()
