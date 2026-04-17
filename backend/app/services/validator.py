"""n8n workflow validation service.

Validates workflow JSON structure, node integrity, and connection references.
"""

import html
from typing import Any, Dict, List


def _sanitize_string(value: str) -> str:
    return html.escape(value.strip())


def validate_workflow(data: Dict[str, Any]) -> List[str]:
    """Validate a single n8n workflow dict. Returns a list of error strings (empty = valid)."""
    errors: list[str] = []

    wf_id = data.get("id")
    if not wf_id or not isinstance(wf_id, (str, int)):
        errors.append("Workflow missing required field 'id'")

    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append("Workflow 'name' must be a non-empty string")

    nodes = data.get("nodes")
    if nodes is None:
        errors.append("Workflow missing required field 'nodes'")
        return errors
    if not isinstance(nodes, list):
        errors.append("'nodes' must be an array")
        return errors
    if len(nodes) == 0:
        errors.append("'nodes' array must not be empty")
        return errors

    connections = data.get("connections")
    if connections is not None and not isinstance(connections, dict):
        errors.append("'connections' must be an object")

    node_names: set[str] = set()
    node_ids: set[str] = set()

    for i, node in enumerate(nodes):
        if not isinstance(node, dict):
            errors.append(f"Node at index {i} must be an object")
            continue

        node_id = node.get("id")
        if not node_id and node_id != 0:
            errors.append(f"Node at index {i} missing required field 'id'")
        else:
            str_id = str(node_id)
            if str_id in node_ids:
                errors.append(f"Duplicate node id '{str_id}' at index {i}")
            node_ids.add(str_id)

        node_name = node.get("name")
        if not isinstance(node_name, str) or not node_name.strip():
            errors.append(f"Node at index {i} missing required field 'name'")
        else:
            if node_name in node_names:
                errors.append(f"Duplicate node name '{node_name}' at index {i}")
            node_names.add(node_name)

        node_type = node.get("type")
        if not isinstance(node_type, str) or not node_type.strip():
            errors.append(f"Node at index {i} (id={node_id}) missing required field 'type'")

        position = node.get("position")
        if not isinstance(position, list) or len(position) != 2:
            errors.append(f"Node at index {i} (id={node_id}) 'position' must be a 2-element array")
        elif not all(isinstance(p, (int, float)) for p in position):
            errors.append(f"Node at index {i} (id={node_id}) 'position' values must be numbers")

        params = node.get("parameters")
        if params is not None and not isinstance(params, dict):
            errors.append(f"Node at index {i} (id={node_id}) 'parameters' must be an object")

    if not isinstance(connections, dict):
        return errors

    for source_name, conn_data in connections.items():
        if source_name not in node_names:
            errors.append(
                f"Connection source '{_sanitize_string(source_name)}' does not match any node name"
            )
            continue

        if not isinstance(conn_data, dict):
            errors.append(f"Connection data for '{_sanitize_string(source_name)}' must be an object")
            continue

        for conn_type, outputs in conn_data.items():
            if not isinstance(outputs, list):
                errors.append(
                    f"Connection outputs for '{_sanitize_string(source_name)}.{conn_type}' must be an array"
                )
                continue

            for out_idx, targets in enumerate(outputs):
                if not isinstance(targets, list):
                    errors.append(
                        f"Connection targets for '{_sanitize_string(source_name)}.{conn_type}[{out_idx}]' must be an array"
                    )
                    continue

                for t_idx, target in enumerate(targets):
                    if not isinstance(target, dict):
                        errors.append(
                            f"Connection target at '{_sanitize_string(source_name)}.{conn_type}[{out_idx}][{t_idx}]' must be an object"
                        )
                        continue

                    target_node = target.get("node")
                    if not isinstance(target_node, str):
                        errors.append(
                            f"Connection target at '{_sanitize_string(source_name)}.{conn_type}[{out_idx}][{t_idx}]' missing 'node' field"
                        )
                    elif target_node not in node_names:
                        errors.append(
                            f"Connection target '{_sanitize_string(target_node)}' "
                            f"(from '{_sanitize_string(source_name)}') does not match any node name"
                        )

                    target_index = target.get("index")
                    if target_index is not None and (
                        not isinstance(target_index, int) or target_index < 0
                    ):
                        errors.append(
                            f"Connection target index at '{_sanitize_string(source_name)}.{conn_type}[{out_idx}][{t_idx}]' must be a non-negative integer"
                        )

    return errors


def compute_diff(old_def: Dict[str, Any], new_def: Dict[str, Any]) -> Dict[str, List[str]]:
    """Compute a structured diff between two workflow definitions."""
    old_nodes = {n["name"]: n for n in old_def.get("nodes", [])}
    new_nodes = {n["name"]: n for n in new_def.get("nodes", [])}

    old_names = set(old_nodes.keys())
    new_names = set(new_nodes.keys())

    added = sorted(new_names - old_names)
    removed = sorted(old_names - new_names)
    modified = []

    for name in sorted(old_names & new_names):
        if old_nodes[name] != new_nodes[name]:
            modified.append(name)

    return {"added": added, "removed": removed, "modified": modified}
