"""
Output formatter for generated requirements
"""
from datetime import datetime
from pathlib import Path

def save_requirements_to_file(requirements_data, output_path="generated_requirements.md"):
    """Save requirements to a markdown file"""
    
    if not requirements_data or not requirements_data.get("payload"):
        print("❌ No requirements to save")
        return False
    
    # Create the output content
    content = generate_markdown_document(requirements_data)
    
    # Write to file
    output_file = Path(output_path)
    try:
        output_file.write_text(content, encoding="utf-8")
        print(f"✅ Requirements saved to {output_file.absolute()}")
        return True
    except Exception as e:
        print(f"❌ Error saving requirements: {e}")
        return False

def generate_markdown_document(requirements_data):
    """Generate a complete markdown document"""
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    content = f"""# Generated Requirements Document

**Generated on:** {timestamp}  
**Source:** Automated analysis of eShopOnWeb repository  
**Tool:** Multi-Agent Requirements Generator  

---

## Overview

This document contains functional requirements automatically generated from the analysis of the eShopOnWeb application codebase. The requirements are derived from controller actions and organized by business modules.

## Table of Contents

"""
    
    # Add table of contents
    modules = set()
    for req in requirements_data["payload"]:
        if req.startswith("## ") and "Module Requirements" in req:
            module_name = req.replace("## ", "").replace(" Module Requirements", "")
            modules.add(module_name)
    
    for module in sorted(modules):
        content += f"- [{module} Module](#{module.lower()}-module)\n"
    
    content += "\n---\n\n"
    
    # Add the requirements content
    content += "\n".join(requirements_data["payload"])
    
    # Add footer
    content += f"""

---

## Document Information

- **Total Requirements:** {count_requirements(requirements_data["payload"])}
- **Modules Covered:** {len(modules)}
- **Generation Method:** Automated code analysis
- **Last Updated:** {timestamp}

## Notes

- This document is automatically generated and should be reviewed by business analysts
- Requirements may need refinement based on business context
- Additional non-functional requirements may be needed
- Consider adding user stories and acceptance tests

"""
    
    return content

def count_requirements(payload):
    """Count the actual requirements (not headers)"""
    count = 0
    for item in payload:
        if item.startswith("**") and ":" in item:
            count += 1
    return count

def generate_summary_report(requirements_data):
    """Generate a summary report of the requirements"""
    
    if not requirements_data or not requirements_data.get("payload"):
        return "No requirements generated."
    
    payload = requirements_data["payload"]
    
    # Count modules and requirements
    modules = set()
    req_count = 0
    req_types = {}
    priorities = {}
    
    for item in payload:
        if item.startswith("## ") and "Module Requirements" in item:
            module_name = item.replace("## ", "").replace(" Module Requirements", "")
            modules.add(module_name)
        elif item.startswith("**") and ":" in item:
            req_count += 1
            # Extract type and priority if present
            lines = item.split("\n")
            for line in lines:
                if "**Type**:" in line:
                    req_type = line.split("**Type**:")[1].strip()
                    req_types[req_type] = req_types.get(req_type, 0) + 1
                elif "**Priority**:" in line:
                    priority = line.split("**Priority**:")[1].strip()
                    priorities[priority] = priorities.get(priority, 0) + 1
    
    summary = f"""
# Requirements Generation Summary

## Statistics
- **Total Requirements:** {req_count}
- **Modules Covered:** {len(modules)}
- **Modules:** {', '.join(sorted(modules))}

## Requirement Types
"""
    
    for req_type, count in sorted(req_types.items()):
        summary += f"- {req_type}: {count}\n"
    
    summary += "\n## Priority Distribution\n"
    
    for priority, count in sorted(priorities.items()):
        summary += f"- {priority}: {count}\n"
    
    return summary