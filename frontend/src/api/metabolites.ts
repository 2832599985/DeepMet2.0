import api from './index'
import type {
  Metabolite,
  MetaboliteListResponse,
  ClassificationResponse,
  MetaboliteFilters,
  MassSearchParams,
  FormulaSearchParams,
} from '@/types'

export async function getMetabolites(filters: MetaboliteFilters): Promise<MetaboliteListResponse> {
  const params: Record<string, any> = {
    page: filters.page,
    per_page: filters.per_page,
  }
  if (filters.superclass) params.superclass = filters.superclass
  if (filters.class_name) params.class_name = filters.class_name
  if (filters.subclass) params.subclass = filters.subclass
  if (filters.status) params.status = filters.status
  if (filters.search) params.search = filters.search

  const response = await api.get<MetaboliteListResponse>('/metabolites', { params })
  return response.data
}

export async function getMetabolite(id: number): Promise<Metabolite> {
  const response = await api.get<Metabolite>(`/metabolites/${id}`)
  return response.data
}

export async function getClassifications(): Promise<ClassificationResponse> {
  const response = await api.get<ClassificationResponse>('/metabolites/classifications')
  return response.data
}

export async function searchByMass(params: MassSearchParams): Promise<MetaboliteListResponse> {
  const response = await api.get<MetaboliteListResponse>('/metabolites/search/mass', {
    params: {
      mass: params.mass,
      tolerance: params.tolerance,
      page: params.page,
      per_page: params.per_page,
    },
  })
  return response.data
}

export async function searchByFormula(params: FormulaSearchParams): Promise<MetaboliteListResponse> {
  const response = await api.get<MetaboliteListResponse>('/metabolites/search/formula', {
    params: {
      formula: params.formula,
      page: params.page,
      per_page: params.per_page,
    },
  })
  return response.data
}

export async function deleteMetabolite(id: number): Promise<void> {
  await api.delete(`/metabolites/${id}`)
}

export async function batchDeleteMetabolites(ids: number[]): Promise<{ deleted: number; total: number }> {
  const response = await api.post<{ deleted: number; total: number }>('/metabolites/batch-delete', ids)
  return response.data
}
