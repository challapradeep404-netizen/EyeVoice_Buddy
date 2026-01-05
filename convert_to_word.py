"""
Convert Markdown technical documentation to Word document
"""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import re

def create_word_document(md_file, output_file):
    """Convert markdown to Word document with formatting"""
    
    # Read markdown file
    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create document
    doc = Document()
    
    # Set document margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
    
    # Add title
    title = doc.add_heading('EyeVoice Buddy - Comprehensive Technical Documentation', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Process markdown content line by line
    lines = content.split('\n')
    i = 0
    in_code_block = False
    code_lines = []
    code_language = ''
    in_table = False
    table_lines = []
    
    while i < len(lines):
        line = lines[i]
        
        # Skip title (already added)
        if line.startswith('# EyeVoice Buddy - Comprehensive'):
            i += 1
            continue
        
        # Code blocks
        if line.startswith('```'):
            if not in_code_block:
                in_code_block = True
                code_language = line[3:].strip()
                code_lines = []
            else:
                # End of code block
                in_code_block = False
                if code_lines:
                    p = doc.add_paragraph()
                    p.style = 'Normal'
                    run = p.add_run('\n'.join(code_lines))
                    run.font.name = 'Consolas'
                    run.font.size = Pt(9)
                    run.font.color.rgb = RGBColor(0, 0, 0)
                    p.paragraph_format.left_indent = Inches(0.5)
                    # Light gray background effect
                code_lines = []
            i += 1
            continue
        
        if in_code_block:
            code_lines.append(line)
            i += 1
            continue
        
        # Headers
        if line.startswith('# '):
            doc.add_heading(line[2:], level=1)
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=2)
        elif line.startswith('### '):
            doc.add_heading(line[4:], level=3)
        elif line.startswith('#### '):
            doc.add_heading(line[5:], level=4)
        
        # Horizontal rule
        elif line.strip() == '---':
            doc.add_paragraph('_' * 80)
        
        # Tables
        elif '|' in line and line.strip().startswith('|'):
            if not in_table:
                in_table = True
                table_lines = [line]
            else:
                table_lines.append(line)
            
            # Check if next line is not a table
            if i + 1 >= len(lines) or '|' not in lines[i + 1]:
                # Process table
                in_table = False
                rows = [row.split('|')[1:-1] for row in table_lines if not row.strip().startswith('|--')]
                if len(rows) > 1:
                    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
                    table.style = 'Light Grid Accent 1'
                    
                    for row_idx, row_data in enumerate(rows):
                        for col_idx, cell_data in enumerate(row_data):
                            cell = table.rows[row_idx].cells[col_idx]
                            cell.text = cell_data.strip()
                            if row_idx == 0:
                                # Header row
                                for paragraph in cell.paragraphs:
                                    for run in paragraph.runs:
                                        run.font.bold = True
                table_lines = []
        
        # Lists
        elif line.strip().startswith('- ') or line.strip().startswith('* '):
            text = line.strip()[2:]
            # Remove markdown formatting
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Bold
            text = re.sub(r'\*(.*?)\*', r'\1', text)      # Italic
            text = re.sub(r'`(.*?)`', r'\1', text)        # Code
            doc.add_paragraph(text, style='List Bullet')
        
        elif re.match(r'^\d+\. ', line.strip()):
            text = re.sub(r'^\d+\. ', '', line.strip())
            # Remove markdown formatting
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
            text = re.sub(r'\*(.*?)\*', r'\1', text)
            text = re.sub(r'`(.*?)`', r'\1', text)
            doc.add_paragraph(text, style='List Number')
        
        # Regular paragraphs
        elif line.strip():
            # Remove markdown formatting
            text = line
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Bold
            text = re.sub(r'\*(.*?)\*', r'\1', text)      # Italic
            text = re.sub(r'`(.*?)`', r'\1', text)        # Inline code
            
            if text.strip():
                p = doc.add_paragraph(text)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        
        i += 1
    
    # Save document
    doc.save(output_file)
    print(f"Word document created: {output_file}")

if __name__ == "__main__":
    md_file = r"C:\Users\venka\.gemini\antigravity\brain\ff704c66-3bfe-4db7-adea-9c35224f3600\technical_documentation.md"
    output_file = r"a:\EyeVoice_Buddy\EyeVoice_Buddy_Technical_Documentation.docx"
    
    create_word_document(md_file, output_file)
