#!/usr/bin/env python3
"""
Specification Validator for Phase 2 Todo Application
This script validates the completeness and consistency of specification files.
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Tuple


def read_file(file_path: str) -> str:
    """Read the content of a file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return ""


def validate_spec_structure(content: str, file_path: str) -> List[str]:
    """Validate the structure of a spec file."""
    errors = []

    # Check for basic structure elements
    required_sections = [
        r'^#\s+.*',  # At least one heading
        r'^##\s+.*', # At least one subsection
    ]

    for section_pattern in required_sections:
        if not re.search(section_pattern, content, re.MULTILINE):
            errors.append(f"Missing required section structure in {file_path}")

    # Check for common spec elements with flexible matching
    common_elements = {
        'Description': ['description', 'overview', 'introduction'],
        'Requirements': ['requirement', 'specification', 'criteria'],
        'Endpoints': ['endpoint', 'route', 'api'],
        'API': ['api', 'interface', 'service'],
        'Authentication': ['auth', 'authentication', 'security', 'login', 'token'],
        'Database': ['database', 'schema', 'table', 'model', 'data']
    }

    missing_elements = []
    content_lower = content.lower()

    for canonical_element, variations in common_elements.items():
        found = any(variation in content_lower for variation in variations)
        if not found:
            missing_elements.append(canonical_element)

    if missing_elements:
        errors.append(f"Potentially missing common elements in {file_path}: {', '.join(missing_elements)}")

    return errors


def check_cross_references(spec_dir: str) -> List[str]:
    """Check for cross-references between spec files."""
    errors = []

    # Find all spec files
    spec_files = []
    for root, dirs, files in os.walk(spec_dir):
        for file in files:
            if file.endswith('.md'):
                spec_files.append(os.path.join(root, file))

    # Read all spec content
    spec_contents = {}
    for file_path in spec_files:
        spec_contents[file_path] = read_file(file_path)

    # Check for consistency in key concepts
    auth_endpoints = ["/auth/login", "/auth/validate", "/auth/logout"]
    todo_endpoints = ["/todos", "/todos/{id}"]

    # Check if auth endpoints are mentioned consistently
    auth_files = []
    todo_files = []

    for file_path, content in spec_contents.items():
        for endpoint in auth_endpoints:
            if endpoint in content:
                auth_files.append(file_path)
                break

        for endpoint in todo_endpoints:
            if endpoint in content:
                todo_files.append(file_path)
                break

    if not auth_files:
        errors.append("No files reference authentication endpoints")

    if not todo_files:
        errors.append("No files reference todo endpoints")

    return errors


def validate_api_consistency(spec_dir: str) -> List[str]:
    """Validate API endpoint consistency across spec files."""
    errors = []

    # Find all spec files
    spec_files = []
    for root, dirs, files in os.walk(spec_dir):
        for file in files:
            if file.endswith('.md'):
                spec_files.append(os.path.join(root, file))

    # Collect all endpoints mentioned
    endpoints = {}
    for file_path in spec_files:
        content = read_file(file_path)

        # Find all endpoint patterns
        endpoint_patterns = [
            r'(GET|POST|PUT|DELETE|PATCH)\s+/[a-zA-Z0-9/_{}-]+',  # HTTP verb + path
            r'/[a-zA-Z0-9/_{}-]+',  # Just the path
        ]

        for pattern in endpoint_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if match.startswith(('GET', 'POST', 'PUT', 'DELETE', 'PATCH')):
                    # Extract just the path part
                    parts = match.split(' ', 1)
                    if len(parts) == 2:
                        path = parts[1]
                        if path not in endpoints:
                            endpoints[path] = []
                        endpoints[path].append(file_path)
                elif match.startswith('/'):
                    if match not in endpoints:
                        endpoints[match] = []
                    endpoints[match].append(file_path)

    # Check for consistency issues
    auth_endpoints = ['/auth/login', '/auth/validate']
    todo_endpoints = ['/todos', r'/todos/\{[^}]+\}']  # Allow for parameterized paths

    # Check if auth endpoints exist
    for auth_endpoint in auth_endpoints:
        if auth_endpoint not in endpoints:
            errors.append(f"Auth endpoint '{auth_endpoint}' not found in any spec file")

    # Check if todo endpoints exist
    todo_found = False
    for endpoint in endpoints.keys():
        if endpoint.startswith('/todos'):
            todo_found = True
            break

    if not todo_found:
        errors.append("No todo endpoints found in spec files")

    return errors


def validate_database_consistency(spec_dir: str) -> List[str]:
    """Validate database schema consistency across spec files."""
    errors = []

    # Find all spec files
    spec_files = []
    for root, dirs, files in os.walk(spec_dir):
        for file in files:
            if file.endswith('.md'):
                spec_files.append(os.path.join(root, file))

    # Look for database-related keywords
    db_tables = set()
    db_columns = set()

    for file_path in spec_files:
        content = read_file(file_path)

        # Find table definitions (including variations like "users table", "tasks table")
        table_matches = re.findall(r'####?\s+([A-Za-z_][A-Za-z0-9_]*)\s+Table', content)
        db_tables.update(table_matches)

        # Also look for patterns like "users table", "tasks table" (without heading)
        table_matches_alt = re.findall(r'([A-Za-z_][A-Za-z0-9_]*)\s+table', content)
        db_tables.update(table_matches_alt)

        # Find column definitions
        column_matches = re.findall(r'-\s+`([a-zA-Z_][a-zA-Z0-9_]*)`\s+', content)
        db_columns.update(column_matches)

        # Also look for column names in tables (like in schema.md)
        column_matches_alt = re.findall(r'\|\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+\|', content)
        db_columns.update(column_matches_alt)

    # Check for expected tables (with variations)
    expected_tables = {'Users', 'Todos'}
    # Look for variations in the actual tables found
    actual_tables_normalized = set()
    for table in db_tables:
        if 'user' in table.lower():
            actual_tables_normalized.add('Users')
        elif 'task' in table.lower() or 'todo' in table.lower():
            actual_tables_normalized.add('Todos')
        else:
            actual_tables_normalized.add(table)

    missing_tables = expected_tables - actual_tables_normalized

    if missing_tables:
        errors.append(f"Missing expected database tables: {missing_tables}")

    # Check for expected columns (with variations)
    expected_columns = {'id', 'username', 'email', 'password_hash', 'title', 'description', 'is_completed', 'owner_id'}
    # Look for variations in the actual columns found
    actual_columns_normalized = set()
    for col in db_columns:
        if 'id' in col.lower():
            actual_columns_normalized.add('id')
        elif 'email' in col.lower():
            actual_columns_normalized.add('email')
        elif 'password' in col.lower():
            actual_columns_normalized.add('password_hash')
        elif 'title' in col.lower():
            actual_columns_normalized.add('title')
        elif 'description' in col.lower():
            actual_columns_normalized.add('description')
        elif 'completed' in col.lower() or 'status' in col.lower():
            actual_columns_normalized.add('is_completed')
        elif 'owner' in col.lower() or 'user' in col.lower():
            actual_columns_normalized.add('owner_id')
        elif 'username' in col.lower():
            actual_columns_normalized.add('username')
        else:
            actual_columns_normalized.add(col)

    missing_columns = expected_columns - actual_columns_normalized

    if missing_columns:
        errors.append(f"Missing expected database columns: {missing_columns}")

    return errors


def run_validation() -> Dict[str, List[str]]:
    """Run all validation checks."""
    spec_dir = "specs"

    if not os.path.exists(spec_dir):
        return {"error": [f"Spec directory '{spec_dir}' does not exist"]}

    results = {}

    # Validate individual spec file structures
    for root, dirs, files in os.walk(spec_dir):
        for file in files:
            if file.endswith('.md'):
                file_path = os.path.join(root, file)
                content = read_file(file_path)
                results[f"structure_{file_path}"] = validate_spec_structure(content, file_path)

    # Run cross-reference checks
    results["cross_references"] = check_cross_references(spec_dir)

    # Run API consistency checks
    results["api_consistency"] = validate_api_consistency(spec_dir)

    # Run database consistency checks
    results["database_consistency"] = validate_database_consistency(spec_dir)

    return results


def generate_report(results: Dict[str, List[str]]) -> str:
    """Generate a validation report."""
    report = []
    report.append("=" * 60)
    report.append("SPECIFICATION VALIDATION REPORT")
    report.append("=" * 60)
    report.append("")

    total_errors = 0
    for check_name, errors in results.items():
        if errors:
            report.append(f"{check_name.upper()}:")
            for error in errors:
                report.append(f"  - {error}")
            report.append("")
            total_errors += len(errors)
        else:
            report.append(f"{check_name.upper()}: OK")
            report.append("")

    report.append("=" * 60)
    report.append(f"TOTAL ERRORS/WARNINGS: {total_errors}")
    report.append("=" * 60)

    return "\n".join(report)


def main():
    print("Validating Phase 2 Todo Application Specifications...")
    results = run_validation()
    report = generate_report(results)
    print(report)

    # Also save report to file
    with open("spec_validation_report.txt", "w", encoding="utf-8") as f:
        f.write(report)
    print("\nReport saved to spec_validation_report.txt")


if __name__ == "__main__":
    main()