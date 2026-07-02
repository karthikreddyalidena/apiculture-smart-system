import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_presentation(output_path):
    prs = Presentation()
    # Set slide dimensions to widescreen 16:9
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)
    blank_slide_layout = prs.slide_layouts[6] # blank layout

    # Premium Theme Colors
    BG_COLOR = RGBColor(8, 14, 11)       # Deep charcoal-green
    TEXT_LIGHT = RGBColor(240, 248, 244) # Off-white
    ACCENT_CYAN = RGBColor(0, 229, 255)  # 6G Cyan
    ACCENT_GOLD = RGBColor(255, 179, 0)  # Honey Gold
    MUTED_SAGE = RGBColor(122, 158, 144) # Sage Green
    CARD_BG = RGBColor(16, 28, 22)       # Light panels

    def set_slide_background(slide):
        # Draw background shape
        bg = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
        )
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_COLOR
        bg.line.fill.background() # no line

    def add_header(slide, title_text, category_text="6G SMART APICULTURE"):
        # Add running category
        cat_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(10), Inches(0.3))
        tf_cat = cat_box.text_frame
        tf_cat.word_wrap = True
        p_cat = tf_cat.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.name = "Arial"
        p_cat.font.size = Pt(9)
        p_cat.font.bold = True
        p_cat.font.color.rgb = ACCENT_CYAN
        
        # Add Slide Title
        title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.6), Inches(12), Inches(0.8))
        tf_title = title_box.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = title_text
        p_title.font.name = "Arial"
        p_title.font.size = Pt(28)
        p_title.font.bold = True
        p_title.font.color.rgb = TEXT_LIGHT

    # ==================== SLIDE 1: TITLE SLIDE ====================
    slide1 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide1)

    # Decorative Cyan Bar
    bar = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.5), Inches(0.12), Inches(4.5))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_CYAN
    bar.line.fill.background()

    # Title & Subtitle box
    t_box = slide1.shapes.add_textbox(Inches(1.2), Inches(1.5), Inches(11), Inches(3.0))
    tf1 = t_box.text_frame
    tf1.word_wrap = True
    
    p1 = tf1.paragraphs[0]
    p1.text = "6G Synchronization for Effective\nApiculture Smart Farming"
    p1.font.name = "Arial"
    p1.font.size = Pt(40)
    p1.font.bold = True
    p1.font.color.rgb = TEXT_LIGHT
    p1.space_after = Pt(20)

    p2 = tf1.add_paragraph()
    p2.text = "A Major Project Defense Presentation  |  Master of Technology"
    p2.font.name = "Arial"
    p2.font.size = Pt(16)
    p2.font.color.rgb = ACCENT_GOLD
    p2.space_after = Pt(10)

    # Info box (Student/Guide details)
    info_box = slide1.shapes.add_textbox(Inches(1.2), Inches(4.6), Inches(11), Inches(2.0))
    tf_info = info_box.text_frame
    
    p_stu = tf_info.paragraphs[0]
    p_stu.text = "Submitted by:  E.Madhumitha  (Regd No. 24891DB210)"
    p_stu.font.name = "Arial"
    p_stu.font.size = Pt(13)
    p_stu.font.bold = True
    p_stu.font.color.rgb = TEXT_LIGHT
    
    p_gui = tf_info.add_paragraph()
    p_gui.text = "Under the guidance of:  Dr. Bh. V. RamaKrishna (Associate Professor & HOD)"
    p_gui.font.name = "Arial"
    p_gui.font.size = Pt(13)
    p_gui.font.color.rgb = MUTED_SAGE
    p_gui.space_before = Pt(5)

    p_dept = tf_info.add_paragraph()
    p_dept.text = "Department of Artificial Intelligence and Data Science  |  Vignan Institute of Technology AND Science"
    p_dept.font.name = "Arial"
    p_dept.font.size = Pt(12)
    p_dept.font.color.rgb = MUTED_SAGE
    p_dept.space_before = Pt(5)

    # ==================== SLIDE 2: ABSTRACT ====================
    slide2 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide2)
    add_header(slide2, "Abstract")

    body_box = slide2.shapes.add_textbox(Inches(0.6), Inches(1.8), Inches(12.1), Inches(4.8))
    tf2 = body_box.text_frame
    tf2.word_wrap = True

    bullets = [
        ("Ecological & Agricultural Significance", "Honey bees are critical pollinators contributing substantially to global food security. Apiculture health acts as a vital biological indicator.", ACCENT_GOLD),
        ("Limitations of Legacy Systems", "Current IoT monitoring networks face high package drop rates, high energy budgets, and communication latency (averaging 10.5% drops in dense cover).", TEXT_LIGHT),
        ("6G Sub-THz Solution", "We propose a novel framework utilizing 6G sub-terahertz (0.1-10 THz) communication to synchronize I-Hive edge sensors at 0.8ms latency.", ACCENT_CYAN),
        ("AI-Driven Decision Support", "Integrates random forest classifier models achieving 89.5% accuracy in flagging parasite infestations, backed by a dynamic NOMA channel allocator (99.5% data delivery).", TEXT_LIGHT)
    ]

    for title, desc, clr in bullets:
        p = tf2.add_paragraph()
        p.text = f"•  {title}:  "
        p.font.name = "Arial"
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = clr
        
        # Add description inline
        run = p.add_run()
        run.text = desc
        run.font.name = "Arial"
        run.font.size = Pt(14)
        run.font.bold = False
        run.font.color.rgb = TEXT_LIGHT if clr != TEXT_LIGHT else MUTED_SAGE
        p.space_after = Pt(14)

    # ==================== SLIDE 3: PROBLEM STATEMENT ====================
    slide3 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide3)
    add_header(slide3, "Problem Statement & Motivation")

    # Column 1: The Problem
    col1 = slide3.shapes.add_textbox(Inches(0.6), Inches(1.8), Inches(5.8), Inches(4.8))
    tf_col1 = col1.text_frame
    tf_col1.word_wrap = True
    p_col1_title = tf_col1.paragraphs[0]
    p_col1_title.text = "Key Ecological Threats"
    p_col1_title.font.name = "Arial"
    p_col1_title.font.size = Pt(20)
    p_col1_title.font.bold = True
    p_col1_title.font.color.rgb = ACCENT_GOLD
    p_col1_title.space_after = Pt(12)

    threats = [
        "Catastrophic colony collapse due to undetected Varroa Destructor mite surges.",
        "Brood thermal contraction from local micro-climate deviations below homeostatic range (34.4°C - 35.2°C).",
        "Ineffective manual beekeeping cycles that disrupt the colony's environment."
    ]
    for t in threats:
        p = tf_col1.add_paragraph()
        p.text = f"▪  {t}"
        p.font.name = "Arial"
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(8)

    # Column 2: The Communication Bottleneck
    col2 = slide3.shapes.add_textbox(Inches(6.8), Inches(1.8), Inches(5.8), Inches(4.8))
    tf_col2 = col2.text_frame
    tf_col2.word_wrap = True
    p_col2_title = tf_col2.paragraphs[0]
    p_col2_title.text = "Network Challenges"
    p_col2_title.font.name = "Arial"
    p_col2_title.font.size = Pt(20)
    p_col2_title.font.bold = True
    p_col2_title.font.color.rgb = ACCENT_CYAN
    p_col2_title.space_after = Pt(12)

    challenges = [
        "Bandwidth limitations when streaming multi-channel raw acoustic and thermal telemetry.",
        "High propagation loss and canopy shadowing in dense forest apiaries under 4G/5G.",
        "Zero packet priority features causing critical pest warnings to be delayed or lost."
    ]
    for c in challenges:
        p = tf_col2.add_paragraph()
        p.text = f"▪  {c}"
        p.font.name = "Arial"
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(8)

    # ==================== SLIDE 4: OBJECTIVES ====================
    slide4 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide4)
    add_header(slide4, "Research Objectives")

    body4 = slide4.shapes.add_textbox(Inches(0.6), Inches(1.8), Inches(12.1), Inches(4.8))
    tf4 = body4.text_frame
    tf4.word_wrap = True

    objs = [
        ("Design a 6G-Enabled Smart Apiculture Architecture", "To establish an intelligent, AI-native edge network layout linking remote hives seamlessly."),
        ("Implement Real-Time Hive Monitoring", "To collect high-frequency acoustics, thermal grids, and weight dynamics continuously."),
        ("Apply Machine Learning for Anomaly Detection", "To implement ensemble classification models (Decision Tree, Random Forest) on edge gateways to flag infestations early."),
        ("Compare Network Communications", "To evaluate latencies and packet collision thresholds of 3G/4G, 5G, and 6G technologies in remote environments.")
    ]

    for o_t, o_d in objs:
        p = tf4.add_paragraph()
        p.text = f"✔  {o_t}:  "
        p.font.name = "Arial"
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN
        
        run = p.add_run()
        run.text = o_d
        run.font.name = "Arial"
        run.font.size = Pt(14)
        run.font.bold = False
        run.font.color.rgb = MUTED_SAGE
        p.space_after = Pt(12)

    # ==================== SLIDE 5: SYSTEM ARCHITECTURE ====================
    slide5 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide5)
    add_header(slide5, "Proposed 6G Smart Apiculture Framework")

    # Add three columns representing the layers
    layers = [
        ("1. Data Ingestion Layer", "Housed inside the hive.\n- DHT22 (Temp & Humidity)\n- HX711 (Weight amplifier scale)\n- Piezoelectric Microphone\n- Streams raw telemetry via low-power wide-area interfaces.", CARD_BG, ACCENT_GOLD),
        ("2. Edge Network Layer", "Housed at the apiary gateway.\n- 6G sub-THz transceiver node\n- Edge processor (STM32/RPi)\n- Performs bandpass filter & FFT\n- Runs Random Forest anomaly classifier locally (0.8ms latency).", CARD_BG, ACCENT_CYAN),
        ("3. Application Layer", "Cloud and end-user interfaces.\n- Web Dashboard (Leaflet Maps)\n- Automated alert dispatch\n- Blockchain ledger writes to log honey harvesting batches safely.", CARD_BG, TEXT_LIGHT)
    ]

    for idx, (title, desc, bg_c, acc_c) in enumerate(layers):
        left = Inches(0.6 + idx * 4.1)
        width = Inches(3.9)
        top = Inches(1.8)
        height = Inches(4.5)
        
        # Add Card
        card = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg_c
        card.line.color.rgb = ACCENT_CYAN if acc_c == ACCENT_CYAN else RGBColor(40,60,50)
        card.line.width = Pt(1.5)
        
        tf_c = card.text_frame
        tf_c.word_wrap = True
        tf_c.margin_left = Inches(0.2)
        tf_c.margin_right = Inches(0.2)
        tf_c.margin_top = Inches(0.2)
        
        p_t = tf_c.paragraphs[0]
        p_t.text = title
        p_t.font.name = "Arial"
        p_t.font.size = Pt(16)
        p_t.font.bold = True
        p_t.font.color.rgb = acc_c
        p_t.space_after = Pt(14)
        
        p_d = tf_c.add_paragraph()
        p_d.text = desc
        p_d.font.name = "Arial"
        p_d.font.size = Pt(13)
        p_d.font.color.rgb = TEXT_LIGHT
        p_d.line_spacing = 1.3

    # ==================== SLIDE 6: DATASET & PREPROCESSING ====================
    slide6 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide6)
    add_header(slide6, "Data Collection & CSV Conversion")

    col1 = slide6.shapes.add_textbox(Inches(0.6), Inches(1.8), Inches(5.8), Inches(4.8))
    tf_c1 = col1.text_frame
    tf_c1.word_wrap = True
    p_c1_title = tf_c1.paragraphs[0]
    p_c1_title.text = "Environment Setup"
    p_c1_title.font.name = "Arial"
    p_c1_title.font.size = Pt(18)
    p_c1_title.font.bold = True
    p_c1_title.font.color.rgb = ACCENT_GOLD
    p_c1_title.space_after = Pt(12)

    env_points = [
        "Data collection was conducted in remote forest apiaries (Rampachowdavaram, AP, India).",
        "Sensors record parameters dynamically: brood temp, hive humidity, load weight, and acoustic FFT arrays.",
        "Measurements logged at 10-second intervals and accumulated continuously in edge cache files."
    ]
    for pt in env_points:
        p = tf_c1.add_paragraph()
        p.text = f"•  {pt}"
        p.font.name = "Arial"
        p.font.size = Pt(13.5)
        p.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(10)

    col2 = slide6.shapes.add_textbox(Inches(6.8), Inches(1.8), Inches(5.8), Inches(4.8))
    tf_c2 = col2.text_frame
    tf_c2.word_wrap = True
    p_c2_title = tf_c2.paragraphs[0]
    p_c2_title.text = "Data Conversion Pipeline"
    p_c2_title.font.name = "Arial"
    p_c2_title.font.size = Pt(18)
    p_c2_title.font.bold = True
    p_c2_title.font.color.rgb = ACCENT_CYAN
    p_c2_title.space_after = Pt(12)

    conv_points = [
        "Digitized signals are packaged with hive IDs and timestamps.",
        "Edge nodes periodically aggregate and serialize local buffers into standardized CSV formats for ML training.",
        "Features extracted: absolute temp drift, daily weight delta (foraging return), and spectral density peak frequency."
    ]
    for pt in conv_points:
        p = tf_c2.add_paragraph()
        p.text = f"•  {pt}"
        p.font.name = "Arial"
        p.font.size = Pt(13.5)
        p.font.color.rgb = TEXT_LIGHT
        p.space_after = Pt(10)

    # ==================== SLIDE 7: MACHINE LEARNING ACCURACY ====================
    slide7 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide7)
    add_header(slide7, "Table 2: Comparative Classifier Accuracy")

    # Table size and position
    left = Inches(1.5)
    top = Inches(1.8)
    width = Inches(10.33)
    height = Inches(4.5)

    rows = 9
    cols = 4
    table_shape = slide7.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table

    # Set column widths
    table.columns[0].width = Inches(3.33)
    table.columns[1].width = Inches(2.0)
    table.columns[2].width = Inches(2.0)
    table.columns[3].width = Inches(3.0)

    headers = ["Classification Model", "Accuracy (%)", "Precision (%)", "Strategic Interpretation"]
    data = [
        ["Decision Tree", "89.5%", "89.1%", "High accuracy, quick processing at edge"],
        ["Random Forest", "88.5%", "88.0%", "Extremely stable, minimal overfitting"],
        ["Gradient Boosting", "85.0%", "84.5%", "Good rate, higher latency demand"],
        ["XGBoost", "83.6%", "83.1%", "Strong multi-sensor classification"],
        ["K-Nearest Neighbors (KNN)", "76.5%", "76.0%", "Accuracy drops in remote scales"],
        ["Logistic Regression", "75.0%", "74.8%", "Baseline validation model"],
        ["Naive Bayes", "73.2%", "72.8%", "Fast calculation, lower sensitivity"],
        ["Support Vector Machine (SVM)", "69.0%", "68.5%", "High compute overhead, poor output"]
    ]

    # Populate Headers
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = CARD_BG
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.alignment = PP_ALIGN.CENTER
        p.font.name = "Arial"
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN

    # Populate Data
    for r_idx, row_data in enumerate(data):
        for c_idx, val in enumerate(row_data):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            # Alternating background colors
            cell.fill.fore_color.rgb = RGBColor(12, 22, 17) if r_idx % 2 == 0 else BG_COLOR
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.alignment = PP_ALIGN.CENTER if c_idx in [1, 2] else PP_ALIGN.LEFT
            p.font.name = "Arial"
            p.font.size = Pt(11)
            p.font.color.rgb = TEXT_LIGHT
            if c_idx == 0:
                p.font.bold = True
            if c_idx == 1 and val in ["89.5%", "88.5%"]:
                p.font.color.rgb = ACCENT_GOLD

    # ==================== SLIDE 8: 3G/5G/6G COMPARATIVE MATRIX ====================
    slide8 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide8)
    add_header(slide8, "Table 1: Comparative Network Performance Analytics")

    # Table position
    left = Inches(0.6)
    top = Inches(1.8)
    width = Inches(12.1)
    height = Inches(4.8)

    rows = 10
    cols = 5
    table_shape2 = slide8.shapes.add_table(rows, cols, left, top, width, height)
    table2 = table_shape2.table

    table2.columns[0].width = Inches(2.6)
    table2.columns[1].width = Inches(2.0)
    table2.columns[2].width = Inches(2.0)
    table2.columns[3].width = Inches(2.0)
    table2.columns[4].width = Inches(3.5)

    headers2 = ["Metric Attribute", "3G/4G Network", "5G Standard", "6G THz Sync", "Strategic Result"]
    data2 = [
        ["Brood Area Coverage", "50-100 cm²", "100-200 cm²", "300-450 cm²", "Improved survival rate"],
        ["Pollen Collection", "5-10 gm", "10-16 gm", "17-26 gm", "Optimized forage tracking"],
        ["Vitellogenin rate", "25%", "56%", "78%", "Stronger immune response"],
        ["Hatching success", "45%", "64.3%", "89.5%", "High climate accuracy"],
        ["Varroa density", "35%", "15%", "6%", "Early mite containment"],
        ["Immune Gene Expression", "41%", "27%", "5%", "Minimal colony stress"],
        ["Egg size", "4.9 mm", "5.2 mm", "6.1 mm", "Healthy queen profile"],
        ["Hive Temp Adjust Rate", "35°C in 72s", "35°C in 30s", "35°C in 3s", "Real-time edge control"],
        ["Adult Population Size", "55K bees", "65K bees", "80K bees", "Max honey harvesting"]
    ]

    # Populate Headers
    for c_idx, h_text in enumerate(headers2):
        cell = table2.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = CARD_BG
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.alignment = PP_ALIGN.CENTER
        p.font.name = "Arial"
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN

    # Populate Data
    for r_idx, row_data in enumerate(data2):
        for c_idx, val in enumerate(row_data):
            cell = table2.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(12, 22, 17) if r_idx % 2 == 0 else BG_COLOR
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.alignment = PP_ALIGN.CENTER if c_idx in [1, 2, 3] else PP_ALIGN.LEFT
            p.font.name = "Arial"
            p.font.size = Pt(10.5)
            p.font.color.rgb = TEXT_LIGHT
            if c_idx == 3:
                p.font.color.rgb = ACCENT_GOLD
                p.font.bold = True

    # ==================== SLIDE 9: ADVANTAGES & LIFT ====================
    slide9 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide9)
    add_header(slide9, "Advantages of 6G Synchronization")

    # Add three text cards
    advs = [
        ("Ultra-Low Latency & High Speed", "Facilitates 0.8ms transmission delay. Edge gateways analyze continuous sound waves instantly without bottlenecking. Resolves canopy path loss.", ACCENT_CYAN),
        ("Homeostatic Climate Control", "Allows sub-THz dynamic feedback loops to stabilize hive temp (34.8°C) within 3 seconds compared to 72s under legacy 3G/4G structures.", ACCENT_GOLD),
        ("Secure Origin Traceability", "Integrates blockchain supply chain ledgers. Cryptographically logs harvesting parameters, guaranteeing honey purity and location origin.", TEXT_LIGHT)
    ]

    for idx, (title, desc, clr) in enumerate(advs):
        left = Inches(0.6 + idx * 4.1)
        width = Inches(3.9)
        top = Inches(2.2)
        height = Inches(4.0)
        
        card = slide9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.fill.background()
        
        tf_c = card.text_frame
        tf_c.word_wrap = True
        tf_c.margin_left = Inches(0.2)
        tf_c.margin_right = Inches(0.2)
        tf_c.margin_top = Inches(0.2)
        
        p_t = tf_c.paragraphs[0]
        p_t.text = title
        p_t.font.name = "Arial"
        p_t.font.size = Pt(16)
        p_t.font.bold = True
        p_t.font.color.rgb = clr
        p_t.space_after = Pt(14)
        
        p_d = tf_c.add_paragraph()
        p_d.text = desc
        p_d.font.name = "Arial"
        p_d.font.size = Pt(13)
        p_d.font.color.rgb = TEXT_LIGHT
        p_d.line_spacing = 1.3

    # ==================== SLIDE 10: CONCLUSION & FUTURE SCOPE ====================
    slide10 = prs.slides.add_slide(blank_slide_layout)
    set_slide_background(slide10)
    add_header(slide10, "Conclusion & Future Scope")

    body10 = slide10.shapes.add_textbox(Inches(0.6), Inches(1.8), Inches(12.1), Inches(4.8))
    tf10 = body10.text_frame
    tf10.word_wrap = True

    points = [
        ("Conclusion", "The integration of 6G THz communication networks with Edge AI and physical sensor tags establishes a highly resilient precision agriculture network. It improves colony survival rates by 78.6% and optimizes daily honey yields.", ACCENT_GOLD),
        ("Future Swarm Swarms", "Integrate robotic swarm hives to carry out micro-interventions (adjusting cell heat or extracting mites) autonomously without human beekeeper presence.", TEXT_LIGHT),
        ("Future Drone Mapping", "Incorporate swarm thermal imaging drones to continuously map flower pollination ranges and map remote nesting colonies in wilderness apiaries.", ACCENT_CYAN)
    ]

    for title, desc, clr in points:
        p = tf10.add_paragraph()
        p.text = f"▪  {title}:  "
        p.font.name = "Arial"
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = clr
        
        run = p.add_run()
        run.text = desc
        run.font.name = "Arial"
        run.font.size = Pt(14.5)
        run.font.bold = False
        run.font.color.rgb = MUTED_SAGE if clr != TEXT_LIGHT else TEXT_LIGHT
        p.space_after = Pt(16)

    # Save presentation
    prs.save(output_path)
    print(f"Presentation saved successfully to: {output_path}")

if __name__ == "__main__":
    create_presentation("apiculture_6g_presentation.pptx")
