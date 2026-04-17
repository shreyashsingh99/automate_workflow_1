import { memo, useState } from 'react';
import { Handle, Position } from '@xyflow/react';
import type { NodeProps, Node } from '@xyflow/react';
import { ChevronDown, ChevronUp } from 'lucide-react';

const TYPE_COLORS: Record<string, { bg: string; border: string; badge: string }> = {
  webhook: { bg: 'bg-purple-50', border: 'border-purple-200', badge: 'bg-purple-100 text-purple-700' },
  cron: { bg: 'bg-blue-50', border: 'border-blue-200', badge: 'bg-blue-100 text-blue-700' },
  httpRequest: { bg: 'bg-orange-50', border: 'border-orange-200', badge: 'bg-orange-100 text-orange-700' },
  function: { bg: 'bg-emerald-50', border: 'border-emerald-200', badge: 'bg-emerald-100 text-emerald-700' },
  if: { bg: 'bg-amber-50', border: 'border-amber-200', badge: 'bg-amber-100 text-amber-700' },
  postgres: { bg: 'bg-sky-50', border: 'border-sky-200', badge: 'bg-sky-100 text-sky-700' },
  slack: { bg: 'bg-pink-50', border: 'border-pink-200', badge: 'bg-pink-100 text-pink-700' },
  merge: { bg: 'bg-teal-50', border: 'border-teal-200', badge: 'bg-teal-100 text-teal-700' },
  default: { bg: 'bg-gray-50', border: 'border-gray-200', badge: 'bg-gray-100 text-gray-700' },
};

function getTypeKey(fullType: string): string {
  const short = fullType.split('.').pop() || fullType;
  return short in TYPE_COLORS ? short : 'default';
}

function formatParamValue(val: unknown): string {
  if (val === null || val === undefined) return '';
  if (typeof val === 'string') return val.length > 60 ? val.slice(0, 57) + '...' : val;
  if (typeof val === 'object') return JSON.stringify(val).slice(0, 60) + '...';
  return String(val);
}

type WorkflowNodeData = {
  label: string;
  nodeType: string;
  parameters: Record<string, unknown>;
  outputCount: number;
  inputCount: number;
};

type WorkflowNodeType = Node<WorkflowNodeData, 'workflowNode'>;

function WorkflowNode({ data }: NodeProps<WorkflowNodeType>) {
  const [expanded, setExpanded] = useState(false);
  const typeKey = getTypeKey(data.nodeType);
  const colors = TYPE_COLORS[typeKey] || TYPE_COLORS.default;
  const shortType = data.nodeType.split('.').pop() || data.nodeType;
  const paramEntries = Object.entries(data.parameters || {});

  return (
    <div
      className={`rounded-xl border-2 ${colors.border} ${colors.bg} shadow-sm min-w-[200px] max-w-[280px] touch-none cursor-grab active:cursor-grabbing`}
    >
      {Array.from({ length: data.inputCount || 1 }).map((_, i) => (
        <Handle
          key={`input-${i}`}
          type="target"
          position={Position.Left}
          id={`input-${i}`}
          style={{ top: `${((i + 1) / ((data.inputCount || 1) + 1)) * 100}%` }}
          className="!w-3 !h-3 !bg-gray-400 !border-2 !border-white"
        />
      ))}

      <div className="px-3 py-2.5">
        <div className="flex items-center justify-between gap-2 mb-1.5">
          <span className="font-semibold text-sm text-gray-800 truncate">{data.label}</span>
        </div>
        <span className={`text-xs px-1.5 py-0.5 rounded ${colors.badge} font-medium`}>
          {shortType}
        </span>
      </div>

      {paramEntries.length > 0 && (
        <div className="border-t border-gray-200/70">
          <button
            type="button"
            onClick={() => setExpanded(!expanded)}
            className="nodrag nopan w-full px-3 py-1.5 flex items-center justify-between text-xs text-gray-500 hover:text-gray-700 cursor-pointer"
          >
            <span>{paramEntries.length} parameter{paramEntries.length > 1 ? 's' : ''}</span>
            {expanded ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
          </button>
          {expanded && (
            <div className="px-3 pb-2 space-y-1">
              {paramEntries.map(([key, val]) => (
                <div key={key} className="text-xs">
                  <span className="font-medium text-gray-600">{key}: </span>
                  <span className="text-gray-500 break-all">{formatParamValue(val)}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {Array.from({ length: data.outputCount || 1 }).map((_, i) => (
        <Handle
          key={`output-${i}`}
          type="source"
          position={Position.Right}
          id={`output-${i}`}
          style={{ top: `${((i + 1) / ((data.outputCount || 1) + 1)) * 100}%` }}
          className="!w-3 !h-3 !bg-indigo-500 !border-2 !border-white"
        />
      ))}
    </div>
  );
}

export default memo(WorkflowNode);
