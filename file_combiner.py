#!/usr/bin/env python3
"""
Python File Combiner - Because sometimes you need to flatten your entire
codebase into one beautiful monstrosity for an LLM to read.
"""

import os
import sys
import json
from pathlib import Path
from typing import List


def _extract_notebook_contents(notebook_path: Path) -> str:
    """
    Extracts code and markdown cells from a Jupyter notebook.
    
    Args:
        notebook_path: Path to the .ipynb file
        
    Returns:
        Formatted string with notebook contents
    """
    with notebook_path.open("r", encoding="utf-8") as f:
        notebook = json.load(f)
    
    output = []
    output.append("# Jupyter Notebook\n")
    
    cells = notebook.get("cells", [])
    for i, cell in enumerate(cells, 1):
        cell_type = cell.get("cell_type", "unknown")
        source = cell.get("source", [])
        
        # Convert source to string (can be list or string)
        if isinstance(source, list):
            source_text = "".join(source)
        else:
            source_text = source
        
        if cell_type == "code":
            output.append(f"\n# Cell {i} (Code)\n")
            output.append(source_text)
            if source_text and not source_text.endswith("\n"):
                output.append("\n")
        elif cell_type == "markdown":
            output.append(f"\n# Cell {i} (Markdown)\n")
            # Prefix markdown lines with # to make them comments
            for line in source_text.split("\n"):
                output.append(f"# {line}\n")
    
    return "".join(output)


def combine_python_files(directory: str, output_file: str = "combined_output.txt", include_notebooks: bool = True) -> None:
    """
    Combines all Python files and Jupyter notebooks in a directory into one file with clear separators.
    
    Args:
        directory: Path to the directory containing Python files
        output_file: Name of the output file (default: combined_output.txt)
        include_notebooks: Whether to include Jupyter notebooks (default: True)
    """
    directory_path = Path(directory)
    
    if not directory_path.exists():
        print(f"❌ Error: Directory '{directory}' does not exist.")
        sys.exit(1)
    
    # Find all Python files recursively
    python_files = sorted(directory_path.rglob("*.py"))
    
    # Find all Jupyter notebook files if enabled
    notebook_files = sorted(directory_path.rglob("*.ipynb")) if include_notebooks else []
    
    all_files = python_files + notebook_files
    
    if not all_files:
        print(f"❌ No Python files or notebooks found in '{directory}'")
        sys.exit(1)
    
    print(f"📦 Found {len(python_files)} Python file(s) and {len(notebook_files)} notebook(s)")
    
    # Create the combined file
    output_path = Path(output_file)
    
    with output_path.open("w", encoding="utf-8") as outfile:
        outfile.write("=" * 80 + "\n")
        outfile.write("COMBINED PYTHON FILES AND NOTEBOOKS\n")
        outfile.write(f"Source directory: {directory_path.absolute()}\n")
        outfile.write(f"Total files: {len(all_files)} ({len(python_files)} .py, {len(notebook_files)} .ipynb)\n")
        outfile.write("=" * 80 + "\n\n")
        
        for file_path in all_files:
            # Get relative path for cleaner output
            relative_path = file_path.relative_to(directory_path)
            
            print(f"  📄 Adding: {relative_path}")
            
            # Write file separator
            outfile.write("\n" + "=" * 80 + "\n")
            outfile.write(f"FILE: {relative_path}\n")
            outfile.write("=" * 80 + "\n\n")
            
            # Write file contents
            try:
                if file_path.suffix == ".ipynb":
                    # Parse and extract Jupyter notebook contents
                    contents = _extract_notebook_contents(file_path)
                    outfile.write(contents)
                else:
                    # Regular Python file
                    with file_path.open("r", encoding="utf-8") as infile:
                        contents = infile.read()
                        outfile.write(contents)
                        
                        # Ensure there's a newline at the end
                        if contents and not contents.endswith("\n"):
                            outfile.write("\n")
                        
            except Exception as e:
                error_msg = f"# ERROR READING FILE: {e}\n"
                outfile.write(error_msg)
                print(f"  ⚠️  Warning: Could not read {relative_path}: {e}")
            
            outfile.write("\n")
    
    # Print summary
    file_size = output_path.stat().st_size
    print(f"\n✅ Success! Combined file created: {output_path.absolute()}")
    print(f"📊 Size: {file_size:,} bytes ({file_size / 1024:.1f} KB)")


def main():
    """Main entry point with command-line argument handling."""
    
    if len(sys.argv) < 2:
        print("🐍 Python File Combiner")
        print("\nUsage:")
        print(f"  python {sys.argv[0]} <directory> [output_file]")
        print("\nExamples:")
        print(f"  python {sys.argv[0]} ./my_project")
        print(f"  python {sys.argv[0]} ./my_project combined.txt")
        print("\nThis will combine all .py files and .ipynb notebooks in the directory")
        print("into one file with clear separators between each file.")
        sys.exit(0)
    
    directory = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "combined_output.txt"
    
    combine_python_files(directory, output_file)


if __name__ == "__main__":
    main()
