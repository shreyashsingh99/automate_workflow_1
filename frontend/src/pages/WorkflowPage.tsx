import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, Loader2, GitBranch, Clock } from 'lucide-react';
import { useWorkflowDetail } from '../hooks/useWorkflows';
import PipelineView from '../components/PipelineView';

export default function WorkflowPage() {
  const { id } = useParams<{ id: string }>();
  const { data: workflow, isLoading, error } = useWorkflowDetail(id!);

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-24 text-gray-400">
        <Loader2 className="w-8 h-8 animate-spin" />
      </div>
    );
  }

  if (error || !workflow) {
    return (
      <div className="text-center py-24">
        <p className="text-red-600 font-medium">Failed to load workflow</p>
        <Link to="/" className="text-indigo-600 hover:underline text-sm mt-2 inline-block">
          Back to library
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Link
          to="/"
          className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 transition"
        >
          <ArrowLeft className="w-4 h-4" />
          Back
        </Link>
      </div>

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{workflow.name}</h1>
          <div className="flex items-center gap-4 mt-1 text-sm text-gray-500">
            <span className="flex items-center gap-1">
              <GitBranch className="w-3.5 h-3.5" />
              {workflow.node_count} nodes
            </span>
            <span className="flex items-center gap-1">
              <Clock className="w-3.5 h-3.5" />
              {new Date(workflow.uploaded_at).toLocaleDateString()}
            </span>
            <span
              className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                workflow.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'
              }`}
            >
              {workflow.is_active ? 'Active' : 'Inactive'}
            </span>
          </div>
        </div>
      </div>

      <PipelineView
        key={`${workflow.id}-${workflow.updated_at}`}
        definition={workflow.definition}
      />
    </div>
  );
}
