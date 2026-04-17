import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  deleteWorkflow,
  getWorkflow,
  listWorkflows,
  uploadWorkflows,
} from '../api/client';

export function useWorkflowList(search?: string) {
  return useQuery({
    queryKey: ['workflows', search],
    queryFn: () => listWorkflows(search),
  });
}

export function useWorkflowDetail(id: string) {
  return useQuery({
    queryKey: ['workflow', id],
    queryFn: () => getWorkflow(id),
    enabled: !!id,
  });
}

export function useUploadWorkflows() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (files: File[]) => uploadWorkflows(files),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['workflows'] }),
  });
}

export function useDeleteWorkflow() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deleteWorkflow(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['workflows'] }),
  });
}
