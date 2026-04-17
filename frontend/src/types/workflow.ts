export interface WorkflowSummary {
  id: string;
  name: string;
  node_count: number;
  is_active: boolean;
  uploaded_at: string;
  updated_at: string;
}

export interface N8nNode {
  id: string;
  name: string;
  type: string;
  position: [number, number];
  parameters: Record<string, unknown>;
}

export interface N8nConnectionTarget {
  node: string;
  type: string;
  index: number;
}

export interface N8nConnections {
  [sourceName: string]: {
    main: N8nConnectionTarget[][];
  };
}

export interface WorkflowDefinition {
  id: string;
  name: string;
  nodes: N8nNode[];
  connections: N8nConnections;
  active: boolean;
  settings?: Record<string, unknown>;
}

export interface WorkflowDetail {
  id: string;
  name: string;
  definition: WorkflowDefinition;
  node_count: number;
  is_active: boolean;
  uploaded_at: string;
  updated_at: string;
}

export interface NodeDiff {
  added: string[];
  removed: string[];
  modified: string[];
}

export interface WorkflowUploadResult {
  workflow_id: string | null;
  workflow_name: string | null;
  status: 'saved' | 'updated' | 'error';
  errors: string[];
  diff: NodeDiff | null;
}

export interface UploadResponse {
  results: WorkflowUploadResult[];
  saved_count: number;
  error_count: number;
}
