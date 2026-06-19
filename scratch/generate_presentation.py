import sys
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_presentation():
    prs = Presentation()
    
    # Set slide dimensions to widescreen 16:9
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # Use blank slide layout (index 6)
    blank_layout = prs.slide_layouts[6]
    
    # Common colors
    dark_bg = RGBColor(9, 9, 11)        # #09090B
    card_bg = RGBColor(24, 24, 27)      # #18181B
    white = RGBColor(255, 255, 255)
    light_grey = RGBColor(212, 212, 216) # #D4D4D8
    dark_grey = RGBColor(113, 113, 122)  # #71717A
    cyan = RGBColor(0, 255, 204)        # #00FFCC
    blue = RGBColor(0, 210, 255)        # #00D2FF
    red = RGBColor(255, 51, 102)        # #FF3366
    amber = RGBColor(245, 158, 11)      # #F59E0B
    
    # Common fonts
    title_font = "Trebuchet MS"
    body_font = "Segoe UI"
    
    def apply_dark_background(slide):
        # Draw a full screen rectangle to serve as dark background
        bg_shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5)
        )
        bg_shape.fill.solid()
        bg_shape.fill.fore_color.rgb = dark_bg
        bg_shape.line.color.rgb = dark_bg  # no border
        
        # Add subtle cyber top border line (cyan gradient effect)
        top_line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.1)
        )
        top_line.fill.solid()
        top_line.fill.fore_color.rgb = cyan
        top_line.line.color.rgb = cyan
        
    def add_slide_header(slide, title_text, category_text="IEEE WSN RESEARCH PROJECT"):
        apply_dark_background(slide)
        
        # Category Tag
        cat_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12.0), Inches(0.3))
        cat_tf = cat_box.text_frame
        cat_tf.word_wrap = True
        p_cat = cat_tf.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.name = title_font
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = cyan
        
        # Slide Title
        title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.6), Inches(12.0), Inches(0.8))
        title_tf = title_box.text_frame
        title_tf.word_wrap = True
        p_title = title_tf.paragraphs[0]
        p_title.text = title_text
        p_title.font.name = title_font
        p_title.font.size = Pt(28)
        p_title.font.bold = True
        p_title.font.color.rgb = white

    # ==========================================
    # SLIDE 1: TITLE SLIDE
    # ==========================================
    slide1 = prs.slides.add_slide(blank_layout)
    apply_dark_background(slide1)
    
    # Main Box
    title_box = slide1.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.3), Inches(3.0))
    tf = title_box.text_frame
    tf.word_wrap = True
    
    # Sub-category/Header
    p0 = tf.paragraphs[0]
    p0.text = "FINAL YEAR RESEARCH PROJECT PRESENTATION"
    p0.font.name = title_font
    p0.font.size = Pt(12)
    p0.font.bold = True
    p0.font.color.rgb = cyan
    p0.space_after = Pt(12)
    
    # Project Title
    p1 = tf.add_paragraph()
    p1.text = "AI-Based Smart Routing in Vehicular Ad Hoc Networks\n(VANETs) for Emergency Vehicles"
    p1.font.name = title_font
    p1.font.size = Pt(38)
    p1.font.bold = True
    p1.font.color.rgb = white
    p1.space_after = Pt(14)
    
    # Description
    p2 = tf.add_paragraph()
    p2.text = "An Intelligent V2X Framework combining Deep Reinforcement Learning, Proactive Congestion Forecasting, and Dynamic Traffic Signal Preemption."
    p2.font.name = body_font
    p2.font.size = Pt(16)
    p2.font.color.rgb = light_grey
    
    # Presenter Info Box (bottom left)
    info_box = slide1.shapes.add_textbox(Inches(1.0), Inches(5.2), Inches(6.0), Inches(1.5))
    info_tf = info_box.text_frame
    
    p3 = info_tf.paragraphs[0]
    p3.text = "Prepared by: WSN FYP Team"
    p3.font.name = body_font
    p3.font.size = Pt(13)
    p3.font.bold = True
    p3.font.color.rgb = blue
    
    p4 = info_tf.add_paragraph()
    p4.text = "Academic Target: IEEE WCNC / Transactions on ITS"
    p4.font.name = body_font
    p4.font.size = Pt(12)
    p4.font.color.rgb = dark_grey
    
    # Decorative line at bottom
    line_shape = slide1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(1.0), Inches(5.0), Inches(11.3), Inches(0.02)
    )
    line_shape.fill.solid()
    line_shape.fill.fore_color.rgb = card_bg
    line_shape.line.color.rgb = card_bg

    # ==========================================
    # SLIDE 2: THE CRITICAL PROBLEM
    # ==========================================
    slide2 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide2, "The Core Challenge: Seconds Save Lives")
    
    # Left Column: Bullet List
    left_box = slide2.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(6.0), Inches(5.2))
    left_tf = left_box.text_frame
    left_tf.word_wrap = True
    
    p = left_tf.paragraphs[0]
    p.text = "Why Standard Routing Fails Emergency Vehicles:"
    p.font.name = title_font
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = blue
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
        p_title.font.color.rgb = white
        p_title.space_after = Pt(2)
        
        p_desc = left_tf.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = body_font
        p_desc.font.size = Pt(12)
        p_desc.font.color.rgb = light_grey
        p_desc.level = 1
        p_desc.space_after = Pt(10)
        
    # Right Column: Visual Callout Box
    card = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(2.0), Inches(5.5), Inches(4.2))
    card.fill.solid()
    card.fill.fore_color.rgb = card_bg
    card.line.color.rgb = RGBColor(63, 63, 70) # zinc-700
    
    card_tf = card.text_frame
    card_tf.word_wrap = True
    
    p_c1 = card_tf.paragraphs[0]
    p_c1.text = "💡 REAL-WORLD METAPHOR"
    p_c1.font.name = title_font
    p_c1.font.size = Pt(16)
    p_c1.font.bold = True
    p_c1.font.color.rgb = amber
    p_c1.space_after = Pt(12)
    
    p_c2 = card_tf.add_paragraph()
    p_c2.text = "Standard routing works like a blind commuter on a highway. If a crash occurs 1 km ahead, they have no choice but to sit in gridlock.\n\nOur system gives the ambulance a virtual 'scout helicopter' (V2X wireless communication) to detect the gridlock and clear traffic lights ahead *automatically* before arriving."
    p_c2.font.name = body_font
    p_c2.font.size = Pt(14)
    p_c2.font.color.rgb = light_grey
    
    # ==========================================
    # SLIDE 3: WHAT IS A VANET?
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
    p_lt3.font.color.rgb = blue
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
        p_t.font.color.rgb = white
        p_t.space_after = Pt(2)
        
        p_d = left_tf3.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = light_grey
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    # Right Column: Visual Diagram Cards
    card1 = slide3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(1.8), Inches(5.5), Inches(1.6))
    card1.fill.solid()
    card1.fill.fore_color.rgb = card_bg
    card1.line.color.rgb = RGBColor(63, 63, 70)
    c1_tf = card1.text_frame
    c1_tf.word_wrap = True
    p_c1t = c1_tf.paragraphs[0]
    p_c1t.text = "⚡ V2V LINK"
    p_c1t.font.name = title_font
    p_c1t.font.size = Pt(14)
    p_c1t.font.bold = True
    p_c1t.font.color.rgb = cyan
    p_c1t.space_after = Pt(4)
    p_c1d = c1_tf.add_paragraph()
    p_c1d.text = "Ambulance listens to background vehicles to map out local street speeds."
    p_c1d.font.name = body_font
    p_c1d.font.size = Pt(11)
    p_c1d.font.color.rgb = light_grey
    
    card2 = slide3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(3.7), Inches(5.5), Inches(1.6))
    card2.fill.solid()
    card2.fill.fore_color.rgb = card_bg
    card2.line.color.rgb = RGBColor(63, 63, 70)
    c2_tf = card2.text_frame
    c2_tf.word_wrap = True
    p_c2t = c2_tf.paragraphs[0]
    p_c2t.text = "🌐 V2I GATEWAY"
    p_c2t.font.name = title_font
    p_c2t.font.size = Pt(14)
    p_c2t.font.bold = True
    p_c2t.font.color.rgb = blue
    p_c2t.space_after = Pt(4)
    p_c2d = c2_tf.add_paragraph()
    p_c2d.text = "Roadside Units (RSUs) act as dynamic edge gateways, sharing traffic state updates."
    p_c2d.font.name = body_font
    p_c2d.font.size = Pt(11)
    p_c2d.font.color.rgb = light_grey

    # ==========================================
    # SLIDE 4: CORE TECHNOLOGY STACK
    # ==========================================
    slide4 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide4, "System Architecture & Technologies")
    
    techs = [
        ("FASTAPI BACKEND", "Python high-performance asynchronous server coordinating simulation loops and WebSockets.", blue),
        ("REACT + CANVAS FRONTEND", "Futuristic dark-themed dashboard drawing coordinates, wireless packet links, and signals via HTML5 Canvas.", cyan),
        ("PYTORCH RL AGENT", "Deep Q-Network (DQN) artificial intelligence modeling states, actions, and experience rewards.", red),
        ("SCIKIT-LEARN FORECASTER", "ML module predicting lane traffic density 5 minutes in advance using Random Forest models.", amber)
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
        
        tf = card.text_frame
        tf.word_wrap = True
        
        p_name = tf.paragraphs[0]
        p_name.text = name
        p_name.font.name = title_font
        p_name.font.size = Pt(15)
        p_name.font.bold = True
        p_name.font.color.rgb = color
        p_name.space_after = Pt(14)
        
        p_desc = tf.add_paragraph()
        p_desc.text = desc
        p_desc.font.name = body_font
        p_desc.font.size = Pt(12)
        p_desc.font.color.rgb = light_grey

    # ==========================================
    # SLIDE 5: SIMULATION PHYSICS
    # ==========================================
    slide5 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide5, "The Simulator Physics (Math Made Simple)")
    
    # Left Column: Traffic
    left_box5 = slide5.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(5.8), Inches(5.0))
    left_tf5 = left_box5.text_frame
    left_tf5.word_wrap = True
    
    p_lt5 = left_tf5.paragraphs[0]
    p_lt5.text = "1. Traffic Speed Modeling"
    p_lt5.font.name = title_font
    p_lt5.font.size = Pt(18)
    p_lt5.font.bold = True
    p_lt5.font.color.rgb = blue
    p_lt5.space_after = Pt(8)
    
    p_ld5 = left_tf5.add_paragraph()
    p_ld5.text = "We use the Greenshields Macroscopic Flow model to simulate how vehicles naturally interact. Speed decreases linearly with traffic density:\n\n• Free Road = High Speed\n• Jammed Road = Crawler Speed (0.5 m/s)\n• Emergency vehicles drive 50% faster than standard traffic flows."
    p_ld5.font.name = body_font
    p_ld5.font.size = Pt(13)
    p_ld5.font.color.rgb = light_grey
    p_ld5.space_after = Pt(14)
    
    p_lf5 = left_tf5.add_paragraph()
    p_lf5.text = "v_e(N_e) = max(v_min, v_limit * (1.0 - density))"
    p_lf5.font.name = "Consolas"
    p_lf5.font.size = Pt(12)
    p_lf5.font.bold = True
    p_lf5.font.color.rgb = cyan
    
    # Right Column: Wireless
    right_box5 = slide5.shapes.add_textbox(Inches(6.8), Inches(1.6), Inches(5.8), Inches(5.0))
    right_tf5 = right_box5.text_frame
    right_tf5.word_wrap = True
    
    p_rt5 = right_tf5.paragraphs[0]
    p_rt5.text = "2. Wireless V2X Modeling"
    p_rt5.font.name = title_font
    p_rt5.font.size = Pt(18)
    p_rt5.font.bold = True
    p_rt5.font.color.rgb = red
    p_rt5.space_after = Pt(8)
    
    p_rd5 = right_tf5.add_paragraph()
    p_rd5.text = "We model standard 802.11p radio constraints:\n\n• Log-Distance Path Loss: Signal drops exponentially as the transmitter pulls away.\n• Packet Delivery Ratio (PDR): High background car count causes MAC collisions and drops PDR.\n• Latency: Combines propagation speed of light with queueing delays."
    p_rd5.font.name = body_font
    p_rd5.font.size = Pt(13)
    p_rd5.font.color.rgb = light_grey
    p_rd5.space_after = Pt(14)
    
    p_rf5 = right_tf5.add_paragraph()
    p_rf5.text = "PDR = max(0, 1 - (dist / Range)^2.2 - 0.25 * density)"
    p_rf5.font.name = "Consolas"
    p_rf5.font.size = Pt(12)
    p_rf5.font.bold = True
    p_rf5.font.color.rgb = cyan

    # ==========================================
    # SLIDE 6: TRAFFIC SIGNAL PREEMPTION
    # ==========================================
    slide6 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide6, "Siren Override: Priority Traffic Signal Preemption")
    
    left_box6 = slide6.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(6.0), Inches(5.0))
    left_tf6 = left_box6.text_frame
    left_tf6.word_wrap = True
    
    p_lt6 = left_tf6.paragraphs[0]
    p_lt6.text = "Clearing Path Blockages Electronically:"
    p_lt6.font.name = title_font
    p_lt6.font.size = Pt(18)
    p_lt6.font.bold = True
    p_lt6.font.color.rgb = blue
    p_lt6.space_after = Pt(12)
    
    bullets6 = [
        ("Dynamic Distance Checks", "The simulator continuously calculates the distance from the ambulance to the next intersection node along its route."),
        ("120-Meter Trigger Threshold", "When the ambulance approaches within 120m, it overrides the traffic signal's current timer cycle."),
        ("Direction-Aware Green Lock", "The controller detects the direction (North-South vs East-West) and locks that direction to GREEN while turning intersecting lanes RED. Holds lock until crossed.")
    ]
    
    for title, desc in bullets6:
        p_t = left_tf6.add_paragraph()
        p_t.text = f"• {title}"
        p_t.font.name = body_font
        p_t.font.size = Pt(14)
        p_t.font.bold = True
        p_t.font.color.rgb = white
        p_t.space_after = Pt(2)
        
        p_d = left_tf6.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = light_grey
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    # Right Box: Metaphor Card
    card6 = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(2.0), Inches(5.5), Inches(4.2))
    card6.fill.solid()
    card6.fill.fore_color.rgb = card_bg
    card6.line.color.rgb = RGBColor(63, 63, 70)
    c6_tf = card6.text_frame
    c6_tf.word_wrap = True
    
    p_c6t = c6_tf.paragraphs[0]
    p_c6t.text = "🚨 WHY THIS IS ESSENTIAL"
    p_c6t.font.name = title_font
    p_c6t.font.size = Pt(16)
    p_c6t.font.bold = True
    p_c6t.font.color.rgb = red
    p_c6t.space_after = Pt(12)
    
    p_c6d = c6_tf.add_paragraph()
    p_c6d.text = "In heavy congestion, even if an ambulance has sirens on, background vehicles have physically nowhere to go if the lane is full and they face a red light.\n\nPreemption turns the signal green early, allowing the background cars to flush forward and disperse, clearing a clean corridor *before* the ambulance arrives."
    p_c6d.font.name = body_font
    p_c6d.font.size = Pt(14)
    p_c6d.font.color.rgb = light_grey

    # ==========================================
    # SLIDE 7: HYBRID DQN-A* ROUTING
    # ==========================================
    slide7 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide7, "The Routing Brain: Hybrid DQN-A* Algorithm")
    
    # Left Column
    left_box7 = slide7.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(6.0), Inches(5.0))
    left_tf7 = left_box7.text_frame
    left_tf7.word_wrap = True
    
    p_lt7 = left_tf7.paragraphs[0]
    p_lt7.text = "Merging AI with Classic Mathematics"
    p_lt7.font.name = title_font
    p_lt7.font.size = Pt(18)
    p_lt7.font.bold = True
    p_lt7.font.color.rgb = blue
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
        p_t.font.color.rgb = white
        p_t.space_after = Pt(2)
        
        p_d = left_tf7.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = light_grey
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    # Right Column: Formula Card
    card7 = slide7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(2.0), Inches(5.5), Inches(4.2))
    card7.fill.solid()
    card7.fill.fore_color.rgb = card_bg
    card7.line.color.rgb = RGBColor(63, 63, 70)
    c7_tf = card7.text_frame
    c7_tf.word_wrap = True
    
    p_c7t = c7_tf.paragraphs[0]
    p_c7t.text = "🧠 HYBRID COST FORMULA"
    p_c7t.font.name = title_font
    p_c7t.font.size = Pt(16)
    p_c7t.font.bold = True
    p_c7t.font.color.rgb = cyan
    p_c7t.space_after = Pt(12)
    
    p_c7d = c7_tf.add_paragraph()
    p_c7d.text = "Cost(u, v) = L(u, v) * [1 + Density^2 + Crash + ML_Forecast] + (100 - DQN_QVal) * 2.0\n\n• If DQN predicts poor throughput or gridlock, DQN_QVal drops, adding a massive virtual 'toll' to that lane.\n• A* naturally detours around it."
    p_c7d.font.name = "Consolas"
    p_c7d.font.size = Pt(13)
    p_c7d.font.color.rgb = light_grey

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
    p_lt8.font.color.rgb = blue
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
        p_t.font.color.rgb = white
        p_t.space_after = Pt(2)
        
        p_d = left_tf8.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = light_grey
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    # Right Box: Diagram Card
    card8 = slide8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(2.0), Inches(5.5), Inches(4.2))
    card8.fill.solid()
    card8.fill.fore_color.rgb = card_bg
    card8.line.color.rgb = RGBColor(63, 63, 70)
    c8_tf = card8.text_frame
    c8_tf.word_wrap = True
    
    p_c8t = c8_tf.paragraphs[0]
    p_c8t.text = "🔮 PROACTIVE METAPHOR"
    p_c8t.font.name = title_font
    p_c8t.font.size = Pt(16)
    p_c8t.font.bold = True
    p_c8t.font.color.rgb = amber
    p_c8t.space_after = Pt(12)
    
    p_c8d = c8_tf.add_paragraph()
    p_c8d.text = "Google Maps tells you there is traffic *after* cars have stopped. Our forecaster acts like a weather forecast:\n\n'It is dry now, but heavy rain is arriving in 5 minutes.'\n\nThe routing engine changes course to avoid the storm before the first drop falls."
    p_c8d.font.name = body_font
    p_c8d.font.size = Pt(14)
    p_c8d.font.color.rgb = light_grey

    # ==========================================
    # SLIDE 9: RESEARCH GRAPHICS / TELEMETRY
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
    p_lt9.font.color.rgb = blue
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
        p_t.font.color.rgb = white
        p_t.space_after = Pt(2)
        
        p_d = left_tf9.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = light_grey
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    # Right Box: Cyber Design Card
    card9 = slide9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(2.0), Inches(5.5), Inches(4.2))
    card9.fill.solid()
    card9.fill.fore_color.rgb = card_bg
    card9.line.color.rgb = RGBColor(63, 63, 70)
    c9_tf = card9.text_frame
    c9_tf.word_wrap = True
    
    p_c9t = c9_tf.paragraphs[0]
    p_c9t.text = "🎨 PREMIUM UI THEME"
    p_c9t.font.name = title_font
    p_c9t.font.size = Pt(16)
    p_c9t.font.bold = True
    p_c9t.font.color.rgb = cyan
    p_c9t.space_after = Pt(12)
    
    p_c9d = c9_tf.add_paragraph()
    p_c9d.text = "Built using vanilla CSS custom variables to achieve a modern cyberpunk dark-mode aesthetic.\n\nEnsures maximum wow-factor during presentations, demonstrating high engineering polish and visual excellence."
    p_c9d.font.name = body_font
    p_c9d.font.size = Pt(14)
    p_c9d.font.color.rgb = light_grey

    # ==========================================
    # SLIDE 10: RESULTS TABLE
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
        cell.fill.fore_color.rgb = card_bg
        p = cell.text_frame.paragraphs[0]
        p.font.name = title_font
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = cyan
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
            cell.fill.fore_color.rgb = dark_bg
            p = cell.text_frame.paragraphs[0]
            p.font.name = body_font
            p.font.size = Pt(13)
            p.font.color.rgb = white if c_idx < 4 else green_gain_color(prs)
            if c_idx == 4:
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
    # SLIDE 11: CONCLUSION & FUTURE DIRECTIONS
    # ==========================================
    slide11 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide11, "Conclusion & Future Scope")
    
    # Left Column
    left_box11 = slide11.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(6.0), Inches(5.0))
    left_tf11 = left_box11.text_frame
    left_tf11.word_wrap = True
    
    p_lt11 = left_tf11.paragraphs[0]
    p_lt11.text = "Project Summary:"
    p_lt11.font.name = title_font
    p_lt11.font.size = Pt(18)
    p_lt11.font.bold = True
    p_lt11.font.color.rgb = blue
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
        p_t.font.color.rgb = white
        p_t.space_after = Pt(2)
        
        p_d = left_tf11.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = light_grey
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    # Right Column: Future Directions
    right_box11 = slide11.shapes.add_textbox(Inches(6.8), Inches(1.6), Inches(6.0), Inches(5.0))
    right_tf11 = right_box11.text_frame
    right_tf11.word_wrap = True
    
    p_rt11 = right_tf11.paragraphs[0]
    p_rt11.text = "Future Research Directions:"
    p_rt11.font.name = title_font
    p_rt11.font.size = Pt(18)
    p_rt11.font.bold = True
    p_rt11.font.color.rgb = red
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
        p_t.font.color.rgb = white
        p_t.space_after = Pt(2)
        
        p_d = right_tf11.add_paragraph()
        p_d.text = desc
        p_d.font.name = body_font
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = light_grey
        p_d.level = 1
        p_d.space_after = Pt(10)
        
    # Save the presentation
    output_path = r"c:\Users\WAZIR AMMAR HAIDER\Desktop\8Th Semester\WSN\Project\AI_VANET_Smart_Routing_Presentation.pptx"
    prs.save(output_path)
    print(f"Presentation saved successfully to: {output_path}")

def green_gain_color(prs):
    return RGBColor(0, 255, 204) # cyan / green

if __name__ == "__main__":
    create_presentation()
