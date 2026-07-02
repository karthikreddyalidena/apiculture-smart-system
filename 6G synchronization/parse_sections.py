import json
import os

def parse_txt_to_json(txt_path, json_path):
    with open(txt_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    sections = {}
    current_section = "PREFATORY"
    sections[current_section] = []
    
    # We define headers we want to match exactly
    header_mapping = {
        "ABSTRACT": "ABSTRACT",
        "INTRODUCTION": "INTRODUCTION",
        "LITERATURE REVIEW": "LITERATURE_REVIEW",
        "PROBLEM STATEMENT": "PROBLEM_STATEMENT",
        "OBJECTIVES OF THE PROPOSED WORK": "OBJECTIVES",
        "PROPOSED 6G-ENABLED APICULTURE FRAMEWORK 6": "PROPOSED_FRAMEWORK",
        "DATA COLLECTION AND PREPARATION": "DATA_COLLECTION",
        "MACHINE LEARNING-BASED ANALYSIS": "ML_ANALYSIS",
        "PERFORMANCE EVALUATION METRICS": "EVALUATION_METRICS",
        "ADVANTAGES OF THE PROPOSED SYSTEM": "ADVANTAGES",
        "CHALLENGES AND LIMITATIONS": "CHALLENGES",
        "FUTURE SCOPE": "FUTURE_SCOPE",
        "CONCLUSION": "CONCLUSION",
        "REFERENCES": "REFERENCES"
    }

    for i, line in enumerate(lines):
        clean = line.strip()
        if not clean:
            continue
        
        # Check if line matches a major heading
        matched = False
        for heading, key in header_mapping.items():
            if clean == heading or (clean.isupper() and heading in clean and len(clean) < 80):
                current_section = key
                if current_section not in sections:
                    sections[current_section] = []
                matched = True
                break
        
        if matched:
            continue
            
        sections[current_section].append(clean)
        
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(sections, f, indent=2, ensure_ascii=False)
        
    print(f"Successfully parsed {txt_path} into {json_path}")
    for k, v in sections.items():
        print(f" - {k}: {len(v)} paragraphs")

if __name__ == "__main__":
    parse_txt_to_json("madhumitha_extracted.txt", "parsed_madhumitha.json")
