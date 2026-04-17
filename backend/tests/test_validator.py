from app.services.validator import compute_diff, validate_workflow


class TestValidWorkflows:
    def test_simple_valid_workflow(self):
        wf = {
            "id": "1",
            "name": "Test Workflow",
            "nodes": [
                {"id": "1", "name": "Start", "type": "n8n-nodes-base.webhook", "position": [250, 300], "parameters": {}},
                {"id": "2", "name": "End", "type": "n8n-nodes-base.httpRequest", "position": [450, 300], "parameters": {}},
            ],
            "connections": {
                "Start": {"main": [[{"node": "End", "type": "main", "index": 0}]]}
            },
        }
        assert validate_workflow(wf) == []

    def test_workflow_with_branching(self):
        wf = {
            "id": "3",
            "name": "Branch Workflow",
            "nodes": [
                {"id": "1", "name": "Trigger", "type": "n8n-nodes-base.webhook", "position": [250, 300], "parameters": {}},
                {"id": "2", "name": "Check", "type": "n8n-nodes-base.if", "position": [450, 300], "parameters": {}},
                {"id": "3", "name": "True Branch", "type": "n8n-nodes-base.function", "position": [650, 200], "parameters": {}},
                {"id": "4", "name": "False Branch", "type": "n8n-nodes-base.function", "position": [650, 400], "parameters": {}},
            ],
            "connections": {
                "Trigger": {"main": [[{"node": "Check", "type": "main", "index": 0}]]},
                "Check": {"main": [
                    [{"node": "True Branch", "type": "main", "index": 0}],
                    [{"node": "False Branch", "type": "main", "index": 0}],
                ]},
            },
        }
        assert validate_workflow(wf) == []


class TestInvalidWorkflows:
    def test_missing_nodes_field(self):
        wf = {"id": "100", "name": "Missing Nodes Field", "connections": {}, "active": True}
        errors = validate_workflow(wf)
        assert any("missing required field 'nodes'" in e.lower() for e in errors)

    def test_broken_connection_reference(self):
        wf = {
            "id": "101",
            "name": "Broken Connection Reference",
            "nodes": [
                {"id": "1", "name": "Start", "type": "n8n-nodes-base.webhook", "position": [250, 300], "parameters": {"path": "test"}},
            ],
            "connections": {
                "Start": {"main": [[{"node": "Node That Does Not Exist", "type": "main", "index": 0}]]}
            },
        }
        errors = validate_workflow(wf)
        assert any("does not match any node name" in e for e in errors)

    def test_empty_nodes_array(self):
        wf = {"id": "103", "name": "Empty Nodes Array", "nodes": [], "connections": {}}
        errors = validate_workflow(wf)
        assert any("must not be empty" in e for e in errors)

    def test_duplicate_node_ids(self):
        wf = {
            "id": "104",
            "name": "Duplicate Node IDs",
            "nodes": [
                {"id": "1", "name": "First Node", "type": "n8n-nodes-base.webhook", "position": [250, 300], "parameters": {}},
                {"id": "1", "name": "Second Node Same ID", "type": "n8n-nodes-base.function", "position": [450, 300], "parameters": {}},
            ],
            "connections": {},
        }
        errors = validate_workflow(wf)
        assert any("duplicate node id" in e.lower() for e in errors)

    def test_node_missing_required_fields(self):
        wf = {
            "id": "105",
            "name": "Node Missing Required Fields",
            "nodes": [{"id": "1", "position": [250, 300]}],
            "connections": {},
        }
        errors = validate_workflow(wf)
        assert any("'name'" in e for e in errors)
        assert any("'type'" in e for e in errors)

    def test_empty_workflow_name(self):
        wf = {
            "id": "106",
            "name": "",
            "nodes": [
                {"id": "1", "name": "Orphan", "type": "n8n-nodes-base.httpRequest", "position": [250, 300], "parameters": {}},
            ],
            "connections": {},
        }
        errors = validate_workflow(wf)
        assert any("'name' must be a non-empty string" in e for e in errors)

    def test_connection_source_not_a_node_name(self):
        wf = {
            "id": "107",
            "name": "Connection Source Not a Node Name",
            "nodes": [
                {"id": "1", "name": "My Node", "type": "n8n-nodes-base.webhook", "position": [250, 300], "parameters": {}},
            ],
            "connections": {
                "Wrong Name": {"main": [[{"node": "My Node", "type": "main", "index": 0}]]}
            },
        }
        errors = validate_workflow(wf)
        assert any("does not match any node name" in e for e in errors)

    def test_missing_workflow_id(self):
        wf = {
            "name": "No ID",
            "nodes": [
                {"id": "1", "name": "Node", "type": "n8n-nodes-base.webhook", "position": [250, 300], "parameters": {}},
            ],
            "connections": {},
        }
        errors = validate_workflow(wf)
        assert any("'id'" in e for e in errors)


class TestComputeDiff:
    def test_added_node(self):
        old = {"nodes": [{"name": "A", "type": "t", "id": "1"}]}
        new = {"nodes": [{"name": "A", "type": "t", "id": "1"}, {"name": "B", "type": "t", "id": "2"}]}
        diff = compute_diff(old, new)
        assert diff["added"] == ["B"]
        assert diff["removed"] == []

    def test_removed_node(self):
        old = {"nodes": [{"name": "A", "type": "t", "id": "1"}, {"name": "B", "type": "t", "id": "2"}]}
        new = {"nodes": [{"name": "A", "type": "t", "id": "1"}]}
        diff = compute_diff(old, new)
        assert diff["removed"] == ["B"]

    def test_modified_node(self):
        old = {"nodes": [{"name": "A", "type": "t", "id": "1", "parameters": {"x": 1}}]}
        new = {"nodes": [{"name": "A", "type": "t", "id": "1", "parameters": {"x": 2}}]}
        diff = compute_diff(old, new)
        assert diff["modified"] == ["A"]
