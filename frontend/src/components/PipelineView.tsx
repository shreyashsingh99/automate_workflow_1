import { useMemo } from 'react';
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  type Node,
  type Edge,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import type { WorkflowDefinition } from '../types/workflow';
import WorkflowNode from './WorkflowNode';

const nodeTypes = { workflowNode: WorkflowNode };

const EDGE_LABELS: Record<string, string[]> = {
  'n8n-nodes-base.if': ['true', 'false'],
};

interface Props {
  definition: WorkflowDefinition;
}

function buildFlowElements(definition: WorkflowDefinition): { nodes: Node[]; edges: Edge[] } {
  const nodeMap = new Map(definition.nodes.map((n) => [n.name, n]));

  const outputCounts = new Map<string, number>();
  const inputCounts = new Map<string, number>();

  for (const [, connData] of Object.entries(definition.connections)) {
    const outputs = connData.main || [];
    for (const targets of outputs) {
      for (const t of targets) {
        const inputIdx = (t.index || 0) + 1;
        const prev = inputCounts.get(t.node) || 1;
        inputCounts.set(t.node, Math.max(prev, inputIdx));
      }
    }
  }

  for (const [sourceName, connData] of Object.entries(definition.connections)) {
    const outputs = connData.main || [];
    outputCounts.set(sourceName, Math.max(outputs.length, 1));
  }

  const flowNodes: Node[] = definition.nodes.map((n) => ({
    id: n.name,
    type: 'workflowNode',
    position: { x: n.position[0], y: n.position[1] },
    data: {
      label: n.name,
      nodeType: n.type,
      parameters: n.parameters,
      outputCount: outputCounts.get(n.name) || 1,
      inputCount: inputCounts.get(n.name) || 1,
    },
  }));

  const flowEdges: Edge[] = [];
  for (const [sourceName, connData] of Object.entries(definition.connections)) {
    const sourceNode = nodeMap.get(sourceName);
    const outputs = connData.main || [];
    const labels = sourceNode ? EDGE_LABELS[sourceNode.type] : undefined;

    outputs.forEach((targets, outIdx) => {
      targets.forEach((t) => {
        flowEdges.push({
          id: `${sourceName}-${outIdx}-${t.node}-${t.index}`,
          source: sourceName,
          target: t.node,
          sourceHandle: `output-${outIdx}`,
          targetHandle: `input-${t.index || 0}`,
          label: labels?.[outIdx],
          animated: true,
          style: { stroke: '#6366f1', strokeWidth: 2 },
          labelStyle: { fontWeight: 600, fontSize: 11 },
          labelBgStyle: { fill: '#f5f3ff', fillOpacity: 0.9 },
        });
      });
    });
  }

  return { nodes: flowNodes, edges: flowEdges };
}

export default function PipelineView({ definition }: Props) {
  const { nodes: initialNodes, edges: initialEdges } = useMemo(
    () => buildFlowElements(definition),
    [definition],
  );

  const [nodes, , onNodesChange] = useNodesState(initialNodes);
  const [edges, , onEdgesChange] = useEdgesState(initialEdges);

  return (
    <div className="h-[600px] touch-none select-none bg-white border border-gray-200 rounded-xl overflow-hidden">
      <ReactFlow
        className="touch-none h-full w-full"
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        nodeTypes={nodeTypes}
        nodesDraggable
        nodeDragThreshold={0}
        selectionOnDrag={false}
        /* Chrome: left-drag on the pane often steals the gesture from node drag; disable pane drag-by-mouse */
        panOnDrag={false}
        panOnScroll
        zoomOnScroll
        onInit={(rf) => {
          void rf.fitView({ padding: 0.3 });
        }}
        minZoom={0.2}
        maxZoom={2}
        proOptions={{ hideAttribution: true }}
      >
        <Background gap={20} size={1} color="#e5e7eb" />
        <Controls />
        <MiniMap
          nodeColor="#6366f1"
          maskColor="rgba(0,0,0,0.08)"
          className="!bg-gray-50 !border-gray-200"
        />
      </ReactFlow>
    </div>
  );
}
