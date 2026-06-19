import sys
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_presentation_v2():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    blank_layout = prs.slide_layouts[6]
    
    # Off-white Color Palette
    bg_color = RGBColor(248, 250, 252)       # Slate 50 (Off-white)
    card_bg = RGBColor(255, 255, 255)        # Pure White
    text_main = RGBColor(15, 23, 42)          # Slate 900 (Dark Charcoal)
    text_sec = RGBColor(71, 85, 105)          # Slate 600 (Slate Grey)
    border_color = RGBColor(226, 232, 240)    # Slate 200 (Light border)
    
    # Charming Accents
    indigo = RGBColor(67, 97, 238)           # Charming Royal Indigo
    teal = RGBColor(6, 214, 160)             # Emerald Teal
    coral = RGBColor(239, 71, 111)           # Coral Red
    amber = RGBColor(245, 158, 11)           # Soft Amber/Gold
    blue = RGBColor(76, 201, 240)            # Sky Blue
    
    title_font = "Trebuchet MS"
    body_font = "Segoe UI"
    
    def apply_background(slide):
        # Full screen rectangle for background
        bg_shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5)
        )
        bg_shape.fill.solid()
        bg_shape.fill.fore_color.rgb = bg_color
        bg_shape.line.fill.background() # no border
        
        # Elegant indigo top highlight
        top_highlight = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.12)
        )
        top_highlight.fill.solid()
        top_highlight.fill.fore_color.rgb = indigo
        top_highlight.line.fill.background()
        
    def add_slide_header(slide, title_text, category_text="IEEE WSN RESEARCH PROJECT"):
        apply_background(slide)
        
        # Category Tag
        cat_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12.0), Inches(0.3))
        cat_tf = cat_box.text_frame
        cat_tf.word_wrap = True
        p_cat = cat_tf.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.name = title_font
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = indigo
        
        # Slide Title
        title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.6), Inches(12.0), Inches(0.8))
        title_tf = title_box.text_frame
        title_tf.word_wrap = True
        p_title = title_tf.paragraphs[0]
        p_title.text = title_text
        p_title.font.name = title_font
        p_title.font.size = Pt(28)
        p_title.font.bold = True
        p_title.font.color.rgb = text_main

    # ==========================================
    # SLIDE 1: TITLE SLIDE
    # ==========================================
    slide1 = prs.slides.add_slide(blank_layout)
    apply_background(slide1)
    
    # Left decorative bar
    left_bar = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.4), Inches(7.5))
    left_bar.fill.solid()
    left_bar.fill.fore_color.rgb = indigo
    left_bar.line.fill.background()
    
    # Main content container
    title_box = slide1.shapes.add_textbox(Inches(1.2), Inches(1.8), Inches(11.0), Inches(3.2))
    tf = title_box.text_frame
    tf.word_wrap = True
    
    p0 = tf.paragraphs[0]
    p0.text = "FINAL YEAR RESEARCH PROJECT PRESENTATION"
    p0.font.name = title_font
    p0.font.size = Pt(12)
    p0.font.bold = True
    p0.font.color.rgb = indigo
    p0.space_after = Pt(12)
    
    p1 = tf.add_paragraph()
    p1.text = "AI-Based Smart Routing in Vehicular Ad Hoc Networks\n(VANETs) for Emergency Vehicles"
    p1.font.name = title_font
    p1.font.size = Pt(36)
    p1.font.bold = True
    p1.font.color.rgb = text_main
    p1.space_after = Pt(14)
    
    p2 = tf.add_paragraph()
    p2.text = "An Intelligent V2X Framework combining Deep Reinforcement Learning, Proactive Congestion Forecasting, and Dynamic Traffic Signal Preemption."
    p2.font.name = body_font
    p2.font.size = Pt(15)
    p2.font.color.rgb = text_sec
    
    # Presenter Info Card (Bottom)
    info_card = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(5.2), Inches(11.0), Inches(1.5))
    info_card.fill.solid()
    info_card.fill.fore_color.rgb = card_bg
    info_card.line.color.rgb = border_color
    
    info_tf = info_card.text_frame
    info_tf.word_wrap = True
    
    p_info = info_tf.paragraphs[0]
    p_info.text = "Prepared by: WSN FYP Team  |  Academic Target: IEEE WCNC / Transactions on ITS"
    p_info.font.name = body_font
    p_info.font.size = Pt(14)
    p_info.font.bold = True
    p_info.font.color.rgb = indigo
    p_info.space_after = Pt(4)
    
    p_info2 = info_tf.add_paragraph()
    p_info2.text = "Department of Computer Science & Engineering"
    p_info2.font.name = body_font
    p_info2.font.size = Pt(12)
    p_info2.font.color.rgb = text_sec
    
    # Visual Network Nodes at bottom right
    node_colors = [indigo, teal, coral, amber]
    for idx, color in enumerate(node_colors):
        dot = slide1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10.5 + idx * 0.4), Inches(5.8), Inches(0.25), Inches(0.25))
        dot.fill.solid()
        dot.fill.fore_color.rgb = color
        dot.line.fill.background()

    # ==========================================
    # SLIDE 2: THE CRITICAL PROBLEM (With Visual Diagram)
    # ==========================================
    slide2 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide2, "The Core Challenge: Seconds Save Lives")
    
    # Left Box
    left_box = slide2.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(6.0), Inches(5.2))
    left_tf = left_box.text_frame
    left_tf.word_wrap = True
    
    p = left_tf.paragraphs[0]
    p.text = "Why Standard Routing Fails Emergency Vehicles:"
    p.font.name = title_font
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = indigo
    p.space_after = Pt(12)
    
    bullets = [
        ("Static commute algorithms", "Traditional navigation (GPS, standard Dijkstra) computes routes once based on static distance, ignoring real-time bottlenecks and crash blockages."),
        ("The red light penalty", "Emergency vehicles lose critical time waiting at standard traffic cycles or squeezing past rows of gridlocked cars queued at red signals."),
        ("Blind spots & sudden incidents", "Dynamic accidents require manual redirection. Without V2X communication, the ambulance is trapped before it can detect the incident.")
    ]
    
    for title, desc in bullets:
        p_title = left_tf.add_paragraph()
        p_title.text = f"• {title}"
        p_title.font.name = body_font
        p_title.font.size = Pt(14)
        p_title.font.bold = True
        p_title.font.color.rgb = text_main
        p_title.space_after = Pt(2)
        
        p_desc = left_tf.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = body_font
        p_desc.font.size = Pt(12)
        p_desc.font.color.rgb = text_sec
        p_desc.level = 1
        p_desc.space_after = Pt(10)
        
    # Right Box: Dynamic Road Bypass Visual Diagram
    diagram_card = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(1.8), Inches(5.5), Inches(4.5))
    diagram_card.fill.solid()
    diagram_card.fill.fore_color.rgb = card_bg
    diagram_card.line.color.rgb = border_color
    
    d_tf = diagram_card.text_frame
    d_tf.word_wrap = True
    p_dt = d_tf.paragraphs[0]
    p_dt.text = "VISUAL COMPARISON: ROUTING SCHEMES"
    p_dt.font.name = title_font
    p_dt.font.size = Pt(14)
    p_dt.font.bold = True
    p_dt.font.color.rgb = text_sec
    p_dt.space_after = Pt(16)
    
    # Draw Road representation (Horizontal box)
    road = slide2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.6), Inches(3.2), Inches(4.7), Inches(0.8))
    road.fill.solid()
    road.fill.fore_color.rgb = RGBColor(71, 85, 105) # slate-600
    road.line.fill.background()
    
    # Draw dashed road line
    road_line = slide2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.6), Inches(3.58), Inches(4.7), Inches(0.04))
    road_line.fill.solid()
    road_line.fill.fore_color.rgb = RGBColor(255, 255, 255)
    road_line.line.fill.background()
    
    # Draw accident block (Diamond shape) in middle of road
    accident = slide2.shapes.add_shape(MSO_SHAPE.DIAMOND, Inches(9.8), Inches(3.25), Inches(0.7), Inches(0.7))
    accident.fill.solid()
    accident.fill.fore_color.rgb = coral
    accident.line.color.rgb = RGBColor(255, 255, 255)
    
    acc_label = slide2.shapes.add_textbox(Inches(9.0), Inches(2.7), Inches(2.3), Inches(0.5))
    acc_label.text_frame.word_wrap = True
    p_acc = acc_label.text_frame.paragraphs[0]
    p_acc.text = "CRASH BLOCKAGE"
    p_acc.font.name = title_font
    p_acc.font.size = Pt(11)
    p_acc.font.bold = True
    p_acc.font.color.rgb = coral
    
    # Draw Traditional path arrow (Direct crash path)
    arrow_trad = slide2.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(7.8), Inches(3.45), Inches(1.8), Inches(0.3))
    arrow_trad.fill.solid()
    arrow_trad.fill.fore_color.rgb = coral
    arrow_trad.line.fill.background()
    
    # Label Traditional Path
    trad_label = slide2.shapes.add_textbox(Inches(7.6), Inches(3.85), Inches(2.2), Inches(0.4))
    p_trad = trad_label.text_frame.paragraphs[0]
    p_trad.text = "Traditional Route (Blocked)"
    p_trad.font.name = body_font
    p_trad.font.size = Pt(10)
    p_trad.font.color.rgb = coral
    p_trad.font.bold = True
    
    # Draw Dynamic Bypass arrow (Routing around road)
    arrow_bypass = slide2.shapes.add_shape(MSO_SHAPE.UP_ARROW_CALLOUT, Inches(8.2), Inches(4.5), Inches(3.5), Inches(1.3))
    arrow_bypass.fill.solid()
    arrow_bypass.fill.fore_color.rgb = teal
    arrow_bypass.line.fill.background()
    
    p_bp = arrow_bypass.text_frame.paragraphs[0]
    p_bp.text = "PROPOSED DYNAMIC DERAIL"
    p_bp.font.name = title_font
    p_bp.font.size = Pt(11)
    p_bp.font.bold = True
    p_bp.font.color.rgb = RGBColor(255, 255, 255)
    p_bp.alignment = PP_ALIGN.CENTER

    # ==========================================
    # SLIDE 3: WHAT IS A VANET? (Visual Network Diagram)
    # ==========================================
    slide3 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide3, "What is a VANET? (V2X Communication)")
    
    # Left Column
    left_box3 = slide3.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(6.0), Inches(5.2))
    left_tf3 = left_box3.text_frame
    left_tf3.word_wrap = True
    
    p_lt3 = left_tf3.paragraphs[0]
    p_lt3.text = "Smart Cities talking in Real-Time:"
    p_lt3.font.name = title_font
    p_lt3.font.size = Pt(18)
    p_lt3.font.bold = True
    p_lt3.font.color.rgb = indigo
    p_lt3.space_after = Pt(12)
    
    bullets3 = [
        ("V2V: Vehicle-to-Vehicle", "Cars transmit packets directly to adjacent cars (up to 150m range) to notify about speed, braking, and traffic density."),
        ("V2I: Vehicle-to-Infrastructure", "Vehicles transmit to fixed Roadside Units (RSUs) and intelligent traffic lights to request priority green phases."),
        ("Dedicated Short-Range Communication (DSRC)", "Runs on standard IEEE 802.11p protocols at 5.9 GHz. Built specifically for high-speed dynamic mobile nodes.")
    ]
    
    for title, desc in bullets3:
        p_t = left_tf3.add_paragraph()
        p_t.text = f"• {title}"
        p_t.font.name = body_font
        p_t.font.size = Pt(14)
        p_t.font.bold = True
        p_t.font.color.rgb = text_main
        p_t.space_after = Pt(2)
        
        p_d = left_tf3.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = text_sec
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    # Right Column: Visual Communication Network
    diagram_card3 = slide3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(1.8), Inches(5.5), Inches(4.5))
    diagram_card3.fill.solid()
    diagram_card3.fill.fore_color.rgb = card_bg
    diagram_card3.line.color.rgb = border_color
    
    # Draw RSU (Square)
    rsu_shape = slide3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.5), Inches(2.2), Inches(1.0), Inches(1.0))
    rsu_shape.fill.solid()
    rsu_shape.fill.fore_color.rgb = teal
    rsu_shape.line.fill.background()
    rsu_tf = rsu_shape.text_frame
    rsu_tf.word_wrap = True
    p_rsu = rsu_tf.paragraphs[0]
    p_rsu.text = "RSU\n(Gate)"
    p_rsu.font.name = title_font
    p_rsu.font.size = Pt(11)
    p_rsu.font.bold = True
    p_rsu.font.color.rgb = card_bg
    p_rsu.alignment = PP_ALIGN.CENTER
    
    # Draw Ambulance (OVAL circle in Coral)
    amb_shape = slide3.shapes.add_shape(MSO_SHAPE.OVAL, Inches(7.8), Inches(4.2), Inches(1.2), Inches(1.2))
    amb_shape.fill.solid()
    amb_shape.fill.fore_color.rgb = coral
    amb_shape.line.fill.background()
    amb_tf = amb_shape.text_frame
    amb_tf.word_wrap = True
    p_amb = amb_tf.paragraphs[0]
    p_amb.text = "Ambulance"
    p_amb.font.name = title_font
    p_amb.font.size = Pt(11)
    p_amb.font.bold = True
    p_amb.font.color.rgb = card_bg
    p_amb.alignment = PP_ALIGN.CENTER
    
    # Draw Background Car (OVAL circle in Indigo)
    car_shape = slide3.shapes.add_shape(MSO_SHAPE.OVAL, Inches(11.0), Inches(4.2), Inches(1.2), Inches(1.2))
    car_shape.fill.solid()
    car_shape.fill.fore_color.rgb = indigo
    car_shape.line.fill.background()
    car_tf = car_shape.text_frame
    car_tf.word_wrap = True
    p_car = car_tf.paragraphs[0]
    p_car.text = "Car\nNode"
    p_car.font.name = title_font
    p_car.font.size = Pt(11)
    p_car.font.bold = True
    p_car.font.color.rgb = card_bg
    p_car.alignment = PP_ALIGN.CENTER
    
    # V2V Wireless Connector Line (Dashed)
    v2v_line = slide3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.0), Inches(4.75), Inches(2.0), Inches(0.04))
    v2v_line.fill.solid()
    v2v_line.fill.fore_color.rgb = amber
    v2v_line.line.fill.background()
    
    v2v_label = slide3.shapes.add_textbox(Inches(9.2), Inches(4.85), Inches(1.6), Inches(0.4))
    p_v2v = v2v_label.text_frame.paragraphs[0]
    p_v2v.text = "V2V Link (5.9GHz)"
    p_v2v.font.name = body_font
    p_v2v.font.size = Pt(10)
    p_v2v.font.color.rgb = amber
    p_v2v.font.bold = True
    p_v2v.alignment = PP_ALIGN.CENTER
    
    # V2I Wireless Connector (Ambulance to RSU)
    v2i_line1 = slide3.shapes.add_shape(MSO_SHAPE.UP_ARROW, Inches(8.6), Inches(3.2), Inches(0.8), Inches(1.0))
    v2i_line1.fill.solid()
    v2i_line1.fill.fore_color.rgb = blue
    v2i_line1.line.fill.background()
    
    v2i_label = slide3.shapes.add_textbox(Inches(7.3), Inches(2.8), Inches(1.8), Inches(0.4))
    p_v2i = v2i_label.text_frame.paragraphs[0]
    p_v2i.text = "V2I (Signal override)"
    p_v2i.font.name = body_font
    p_v2i.font.size = Pt(10)
    p_v2i.font.color.rgb = blue
    p_v2i.font.bold = True
    p_v2i.alignment = PP_ALIGN.CENTER

    # ==========================================
    # SLIDE 4: CORE TECHNOLOGY STACK (Attractive Card grid)
    # ==========================================
    slide4 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide4, "System Architecture & Technologies")
    
    techs = [
        ("FASTAPI BACKEND", "Python high-performance asynchronous server coordinating simulation loops and WebSockets.", indigo),
        ("REACT + CANVAS UI", "Futuristic off-white dashboard drawing coordinates, wireless packet links, and signals via HTML5 Canvas.", blue),
        ("PYTORCH RL AGENT", "Deep Q-Network (DQN) artificial intelligence modeling states, actions, and experience rewards.", coral),
        ("SCIKIT-LEARN MODEL", "ML module predicting lane traffic density 5 minutes in advance using Random Forest models.", amber)
    ]
    
    # 4 Cards side by side
    card_width = Inches(2.8)
    card_height = Inches(4.5)
    gap = Inches(0.3)
    start_left = Inches(0.6)
    
    for i, (name, desc, color) in enumerate(techs):
        left = start_left + i * (card_width + gap)
        card = slide4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(1.8), card_width, card_height)
        card.fill.solid()
        card.fill.fore_color.rgb = card_bg
        card.line.color.rgb = color
        card.line.width = Pt(2)
        
        # Add visual colored header block inside card
        header_block = slide4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left + Inches(0.2), Inches(2.0), card_width - Inches(0.4), Inches(0.5))
        header_block.fill.solid()
        header_block.fill.fore_color.rgb = color
        header_block.line.fill.background()
        
        hb_tf = header_block.text_frame
        hb_tf.word_wrap = True
        p_name = hb_tf.paragraphs[0]
        p_name.text = name
        p_name.font.name = title_font
        p_name.font.size = Pt(11)
        p_name.font.bold = True
        p_name.font.color.rgb = card_bg
        p_name.alignment = PP_ALIGN.CENTER
        
        tf = card.text_frame
        tf.word_wrap = True
        
        # Spacer
        p_space = tf.paragraphs[0]
        p_space.text = "\n\n\n"
        
        p_desc = tf.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = body_font
        p_desc.font.size = Pt(13)
        p_desc.font.color.rgb = text_sec
        p_desc.alignment = PP_ALIGN.CENTER

    # ==========================================
    # SLIDE 5: SIMULATION PHYSICS (Attractive Side-by-Side Cards)
    # ==========================================
    slide5 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide5, "The Simulator Physics (Math Made Simple)")
    
    card_width5 = Inches(5.8)
    card_height5 = Inches(4.5)
    
    # Left Card (Traffic)
    card_l5 = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.8), card_width5, card_height5)
    card_l5.fill.solid()
    card_l5.fill.fore_color.rgb = card_bg
    card_l5.line.color.rgb = border_color
    
    left_tf5 = card_l5.text_frame
    left_tf5.word_wrap = True
    
    p_lt5 = left_tf5.paragraphs[0]
    p_lt5.text = "🚗 1. Traffic Speed Modeling"
    p_lt5.font.name = title_font
    p_lt5.font.size = Pt(18)
    p_lt5.font.bold = True
    p_lt5.font.color.rgb = indigo
    p_lt5.space_after = Pt(10)
    
    p_ld5 = left_tf5.add_paragraph()
    p_ld5.text = "We use the Greenshields Macroscopic Flow model to simulate how vehicles naturally interact. Speed decreases linearly with traffic density:\n\n• Empty Road = Drive at speed limit.\n• Full Road = Cars crawl at minimum speed (0.5 m/s).\n• Emergency vehicles ignore limits and drive 50% faster."
    p_ld5.font.name = body_font
    p_ld5.font.size = Pt(13)
    p_ld5.font.color.rgb = text_sec
    p_ld5.space_after = Pt(14)
    
    p_lf5 = left_tf5.add_paragraph()
    p_lf5.text = "v_e(N_e) = max(v_min, v_limit * (1.0 - density))"
    p_lf5.font.name = "Consolas"
    p_lf5.font.size = Pt(12)
    p_lf5.font.bold = True
    p_lf5.font.color.rgb = indigo
    
    # Draw horizontal speed slider visualization
    slider_bg = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(5.2), Inches(5.0), Inches(0.15))
    slider_bg.fill.solid()
    slider_bg.fill.fore_color.rgb = border_color
    slider_bg.line.fill.background()
    
    slider_fill = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(5.2), Inches(3.5), Inches(0.15))
    slider_fill.fill.solid()
    slider_fill.fill.fore_color.rgb = amber
    slider_fill.line.fill.background()
    
    slider_thumb = slide5.shapes.add_shape(MSO_SHAPE.OVAL, Inches(4.35), Inches(5.1), Inches(0.35), Inches(0.35))
    slider_thumb.fill.solid()
    slider_thumb.fill.fore_color.rgb = amber
    slider_thumb.line.color.rgb = card_bg
    
    slider_label = slide5.shapes.add_textbox(Inches(1.0), Inches(5.5), Inches(5.0), Inches(0.4))
    p_sl = slider_label.text_frame.paragraphs[0]
    p_sl.text = "Traffic density: 70% | Speed dropped to 30% limit"
    p_sl.font.name = body_font
    p_sl.font.size = Pt(10)
    p_sl.font.color.rgb = text_sec
    p_sl.font.bold = True
    
    # Right Card (Wireless)
    card_r5 = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.8), card_width5, card_height5)
    card_r5.fill.solid()
    card_r5.fill.fore_color.rgb = card_bg
    card_r5.line.color.rgb = border_color
    
    right_tf5 = card_r5.text_frame
    right_tf5.word_wrap = True
    
    p_rt5 = right_tf5.paragraphs[0]
    p_rt5.text = "📡 2. Wireless V2X Modeling"
    p_rt5.font.name = title_font
    p_rt5.font.size = Pt(18)
    p_rt5.font.bold = True
    p_rt5.font.color.rgb = coral
    p_rt5.space_after = Pt(10)
    
    p_rd5 = right_tf5.add_paragraph()
    p_rd5.text = "We model standard 802.11p radio constraints:\n\n• Log-Distance Path Loss: Signal drops exponentially as vehicles pull apart.\n• Packet Delivery Ratio (PDR): Local network congestion degrades links.\n• Propagation delay matches the speed of light."
    p_rd5.font.name = body_font
    p_rd5.font.size = Pt(13)
    p_rd5.font.color.rgb = text_sec
    p_rd5.space_after = Pt(14)
    
    p_rf5 = right_tf5.add_paragraph()
    p_rf5.text = "PDR = max(0, 1 - (dist / Range)^2.2 - 0.25 * density)"
    p_rf5.font.name = "Consolas"
    p_rf5.font.size = Pt(12)
    p_rf5.font.bold = True
    p_rf5.font.color.rgb = coral
    
    # Draw dynamic broadcast rings visual
    center_x, center_y = Inches(9.7), Inches(5.3)
    for idx in range(3):
        radius = Inches(0.3 + idx * 0.3)
        circle = slide5.shapes.add_shape(MSO_SHAPE.OVAL, center_x - radius/2, center_y - radius/2, radius, radius)
        circle.fill.background()
        circle.line.color.rgb = blue
        circle.line.width = Pt(1.5)
        
    dot5 = slide5.shapes.add_shape(MSO_SHAPE.OVAL, center_x - Inches(0.1), center_y - Inches(0.1), Inches(0.2), Inches(0.2))
    dot5.fill.solid()
    dot5.fill.fore_color.rgb = blue
    dot5.line.fill.background()

    # ==========================================
    # SLIDE 6: TRAFFIC SIGNAL PREEMPTION (Timeline / Process flowchart)
    # ==========================================
    slide6 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide6, "Siren Override: Priority Traffic Signal Preemption")
    
    # 3 horizontal process blocks
    process_steps = [
        ("Ambulance Approaching", "Vehicle runs route, constantly checking distances to upcoming intersections.", coral),
        ("120m Threshold Crossed", "System triggers preemption request automatically, overriding local cycle timers.", indigo),
        ("Traffic Light Green Lock", "Locks phase green for the incoming lane, forcing competing lanes red. Released after crossing.", teal)
    ]
    
    block_width = Inches(3.6)
    block_height = Inches(4.5)
    gap_p = Inches(0.5)
    start_left_p = Inches(0.6)
    
    for idx, (title, desc, color) in enumerate(process_steps):
        left = start_left_p + idx * (block_width + gap_p)
        card = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(1.8), block_width, block_height)
        card.fill.solid()
        card.fill.fore_color.rgb = card_bg
        card.line.color.rgb = border_color
        
        # Title bubble
        bubble = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left + Inches(0.2), Inches(2.1), block_width - Inches(0.4), Inches(0.7))
        bubble.fill.solid()
        bubble.fill.fore_color.rgb = color
        bubble.line.fill.background()
        
        b_tf = bubble.text_frame
        b_tf.word_wrap = True
        p_bt = b_tf.paragraphs[0]
        p_bt.text = f"STEP {idx+1}\n{title}"
        p_bt.font.name = title_font
        p_bt.font.size = Pt(12)
        p_bt.font.bold = True
        p_bt.font.color.rgb = card_bg
        p_bt.alignment = PP_ALIGN.CENTER
        
        tf = card.text_frame
        tf.word_wrap = True
        # Spacer
        p_space = tf.paragraphs[0]
        p_space.text = "\n\n\n\n"
        
        p_desc = tf.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = body_font
        p_desc.font.size = Pt(13)
        p_desc.font.color.rgb = text_sec
        p_desc.alignment = PP_ALIGN.CENTER
        
        # Connector arrows between blocks
        if idx < 2:
            arrow = slide6.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW, 
                left + block_width + Inches(0.1), 
                Inches(3.8), 
                Inches(0.3), 
                Inches(0.3)
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = indigo
            arrow.line.fill.background()

    # ==========================================
    # SLIDE 7: HYBRID DQN-A* ROUTING (Brain comparison visual)
    # ==========================================
    slide7 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide7, "The Routing Brain: Hybrid DQN-A* Algorithm")
    
    # Left Column
    left_box7 = slide7.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(6.0), Inches(5.0))
    left_tf7 = left_box7.text_frame
    left_tf7.word_wrap = True
    
    p_lt7 = left_tf7.paragraphs[0]
    p_lt7.text = "Merging AI with Classic Mathematics:"
    p_lt7.font.name = title_font
    p_lt7.font.size = Pt(18)
    p_lt7.font.bold = True
    p_lt7.font.color.rgb = indigo
    p_lt7.space_after = Pt(12)
    
    bullets7 = [
        ("Global A* Pathfinder", "Calculates mathematically optimal, loop-free global paths using heuristics. Restricts the search space to keep the route safe."),
        ("DQN Experience Shaping", "Deep Q-Network evaluates local grid segments based on historical rewards (speed, delays, crashes) and outputs a dynamic penalty."),
        ("Combined Dynamic Cost Function", "Instead of static distance, each edge cost dynamically scales: length * (congestion + accidents) + DQN learned penalty.")
    ]
    
    for title, desc in bullets7:
        p_t = left_tf7.add_paragraph()
        p_t.text = f"• {title}"
        p_t.font.name = body_font
        p_t.font.size = Pt(14)
        p_t.font.bold = True
        p_t.font.color.rgb = text_main
        p_t.space_after = Pt(2)
        
        p_d = left_tf7.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = text_sec
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    # Right Column: Visual Combination card
    card7 = slide7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(1.8), Inches(5.5), Inches(4.5))
    card7.fill.solid()
    card7.fill.fore_color.rgb = card_bg
    card7.line.color.rgb = border_color
    
    c7_tf = card7.text_frame
    c7_tf.word_wrap = True
    p_c7t = c7_tf.paragraphs[0]
    p_c7t.text = "THE HYBRID COMBINATION"
    p_c7t.font.name = title_font
    p_c7t.font.size = Pt(14)
    p_c7t.font.bold = True
    p_c7t.font.color.rgb = text_sec
    p_c7t.space_after = Pt(16)
    
    # Draw block diagram representing combination
    # A* block
    a_block = slide7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.6), Inches(2.5), Inches(2.0), Inches(0.8))
    a_block.fill.solid()
    a_block.fill.fore_color.rgb = indigo
    a_block.line.fill.background()
    ap_tf = a_block.text_frame
    ap_tf.word_wrap = True
    p_ap = ap_tf.paragraphs[0]
    p_ap.text = "A* Algorithm\n(Global Heuristics)"
    p_ap.font.name = title_font
    p_ap.font.size = Pt(11)
    p_ap.font.bold = True
    p_ap.font.color.rgb = card_bg
    p_ap.alignment = PP_ALIGN.CENTER
    
    # DQN block
    dqn_block = slide7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.2), Inches(2.5), Inches(2.0), Inches(0.8))
    dqn_block.fill.solid()
    dqn_block.fill.fore_color.rgb = coral
    dqn_block.line.fill.background()
    dp_tf = dqn_block.text_frame
    dp_tf.word_wrap = True
    p_dp = dp_tf.paragraphs[0]
    p_dp.text = "DQN Model\n(Local Experience)"
    p_dp.font.name = title_font
    p_dp.font.size = Pt(11)
    p_dp.font.bold = True
    p_dp.font.color.rgb = card_bg
    p_dp.alignment = PP_ALIGN.CENTER
    
    # Plus icon
    plus_label = slide7.shapes.add_textbox(Inches(9.65), Inches(2.6), Inches(0.5), Inches(0.5))
    p_plus = plus_label.text_frame.paragraphs[0]
    p_plus.text = "+"
    p_plus.font.name = title_font
    p_plus.font.size = Pt(24)
    p_plus.font.bold = True
    p_plus.font.color.rgb = text_main
    p_plus.alignment = PP_ALIGN.CENTER
    
    # Down Arrow
    down_arrow = slide7.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(9.55), Inches(3.5), Inches(0.4), Inches(0.5))
    down_arrow.fill.solid()
    down_arrow.fill.fore_color.rgb = indigo
    down_arrow.line.fill.background()
    
    # Hybrid block
    hybrid_block = slide7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.2), Inches(4.2), Inches(3.5), Inches(1.0))
    hybrid_block.fill.solid()
    hybrid_block.fill.fore_color.rgb = teal
    hybrid_block.line.fill.background()
    hp_tf = hybrid_block.text_frame
    hp_tf.word_wrap = True
    p_hp = hp_tf.paragraphs[0]
    p_hp.text = "HYBRID DQN-A* ENGINE\n(Dynamic cost routing around congested links)"
    p_hp.font.name = title_font
    p_hp.font.size = Pt(12)
    p_hp.font.bold = True
    p_hp.font.color.rgb = card_bg
    p_hp.alignment = PP_ALIGN.CENTER

    # ==========================================
    # SLIDE 8: PROACTIVE CONGESTION FORECASTER
    # ==========================================
    slide8 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide8, "Traffic Forecasting: Predicting Congestion 5 Mins Ahead")
    
    left_box8 = slide8.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(6.0), Inches(5.0))
    left_tf8 = left_box8.text_frame
    left_tf8.word_wrap = True
    
    p_lt8 = left_tf8.paragraphs[0]
    p_lt8.text = "The Traffic Crystal Ball:"
    p_lt8.font.name = title_font
    p_lt8.font.size = Pt(18)
    p_lt8.font.bold = True
    p_lt8.font.color.rgb = indigo
    p_lt8.space_after = Pt(12)
    
    bullets8 = [
        ("Real-time ML Model", "Uses a Random Forest / Ridge Regression model trained on-the-fly during the simulation."),
        ("Multi-Factor Data Gathers", "Takes inputs: current density, flow speed, crash state, downstream queue density, and cyclic time-of-day."),
        ("Proactive Rerouting", "Instead of reacting when it hits traffic, the router dynamically steers the ambulance away from routes predicted to bottle up soon.")
    ]
    
    for title, desc in bullets8:
        p_t = left_tf8.add_paragraph()
        p_t.text = f"• {title}"
        p_t.font.name = body_font
        p_t.font.size = Pt(14)
        p_t.font.bold = True
        p_t.font.color.rgb = text_main
        p_t.space_after = Pt(2)
        
        p_d = left_tf8.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = text_sec
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    # Right Column: Visual Timeline Card
    card8 = slide8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(1.8), Inches(5.5), Inches(4.5))
    card8.fill.solid()
    card8.fill.fore_color.rgb = card_bg
    card8.line.color.rgb = border_color
    
    c8_tf = card8.text_frame
    c8_tf.word_wrap = True
    p_c8t = c8_tf.paragraphs[0]
    p_c8t.text = "PROACTIVE FORECASTING FLOW"
    p_c8t.font.name = title_font
    p_c8t.font.size = Pt(14)
    p_c8t.font.bold = True
    p_c8t.font.color.rgb = text_sec
    p_c8t.space_after = Pt(16)
    
    # Visual timeline steps
    steps = [
        ("Past Traffic Logs", "Historical databases", border_color, text_sec),
        ("Current Features", "Flow density, crash, time", indigo, card_bg),
        ("Predicted State (t+5m)", "Proactive course correction", teal, card_bg)
    ]
    
    step_width = Inches(4.5)
    step_height = Inches(0.8)
    
    for idx, (title, desc, color, t_color) in enumerate(steps):
        s_block = slide8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.7), Inches(2.6 + idx * 1.1), step_width, step_height)
        s_block.fill.solid()
        s_block.fill.fore_color.rgb = color
        s_block.line.fill.background()
        
        s_tf = s_block.text_frame
        s_tf.word_wrap = True
        p_s1 = s_tf.paragraphs[0]
        p_s1.text = title
        p_s1.font.name = title_font
        p_s1.font.size = Pt(11)
        p_s1.font.bold = True
        p_s1.font.color.rgb = t_color
        p_s1.space_after = Pt(2)
        
        p_s2 = s_tf.add_paragraph()
        p_s2.text = desc
        p_s2.font.name = body_font
        p_s2.font.size = Pt(9)
        p_s2.font.color.rgb = t_color
        
        if idx < 2:
            arrow = slide8.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(9.8), Inches(3.4 + idx * 1.1), Inches(0.2), Inches(0.25))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = indigo
            arrow.line.fill.background()

    # ==========================================
    # SLIDE 9: INTERACTIVE COMMAND CENTER (Mockup visual)
    # ==========================================
    slide9 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide9, "Interactive Command Center & Visual Interface")
    
    left_box9 = slide9.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(6.0), Inches(5.0))
    left_tf9 = left_box9.text_frame
    left_tf9.word_wrap = True
    
    p_lt9 = left_tf9.paragraphs[0]
    p_lt9.text = "Interactive Visualizer Features:"
    p_lt9.font.name = title_font
    p_lt9.font.size = Pt(18)
    p_lt9.font.bold = True
    p_lt9.font.color.rgb = indigo
    p_lt9.space_after = Pt(12)
    
    bullets9 = [
        ("Real-time Canvas Map Overlay", "Draws grid network, vehicles, traffic lights, and RSUs showing live signal status and flashing transmission rings."),
        ("Dynamic Link Indicators", "Visualizes real-time V2V (yellow) and V2I (green) packet broadcasts as glowing communication lines."),
        ("Dynamic Incident Injector", "Enables the user to select any two adjacent nodes and inject a lane crash blockage on the fly."),
        ("Scorecard Telemetry", "Provides continuous performance dashboards tracking delay time, travel time, fuel overhead, and wireless PDR.")
    ]
    
    for title, desc in bullets9:
        p_t = left_tf9.add_paragraph()
        p_t.text = f"• {title}"
        p_t.font.name = body_font
        p_t.font.size = Pt(14)
        p_t.font.bold = True
        p_t.font.color.rgb = text_main
        p_t.space_after = Pt(2)
        
        p_d = left_tf9.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = text_sec
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    # Right Column: Visual Dashboard Mockup
    mock_card = slide9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(1.8), Inches(5.5), Inches(4.5))
    mock_card.fill.solid()
    mock_card.fill.fore_color.rgb = card_bg
    mock_card.line.color.rgb = border_color
    
    m_tf = mock_card.text_frame
    m_tf.word_wrap = True
    p_mt = m_tf.paragraphs[0]
    p_mt.text = "DASHBOARD MOCKUP"
    p_mt.font.name = title_font
    p_mt.font.size = Pt(14)
    p_mt.font.bold = True
    p_mt.font.color.rgb = text_sec
    p_mt.space_after = Pt(12)
    
    # Draw main map container
    map_mock = slide9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.5), Inches(2.4), Inches(3.0), Inches(3.5))
    map_mock.fill.solid()
    map_mock.fill.fore_color.rgb = bg_color
    map_mock.line.color.rgb = border_color
    map_tf = map_mock.text_frame
    p_map = map_tf.paragraphs[0]
    p_map.text = "[ Real-Time Grid Canvas ]\nAmbulance movement vectors\nSignal preempt overlays\nAccident block representation"
    p_map.font.name = body_font
    p_map.font.size = Pt(10)
    p_map.font.color.rgb = text_sec
    p_map.alignment = PP_ALIGN.CENTER
    
    # Draw side metrics scorecards (3 stacked rectangles)
    for idx, (label, value, color) in enumerate([("Travel Time", "31.5s", indigo), ("Queue Delay", "3.8s", teal), ("PDR %", "94.2%", blue)]):
        metric_card = slide9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.7), Inches(2.4 + idx * 1.15), Inches(1.7), Inches(1.0))
        metric_card.fill.solid()
        metric_card.fill.fore_color.rgb = bg_color
        metric_card.line.color.rgb = color
        
        mc_tf = metric_card.text_frame
        p_mcl = mc_tf.paragraphs[0]
        p_mcl.text = label.upper()
        p_mcl.font.name = body_font
        p_mcl.font.size = Pt(9)
        p_mcl.font.color.rgb = text_sec
        p_mcl.font.bold = True
        p_mcl.alignment = PP_ALIGN.CENTER
        
        p_mcv = mc_tf.add_paragraph()
        p_mcv.text = value
        p_mcv.font.name = title_font
        p_mcv.font.size = Pt(18)
        p_mcv.font.bold = True
        p_mcv.font.color.rgb = color
        p_mcv.alignment = PP_ALIGN.CENTER

    # ==========================================
    # SLIDE 10: RESULTS TABLE (With charming green highlight)
    # ==========================================
    slide10 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide10, "Empirical Results & Comparative Evaluations")
    
    # Table layout
    rows = 4
    cols = 5
    left = Inches(0.6)
    top = Inches(2.0)
    width = Inches(12.133)
    height = Inches(3.5)
    
    table_shape = slide10.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    
    # Set column widths
    table.columns[0].width = Inches(3.0)
    table.columns[1].width = Inches(2.28)
    table.columns[2].width = Inches(2.28)
    table.columns[3].width = Inches(2.28)
    table.columns[4].width = Inches(2.28)
    
    # Write headers
    headers = ["Traffic Density", "Static Dijkstra", "Standard Dynamic A*", "Proposed DQN-A* Hybrid", "AI Improvement"]
    for c_idx, text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.text = text
        cell.fill.solid()
        cell.fill.fore_color.rgb = indigo
        p = cell.text_frame.paragraphs[0]
        p.font.name = title_font
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = card_bg
        p.alignment = PP_ALIGN.CENTER
        
    data = [
        ["Low (20 background cars)", "38.4s", "34.2s", "28.5s", "25.7% Faster"],
        ["Medium (45 background cars)", "48.2s", "39.5s", "31.5s", "34.6% Faster"],
        ["High (80 background cars)", "64.8s", "52.4s", "37.2s", "42.6% Faster"]
    ]
    
    for r_idx, row_data in enumerate(data):
        for c_idx, text in enumerate(row_data):
            cell = table.cell(r_idx + 1, c_idx)
            cell.text = text
            cell.fill.solid()
            # Highlight AI hybrid column with soft green/teal
            if c_idx == 3:
                cell.fill.fore_color.rgb = RGBColor(224, 251, 242) # very soft teal
            else:
                cell.fill.fore_color.rgb = card_bg
                
            p = cell.text_frame.paragraphs[0]
            p.font.name = body_font
            p.font.size = Pt(13)
            p.font.color.rgb = text_main if c_idx < 4 else teal
            if c_idx == 4 or c_idx == 3:
                p.font.bold = True
            p.alignment = PP_ALIGN.CENTER
            
    # Add comment textbox below
    comment_box = slide10.shapes.add_textbox(Inches(0.6), Inches(5.8), Inches(12.1), Inches(1.2))
    ctf = comment_box.text_frame
    ctf.word_wrap = True
    p_comm = ctf.paragraphs[0]
    p_comm.text = "📈 Key Scientific Takeaway: Under extreme gridlock (80 cars), the AI Hybrid DQN-A* Routing achieves a 42.6% response time decrease and avoids high network collision zones, boosting Packet Delivery Ratio (PDR) from 62.1% to 89.5%."
    p_comm.font.name = body_font
    p_comm.font.size = Pt(13)
    p_comm.font.bold = True
    p_comm.font.color.rgb = amber

    # ==========================================
    # SLIDE 11: CONCLUSION & FUTURE DIRECTIONS (Charming Double Card layout)
    # ==========================================
    slide11 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide11, "Conclusion & Future Scope")
    
    # Left Card (Conclusion)
    card_l11 = slide11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.8), Inches(5.8), Inches(5.0))
    card_l11.fill.solid()
    card_l11.fill.fore_color.rgb = card_bg
    card_l11.line.color.rgb = border_color
    
    left_tf11 = card_l11.text_frame
    left_tf11.word_wrap = True
    
    p_lt11 = left_tf11.paragraphs[0]
    p_lt11.text = "🏆 Project Summary:"
    p_lt11.font.name = title_font
    p_lt11.font.size = Pt(18)
    p_lt11.font.bold = True
    p_lt11.font.color.rgb = indigo
    p_lt11.space_after = Pt(12)
    
    bullets11 = [
        ("Publication-Ready Manuscript", "Completed full IEEE formatted paper detailing math models, simulations, and comparison metrics."),
        ("Microscopic Physics Simulator", "Successfully engineered traffic physics, signal preemptions, and wireless network channels."),
        ("DQN Edge Intelligence", "Formulated routing agent that learns local grid dynamics and shapes global paths dynamically.")
    ]
    
    for title, desc in bullets11:
        p_t = left_tf11.add_paragraph()
        p_t.text = f"• {title}"
        p_t.font.name = body_font
        p_t.font.size = Pt(14)
        p_t.font.bold = True
        p_t.font.color.rgb = text_main
        p_t.space_after = Pt(2)
        
        p_d = left_tf11.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = text_sec
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    # Right Card (Future scope)
    card_r11 = slide11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.8), Inches(5.8), Inches(5.0))
    card_r11.fill.solid()
    card_r11.fill.fore_color.rgb = card_bg
    card_r11.line.color.rgb = border_color
    
    right_tf11 = card_r11.text_frame
    right_tf11.word_wrap = True
    
    p_rt11 = right_tf11.paragraphs[0]
    p_rt11.text = "🔮 Future Research Directions:"
    p_rt11.font.name = title_font
    p_rt11.font.size = Pt(18)
    p_rt11.font.bold = True
    p_rt11.font.color.rgb = coral
    p_rt11.space_after = Pt(12)
    
    f_bullets = [
        ("Federated Edge Learning", "Enabling edge RSUs to collaborate and aggregate DQN weights asynchronously without sharing private telemetry."),
        ("Hardware-in-the-Loop (HIL) Tests", "Deploying the V2X transceiver logic onto physical embedded microcontrollers to capture realistic hardware delays."),
        ("Multi-Emergency Agent Coordination", "Coordinating paths for multiple emergency vehicles simultaneously to prevent gridlocking each other.")
    ]
    
    for title, desc in f_bullets:
        p_t = right_tf11.add_paragraph()
        p_t.text = f"• {title}"
        p_t.font.name = body_font
        p_t.font.size = Pt(14)
        p_t.font.bold = True
        p_t.font.color.rgb = text_main
        p_t.space_after = Pt(2)
        
        p_d = right_tf11.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = text_sec
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    output_path = r"c:\Users\WAZIR AMMAR HAIDER\Desktop\8Th Semester\WSN\Project\AI_VANET_Smart_Routing_Presentation_v2.pptx"
    prs.save(output_path)
    print(f"Presentation saved successfully to: {output_path}")

if __name__ == "__main__":
    create_presentation_v2()
