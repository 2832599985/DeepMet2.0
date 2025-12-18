// Metabolite types matching backend schemas

export type MetaboliteStatus = 'quantified' | 'detected' | 'expected'

export interface Metabolite {
  id: number
  metabolite_id: string
  name: string
  smiles: string | null
  formula: string | null
  exact_mass: number | null
  frequency: number
  hmdb_id: string | null
  status: MetaboliteStatus
  superclass: string | null
  class_name: string | null
  subclass: string | null
  description: string | null
  created_at: string
  updated_at: string
}

export interface MetaboliteListResponse {
  items: Metabolite[]
  total: number
  page: number
  per_page: number
  pages: number
}

export interface ClassificationItem {
  name: string
  count: number
}

export interface ClassificationResponse {
  superclasses: ClassificationItem[]
  classes: ClassificationItem[]
  subclasses: ClassificationItem[]
}

export interface MetaboliteFilters {
  page: number
  per_page: number
  superclass?: string
  class_name?: string
  subclass?: string
  status?: MetaboliteStatus
  search?: string
}

export interface MassSearchParams {
  mass: number
  tolerance: number
  page: number
  per_page: number
}

export interface FormulaSearchParams {
  formula: string
  page: number
  per_page: number
}
