import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import ttkbootstrap as tb
from ttkbootstrap.constants import *
import os
from datetime import date


from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER


# ===================================
# DATA
# ===================================
MATERIAL_POWER = {
    "PLA":  0.10,
    "PETG": 0.15,
    "ABS":  0.20,
    "ASA":  0.20,
    "PC":   0.35,
}


PRINTER_POWER = {
    "Creality K2 Plus": 0.2,
    "Creality Ender 3": 0.12,
    "Creality CR-10": 0.15,
    "BambuLab P1P": 0.25,
    "BambuLab P1S": 0.25,
    "BambuLab X1C": 0.35,
    "Prusa MK4": 0.18,
    "Prusa Mini+": 0.09,
    "Prusa XL": 0.28,
}


PRINTER_BRANDS = {
    "Creality": ["K2 Plus", "Ender 3", "CR-10"],
    "BambuLab": ["P1P", "P1S", "X1C"],
    "Prusa": ["MK4", "Mini+", "XL"]
}


LOCATION_RATES = {
    "Canada": {
        "Alberta": 0.258,
        "British Columbia": 0.1097,
        "Manitoba": 0.106,
        "New Brunswick": 0.147,
        "Newfoundland and Labrador": 0.158,
        "Northwest Territories": 0.410,
        "Nova Scotia": 0.183,
        "Nunavut": 0.354,
        "Ontario": 0.141,
        "Prince Edward Island": 0.184,
        "Quebec": 0.078,
        "Saskatchewan": 0.207,
        "Yukon": 0.187
    },
    "USA": {
        "Alabama": 0.1679,
        "Alaska": 0.2657,
        "Arizona": 0.1562,
        "Arkansas": 0.1332,
        "California": 0.3375,
        "Colorado": 0.1633,
        "Connecticut": 0.2784,
        "Delaware": 0.1839,
        "District of Columbia": 0.2403,
        "Florida": 0.1577,
        "Georgia": 0.1460,
        "Hawaii": 0.3989,
        "Idaho": 0.1251,
        "Illinois": 0.1882,
        "Indiana": 0.1742,
        "Iowa": 0.1354,
        "Kansas": 0.1523,
        "Kentucky": 0.1368,
        "Louisiana": 0.1244,
        "Maine": 0.2955,
        "Maryland": 0.2240,
        "Massachusetts": 0.3151,
        "Michigan": 0.2055,
        "Minnesota": 0.1644,
        "Mississippi": 0.1453,
        "Missouri": 0.1301,
        "Montana": 0.1433,
        "Nebraska": 0.1319,
        "Nevada": 0.1383,
        "New Hampshire": 0.2739,
        "New Jersey": 0.2265,
        "New Mexico": 0.1500,
        "New York": 0.2707,
        "North Carolina": 0.1512,
        "North Dakota": 0.1287,
        "Ohio": 0.1793,
        "Oklahoma": 0.1448,
        "Oregon": 0.1623,
        "Pennsylvania": 0.2058,
        "Rhode Island": 0.3130,
        "South Carolina": 0.1571,
        "South Dakota": 0.1415,
        "Tennessee": 0.1312,
        "Texas": 0.1618,
        "Utah": 0.1375,
        "Vermont": 0.2489,
        "Virginia": 0.1643,
        "Washington": 0.1412,
        "West Virginia": 0.1626,
        "Wisconsin": 0.1845,
        "Wyoming": 0.1518
    }
}


# ===================================
# GLOBAL STATE
# ===================================


last_result = {}


# ===================================
# GRID HELPERS
# ===================================


def section_header(parent, title, row_idx):
    """Bold section label spanning 2 columns."""
    ttk.Separator(parent).grid(row=row_idx, column=0, columnspan=2, sticky="ew", pady=(8, 4))
    ttk.Label(parent, text=title, font=("Segoe UI", 9, "bold")).grid(
        row=row_idx + 1, column=0, columnspan=2, sticky="w", pady=(0, 4)
    )
    return row_idx + 2


def field(parent, label, row_idx, col_idx, default="", colspan=1):
    """Label above, entry below, placed in grid cell."""
    ttk.Label(parent, text=label, font=("Segoe UI", 8), foreground="#aaaaaa").grid(
        row=row_idx, column=col_idx, columnspan=colspan, sticky="w", padx=(0, 6)
    )
    ent = ttk.Entry(parent)
    ent.grid(row=row_idx + 1, column=col_idx, columnspan=colspan, sticky="ew", pady=(0, 6), padx=(0, 6))
    if default:
        ent.insert(0, default)
    return ent


def dropdown_field(parent, label, row_idx, col_idx, values, colspan=1):
    """Label above, combobox below."""
    ttk.Label(parent, text=label, font=("Segoe UI", 8), foreground="#aaaaaa").grid(
        row=row_idx, column=col_idx, columnspan=colspan, sticky="w", padx=(0, 6)
    )
    var = tk.StringVar()
    combo = ttk.Combobox(parent, textvariable=var, state="readonly")
    combo["values"] = values
    if values:
        combo.current(0)
    combo.grid(row=row_idx + 1, column=col_idx, columnspan=colspan, sticky="ew", pady=(0, 6), padx=(0, 6))
    return var, combo


# ===================================
# PDF QUOTE GENERATOR
# ===================================


def generate_quote_pdf(your_name, quote_for, part, qty, breakdown, selling_price, save_path):
    doc = SimpleDocTemplate(
        save_path,
        pagesize=letter,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )


    dark  = colors.HexColor("#1a1a2e")
    teal  = colors.HexColor("#00b4d8")
    light = colors.HexColor("#f0f4f8")
    mid   = colors.HexColor("#4a5568")
    white = colors.white


    styles = getSampleStyleSheet()


    style_title = ParagraphStyle("QuoteTitle", fontName="Helvetica-Bold", fontSize=26, textColor=dark, spaceAfter=2)
    style_label = ParagraphStyle("Label", fontName="Helvetica-Bold", fontSize=9, textColor=mid, spaceAfter=1)
    style_value = ParagraphStyle("Value", fontName="Helvetica", fontSize=11, textColor=dark, spaceAfter=8)
    style_section = ParagraphStyle("Section", fontName="Helvetica-Bold", fontSize=10, textColor=teal, spaceBefore=14, spaceAfter=4)
    style_footer = ParagraphStyle("Footer", fontName="Helvetica", fontSize=8, textColor=mid, alignment=TA_CENTER)


    total_price = selling_price * qty
    story = []


    header_data = [[
        Paragraph("PRINT QUOTE", style_title),
        Paragraph(
            f"Date: {date.today().strftime('%B %d, %Y')}<br/>Quote valid for 30 days",
            ParagraphStyle("hr", fontName="Helvetica", fontSize=9, textColor=mid, alignment=TA_RIGHT)
        )
    ]]
    header_table = Table(header_data, colWidths=[4 * inch, 2.5 * inch])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN",  (1, 0), (1, 0),  "RIGHT"),
    ]))
    story.append(header_table)
    story.append(HRFlowable(width="100%", thickness=2, color=teal, spaceAfter=14))


    info_data = [
        [Paragraph("YOUR NAME", style_label), Paragraph("QUOTE FOR", style_label), Paragraph("PART NAME", style_label), Paragraph("QUANTITY", style_label)],
        [Paragraph(your_name or "N/A", style_value), Paragraph(quote_for or "N/A", style_value), Paragraph(part or "N/A", style_value), Paragraph(str(qty), style_value)],
    ]
    info_table = Table(info_data, colWidths=[1.6 * inch, 1.6 * inch, 2.0 * inch, 1.3 * inch])
    info_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [light, white]),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 16))


    story.append(Paragraph("COST BREAKDOWN (per unit)", style_section))
    story.append(HRFlowable(width="100%", thickness=0.5, color=teal, spaceAfter=6))


    breakdown_rows = [
    ["Cost Component", "Amount"],
    ["Material", f"${breakdown['material']:.2f}"],
    ["Energy", f"${breakdown['energy']:.2f}"],
    ["Wear & Tear", f"${breakdown['wear']:.2f}"],
    ["Labor", f"${breakdown['labor']:.2f}"],
    ["Additional Costs", f"${breakdown['extra']:.2f}"],
    ["Total Cost", f"${breakdown['total']:.2f}"],
    ["Unit Selling Price", f"${selling_price:.2f}"],
]
    bt = Table(breakdown_rows, colWidths=[4.5 * inch, 2 * inch])
    bt.setStyle(TableStyle([
        ("FONTNAME",       (0, 0), (-1, 0),   "Helvetica-Bold"),
        ("FONTSIZE",       (0, 0), (-1, 0),   9),
        ("TEXTCOLOR",      (0, 0), (-1, 0),   white),
        ("BACKGROUND",     (0, 0), (-1, 0),   dark),
        ("ALIGN",          (1, 0), (1, -1),   "RIGHT"),
        ("FONTNAME",       (0, 1), (-1, -1),  "Helvetica"),
        ("FONTSIZE",       (0, 1), (-1, -1),  10),
        ("TEXTCOLOR",      (0, 1), (-1, -1),  dark),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2),  [white, light]),
        ("FONTNAME",       (0, -1), (-1, -1), "Helvetica-Bold"),
        ("TEXTCOLOR",      (0, -1), (-1, -1), teal),
        ("BACKGROUND",     (0, -1), (-1, -1), colors.HexColor("#e8f8fc")),
        ("BOTTOMPADDING",  (0, 0), (-1, -1),  7),
        ("TOPPADDING",     (0, 0), (-1, -1),  7),
        ("LEFTPADDING",    (0, 0), (-1, -1),  10),
        ("LINEBELOW",      (0, -2), (-1, -2), 1, teal),
    ]))
    story.append(bt)
    story.append(Spacer(1, 20))


    story.append(Paragraph("ORDER TOTAL", style_section))
    story.append(HRFlowable(width="100%", thickness=0.5, color=teal, spaceAfter=6))


    total_rows = [
        ["Description", "Unit Price", "Qty", "Total"],
        [part or "3D Printed Part", f"${selling_price:.2f}", str(qty), f"${total_price:.2f}"],
    ]
    tt = Table(total_rows, colWidths=[3 * inch, 1.3 * inch, 0.7 * inch, 1.5 * inch])
    tt.setStyle(TableStyle([
        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0),  9),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  white),
        ("BACKGROUND",    (0, 0), (-1, 0),  dark),
        ("ALIGN",         (1, 0), (-1, -1), "RIGHT"),
        ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",      (0, 1), (-1, -1), 11),
        ("TEXTCOLOR",     (0, 1), (-1, -1), dark),
        ("BACKGROUND",    (0, 1), (-1, 1),  light),
        ("FONTNAME",      (3, 1), (3, 1),   "Helvetica-Bold"),
        ("TEXTCOLOR",     (3, 1), (3, 1),   teal),
        ("FONTSIZE",      (3, 1), (3, 1),   13),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("LINEBELOW",     (0, -1), (-1, -1), 2, teal),
    ]))
    story.append(tt)
    story.append(Spacer(1, 40))


    story.append(HRFlowable(width="100%", thickness=0.5, color=mid, spaceAfter=6))
    story.append(Paragraph(
        "This quote was generated by the 3D Printing Cost Calculator. "
        "Prices are estimates and may vary. Quote valid for 30 days from date of issue.",
        style_footer
    ))


    doc.build(story)




# ===================================
# QUOTE DIALOG
# ===================================


def open_quote_dialog():
    if not last_result:
        messagebox.showwarning("No Calculation", "Please calculate a price first.")
        return


    dialog = tk.Toplevel(root)
    dialog.title("Print Quote")
    dialog.resizable(False, False)
    dialog.grab_set()


    root.update_idletasks()
    rx = root.winfo_x() + root.winfo_width() // 2
    ry = root.winfo_y() + root.winfo_height() // 2
    dialog.geometry(f"340x270+{rx - 170}+{ry - 135}")


    ttk.Label(dialog, text="Quote Details", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
    ttk.Separator(dialog).pack(fill="x", padx=16)


    f = ttk.Frame(dialog, padding=(16, 8))
    f.pack(fill="x")
    f.columnconfigure(1, weight=1)


    ttk.Label(f, text="Your Name").grid(row=0, column=0, sticky="w", pady=5)
    your_name_entry = ttk.Entry(f)
    your_name_entry.grid(row=0, column=1, sticky="ew", padx=(10, 0))


    ttk.Label(f, text="Quote For").grid(row=1, column=0, sticky="w", pady=5)
    quote_for_entry = ttk.Entry(f)
    quote_for_entry.grid(row=1, column=1, sticky="ew", padx=(10, 0))


    ttk.Label(f, text="Part Name").grid(row=2, column=0, sticky="w", pady=5)
    part_entry = ttk.Entry(f)
    part_entry.grid(row=2, column=1, sticky="ew", padx=(10, 0))


    ttk.Label(f, text="Quantity").grid(row=3, column=0, sticky="w", pady=5)
    qty_entry = ttk.Entry(f)
    qty_entry.insert(0, "1")
    qty_entry.grid(row=3, column=1, sticky="ew", padx=(10, 0))


    def do_generate():
        your_name = your_name_entry.get().strip()
        quote_for = quote_for_entry.get().strip()
        part = part_entry.get().strip()
        try:
            qty = int(qty_entry.get().strip())
            if qty < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Quantity", "Please enter a whole number greater than 0.", parent=dialog)
            return


        save_path = filedialog.asksaveasfilename(
            parent=dialog,
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"quote_{part.replace(' ', '_') or 'part'}.pdf",
            title="Save Quote PDF"
        )
        if not save_path:
            return


        try:
            generate_quote_pdf(
                your_name=your_name,
                quote_for=quote_for,
                part=part,
                qty=qty,
                breakdown=last_result["breakdown"],
                selling_price=last_result["selling_price"],
                save_path=save_path,
            )
            dialog.destroy()
            messagebox.showinfo("Quote Saved", f"Quote saved to:\n{save_path}")
            try:
                os.startfile(save_path)
            except Exception:
                try:
                    import subprocess, sys
                    if sys.platform == "darwin":
                        subprocess.Popen(["open", save_path])
                    else:
                        subprocess.Popen(["xdg-open", save_path])
                except Exception:
                    pass
        except Exception as e:
            messagebox.showerror("Error", f"Could not generate PDF:\n{e}", parent=dialog)


    btn_frame = ttk.Frame(dialog, padding=(16, 6))
    btn_frame.pack(fill="x")
    ttk.Button(btn_frame, text="Cancel", bootstyle="secondary", command=dialog.destroy).pack(side="right", padx=(4, 0))
    ttk.Button(btn_frame, text="Generate PDF", bootstyle="info", command=do_generate).pack(side="right")




# ===================================
# CALCULATION
# ===================================


def calculate():
    try:
        grams      = float(entry_grams.get())
        spool_cost = float(entry_spool_cost.get())
        hours      = float(entry_hours.get())
        minutes    = float(entry_minutes.get())
        print_time = hours + (minutes / 60)


        #brand   = printer_brand_var.get()
        #model   = printer_model_var.get()
       
        #printer = f"{brand} {model}"
        country = country_var.get()
        state   = state_var.get()


        power = MATERIAL_POWER.get(material_type_var.get(), 0.2)
        electricity_rate = LOCATION_RATES.get(country, {}).get(state, 0)


        machine_cost = float(entry_machine_cost.get())
        machine_life = float(entry_machine_life.get())
        labor_time   = float(entry_labor_time.get())
        labor_rate   = float(entry_labor_rate.get())
        extra_cost   = float(entry_extra.get())
        margin       = float(entry_margin.get()) / 100


        material_cost = (grams / 1000) * spool_cost
        energy_cost   = power * print_time * electricity_rate
        wear_cost     = machine_cost * (print_time / machine_life)
        prep_cost     = (labor_time / 60) * labor_rate


        total_cost   = material_cost + energy_cost + wear_cost + prep_cost + extra_cost
        selling_price = total_cost * (1 + margin)


        last_result["breakdown"] = {
            "material":   material_cost,
            "energy":     energy_cost,
            "wear":       wear_cost,
            "labor":      prep_cost,
            "extra":      extra_cost,
            "total":      total_cost,
        }
        last_result["selling_price"] = selling_price


        result.set(
            f"Material:      ${material_cost:.2f}\n"
            f"Energy:        ${energy_cost:.2f}\n"
            f"Wear & Tear:   ${wear_cost:.2f}\n"
            f"Labor:         ${prep_cost:.2f}\n\n"
            f"Total Mfg. Cost:    ${total_cost:.2f}\n\n"
            f"Selling Price: ${selling_price:.2f}"
        )
        price_var.set(f"${selling_price:.2f}")
        quote_btn.pack(fill="x", pady=(6, 0))


    except Exception:
        result.set("Please check your inputs.")




# =====================================
# WINDOW
# =====================================


root = tb.Window(themename="darkly")
root.title("3D Printing Cost Estimator")
root.geometry("1100x680")
root.resizable(True, True)


main = ttk.Frame(root, padding=10)
main.pack(fill="both", expand=True)
main.columnconfigure(0, weight=3)
main.columnconfigure(1, weight=2)
main.rowconfigure(0, weight=1)


# =====================================
# LEFT SIDE: SCROLLABLE INPUT PANEL
# =====================================


left_outer = ttk.LabelFrame(main, text=" Print Settings ", padding=0)
left_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
left_outer.rowconfigure(0, weight=1)
left_outer.columnconfigure(0, weight=1)


canvas = tk.Canvas(left_outer, highlightthickness=0, bg="#222222")
canvas.grid(row=0, column=0, sticky="nsew")


scrollbar = ttk.Scrollbar(left_outer, orient="vertical", command=canvas.yview)
scrollbar.grid(row=0, column=1, sticky="ns")
canvas.configure(yscrollcommand=scrollbar.set)


inner = ttk.Frame(canvas, padding=(12, 8))
inner_window = canvas.create_window((0, 0), window=inner, anchor="nw")


def on_inner_configure(event):
    canvas.configure(scrollregion=canvas.bbox("all"))


def on_canvas_configure(event):
    canvas.itemconfig(inner_window, width=event.width)


inner.bind("<Configure>", on_inner_configure)
canvas.bind("<Configure>", on_canvas_configure)


def on_mousewheel(event):
    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


canvas.bind_all("<MouseWheel>", on_mousewheel)


# Make both columns in inner share space equally
inner.columnconfigure(0, weight=1)
inner.columnconfigure(1, weight=1)


r = 0  # running grid row counter


# ---- LOCATION  (2 dropdowns side by side) ----
ttk.Label(inner, text="LOCATION", font=("Segoe UI", 9, "bold")).grid(
    row=r, column=0, columnspan=2, sticky="w", pady=(0, 4)
)
r += 1


ttk.Label(inner, text="Country", font=("Segoe UI", 8), foreground="#aaaaaa").grid(row=r, column=0, sticky="w", padx=(0, 6))
ttk.Label(inner, text="Province / State", font=("Segoe UI", 8), foreground="#aaaaaa").grid(row=r, column=1, sticky="w", padx=(0, 6))
r += 1


country_var = tk.StringVar()
country_dropdown = ttk.Combobox(inner, textvariable=country_var, state="readonly")
country_dropdown["values"] = list(LOCATION_RATES.keys())
country_dropdown.current(0)
country_dropdown.grid(row=r, column=0, sticky="ew", pady=(0, 6), padx=(0, 6))


state_var = tk.StringVar()
state_dropdown = ttk.Combobox(inner, textvariable=state_var, state="readonly")
state_dropdown.grid(row=r, column=1, sticky="ew", pady=(0, 6), padx=(0, 0))
r += 1


def update_states(event=None):
    states = list(LOCATION_RATES.get(country_var.get(), {}).keys())
    state_dropdown["values"] = states
    if states:
        state_dropdown.current(0)


country_dropdown.bind("<<ComboboxSelected>>", update_states)
update_states()


# ---- MATERIAL ----
r = section_header(inner, "MATERIAL", r)


# Row: Type (full width)
ttk.Label(inner, text="Type", font=("Segoe UI", 8), foreground="#aaaaaa").grid(
    row=r, column=0, columnspan=2, sticky="w"
)
r += 1
material_type_var = tk.StringVar()
material_type_dropdown = ttk.Combobox(inner, textvariable=material_type_var, state="readonly")
material_type_dropdown["values"] = ["PLA", "PETG", "ABS", "ASA", "PC"]
material_type_dropdown.current(0)
material_type_dropdown.grid(row=r, column=0, columnspan=2, sticky="ew", pady=(0, 6))
r += 1


# Row: Material Used | Spool Cost
entry_grams      = field(inner, "Material Used (g)", r, 0, "50")
entry_spool_cost = field(inner, "Spool Cost ($/kg)",  r, 1, "25")
r += 2
'''
# ---- PRINTER ----
r = section_header(inner, "PRINTER", r)


ttk.Label(inner, text="Brand", font=("Segoe UI", 8), foreground="#aaaaaa").grid(row=r, column=0, sticky="w", padx=(0, 6))
ttk.Label(inner, text="Model", font=("Segoe UI", 8), foreground="#aaaaaa").grid(row=r, column=1, sticky="w")
r += 1


printer_brand_var = tk.StringVar()
printer_brand_dropdown = ttk.Combobox(inner, textvariable=printer_brand_var, state="readonly")
printer_brand_dropdown["values"] = list(PRINTER_BRANDS.keys())
printer_brand_dropdown.current(0)
printer_brand_dropdown.grid(row=r, column=0, sticky="ew", pady=(0, 6), padx=(0, 6))


printer_model_var = tk.StringVar()
printer_model_dropdown = ttk.Combobox(inner, textvariable=printer_model_var, state="readonly")
printer_model_dropdown.grid(row=r, column=1, sticky="ew", pady=(0, 6))
r += 1


def update_models(event=None):
    models = PRINTER_BRANDS.get(printer_brand_var.get(), [])
    printer_model_dropdown["values"] = models
    if models:
        printer_model_dropdown.current(0)


printer_brand_dropdown.bind("<<ComboboxSelected>>", update_models)
update_models()
'''


# ---- MACHINE ----
r = section_header(inner, "MACHINE", r)


# Row: Print Hours | Print Minutes
entry_hours   = field(inner, "Print Time (hrs)", r, 0, "1")
entry_minutes = field(inner, "Print Time (min)", r, 1, "30")
r += 2


# Row: Machine Cost | Machine Life
entry_machine_cost = field(inner, "Machine Cost ($)",   r, 0, "400")
entry_machine_life = field(inner, "Machine Life (hrs)", r, 1, "2000")
r += 2


# ---- LABOR & PRICING ----
r = section_header(inner, "LABOR & PRICING", r)


# Row: Labor Time | Labor Rate
entry_labor_time = field(inner, "Labor Time (min)", r, 0, "15")
entry_labor_rate = field(inner, "Labor Rate ($/hr)", r, 1, "20")
r += 2


# Row: Additional Costs | Profit Margin
entry_extra  = field(inner, "Additional Costs ($)", r, 0, "0")
entry_margin = field(inner, "Profit Margin (%)",    r, 1, "30")
r += 2


ttk.Button(
    inner,
    text="CALCULATE",
    bootstyle="success",
    command=calculate
).grid(row=r, column=0, columnspan=2, sticky="ew", pady=(10, 4))


# =====================================
# RIGHT SIDE: RESULTS
# =====================================


right = ttk.LabelFrame(main, text=" Results ", padding=14)
right.grid(row=0, column=1, sticky="nsew")
right.rowconfigure(2, weight=1)
right.columnconfigure(0, weight=1)


ttk.Label(
    right,
    text="SELLING PRICE",
    font=("Segoe UI", 9, "bold")
).grid(row=0, column=0, pady=(6, 2))


price_var = tk.StringVar(value="$0.00")
price_label = ttk.Label(
    right,
    textvariable=price_var,
    font=("Segoe UI", 36, "bold"),
    bootstyle="success"
)
price_label.grid(row=1, column=0, pady=(0, 14))


ttk.Separator(right).grid(row=2, column=0, sticky="ew", pady=(0, 10))


result = tk.StringVar(value="Enter values and\npress Calculate")
result_label = ttk.Label(
    right,
    textvariable=result,
    justify="left",
    font=("Consolas", 10)
)
result_label.grid(row=3, column=0, sticky="nw", padx=4)


quote_container = ttk.Frame(right)
quote_container.grid(row=4, column=0, sticky="ew", pady=(14, 0))
quote_container.columnconfigure(0, weight=1)


quote_btn = ttk.Button(
    quote_container,
    text="🖨  Print the Quote",
    bootstyle="info-outline",
    command=open_quote_dialog
)


root.mainloop()


