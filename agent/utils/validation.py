import ast


def validate_syntax(code: str) -> list[str]:
    """Validate Python syntax.

    Args:
    ----
        code: Python code string to validate

    Returns:
    -------
        List of error messages (empty if syntax is valid)

    """
    errors = []
    try:
        ast.parse(code)
    except SyntaxError as e:
        errors.append(f"Syntax error: {str(e)}")
    return errors


def find_base_strategy_class(tree: ast.AST) -> ast.ClassDef | None:
    """Find the class that inherits from BaseStrategy.

    Args:
    ----
        tree: Parsed AST tree

    Returns:
    -------
        The ClassDef node if found, None otherwise

    """
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for base in node.bases:
                if isinstance(base, ast.Name) and base.id == "BaseStrategy":
                    return node
    return None


def validate_strategy_class(class_node: ast.ClassDef) -> list[str]:
    """Validate that a BaseStrategy class has all required elements.

    Args:
    ----
        class_node: AST ClassDef node for the strategy class

    Returns:
    -------
        List of error messages (empty if all requirements are met)

    """
    errors = []
    has_generate_signals = False
    has_parameters_model = False
    has_version = False
    has_description = False

    for item in class_node.body:
        # Check for generate_signals method
        if isinstance(item, ast.FunctionDef) and item.name == "generate_signals":
            has_generate_signals = True

        # Check for version and description attributes (from Assign statements)
        if isinstance(item, ast.Assign):
            for target in item.targets:
                if isinstance(target, ast.Name):
                    if target.id == "version":
                        has_version = True
                    elif target.id == "description":
                        has_description = True

        # Check for version, description, and parameters_model (from AnnAssign statements)
        if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
            if item.target.id == "parameters_model":
                has_parameters_model = True
            elif item.target.id == "version":
                has_version = True
            elif item.target.id == "description":
                has_description = True

    # Collect missing requirements
    if not has_generate_signals:
        errors.append("Strategy class must implement generate_signals() method")
    if not has_parameters_model:
        errors.append("Strategy class must define parameters_model class variable")
    if not has_version:
        errors.append("Strategy class must define version attribute")
    if not has_description:
        errors.append("Strategy class must define description attribute")

    return errors

