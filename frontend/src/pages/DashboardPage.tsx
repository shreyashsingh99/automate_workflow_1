import UploadZone from '../components/UploadZone';
import WorkflowList from '../components/WorkflowList';

export default function DashboardPage() {
  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-xl font-bold text-gray-800 mb-4">Upload Workflows</h2>
        <UploadZone />
      </div>
      <div>
        <h2 className="text-xl font-bold text-gray-800 mb-4">Workflow Library</h2>
        <WorkflowList />
      </div>
    </div>
  );
}
