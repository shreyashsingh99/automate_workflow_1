import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, CheckCircle, XCircle, AlertTriangle, ChevronDown, ChevronUp } from 'lucide-react';
import { useUploadWorkflows } from '../hooks/useWorkflows';
import type { UploadResponse, WorkflowUploadResult } from '../types/workflow';

export default function UploadZone() {
  const upload = useUploadWorkflows();
  const [results, setResults] = useState<UploadResponse | null>(null);
  const [expandedIdx, setExpandedIdx] = useState<number | null>(null);

  const onDrop = useCallback(
    async (acceptedFiles: File[]) => {
      setResults(null);
      const jsonFiles = acceptedFiles.filter(
        (f) => f.name.endsWith('.json') && f.size <= 5 * 1024 * 1024,
      );
      if (jsonFiles.length === 0) return;
      try {
        const resp = await upload.mutateAsync(jsonFiles);
        setResults(resp);
      } catch {
        // handled by mutation state
      }
    },
    [upload],
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/json': ['.json'] },
    multiple: true,
  });

  const toggleExpand = (idx: number) => {
    setExpandedIdx(expandedIdx === idx ? null : idx);
  };

  return (
    <div className="space-y-4">
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all ${
          isDragActive
            ? 'border-indigo-500 bg-indigo-50'
            : 'border-gray-300 hover:border-indigo-400 hover:bg-gray-50'
        }`}
      >
        <input {...getInputProps()} />
        <Upload className="w-10 h-10 mx-auto text-gray-400 mb-3" />
        {upload.isPending ? (
          <p className="text-gray-600 font-medium">Uploading...</p>
        ) : (
          <>
            <p className="text-gray-700 font-medium">
              Drop workflow JSON files here, or click to browse
            </p>
            <p className="text-gray-400 text-sm mt-1">Supports multiple files, max 5 MB each</p>
          </>
        )}
      </div>

      {upload.isError && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700 text-sm">
          Upload failed: {(upload.error as Error).message}
        </div>
      )}

      {results && (
        <div className="bg-white border border-gray-200 rounded-xl overflow-hidden">
          <div className="px-4 py-3 bg-gray-50 border-b border-gray-200 flex items-center justify-between">
            <span className="font-medium text-gray-800">Upload Results</span>
            <div className="flex gap-3 text-sm">
              <span className="text-green-600 flex items-center gap-1">
                <CheckCircle className="w-4 h-4" /> {results.saved_count} saved
              </span>
              {results.error_count > 0 && (
                <span className="text-red-600 flex items-center gap-1">
                  <XCircle className="w-4 h-4" /> {results.error_count} failed
                </span>
              )}
            </div>
          </div>
          <ul className="divide-y divide-gray-100">
            {results.results.map((r: WorkflowUploadResult, i: number) => (
              <li key={i} className="px-4 py-3">
                <div
                  className="flex items-center justify-between cursor-pointer"
                  onClick={() => (r.errors.length > 0 || r.diff) && toggleExpand(i)}
                >
                  <div className="flex items-center gap-2">
                    {r.status === 'error' ? (
                      <XCircle className="w-5 h-5 text-red-500 flex-shrink-0" />
                    ) : r.status === 'updated' ? (
                      <AlertTriangle className="w-5 h-5 text-amber-500 flex-shrink-0" />
                    ) : (
                      <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0" />
                    )}
                    <span className="text-sm text-gray-800 font-medium">
                      {r.workflow_name || r.workflow_id || `Workflow #${i + 1}`}
                    </span>
                    <span
                      className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                        r.status === 'error'
                          ? 'bg-red-100 text-red-700'
                          : r.status === 'updated'
                            ? 'bg-amber-100 text-amber-700'
                            : 'bg-green-100 text-green-700'
                      }`}
                    >
                      {r.status}
                    </span>
                  </div>
                  {(r.errors.length > 0 || r.diff) && (
                    expandedIdx === i ? <ChevronUp className="w-4 h-4 text-gray-400" /> : <ChevronDown className="w-4 h-4 text-gray-400" />
                  )}
                </div>
                {expandedIdx === i && (
                  <div className="mt-2 ml-7 space-y-1">
                    {r.errors.map((err, j) => (
                      <p key={j} className="text-sm text-red-600">• {err}</p>
                    ))}
                    {r.diff && (r.diff.added.length > 0 || r.diff.removed.length > 0 || r.diff.modified.length > 0) && (
                      <div className="text-sm space-y-0.5">
                        {r.diff.added.map((n) => (
                          <p key={n} className="text-green-600">+ Added node: {n}</p>
                        ))}
                        {r.diff.removed.map((n) => (
                          <p key={n} className="text-red-600">- Removed node: {n}</p>
                        ))}
                        {r.diff.modified.map((n) => (
                          <p key={n} className="text-amber-600">~ Modified node: {n}</p>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
