import request from './request'

// 用户管理
export const adminListUsers = (params) => request.get('/admin/users', { params })
export const adminCreateUser = (data) => request.post('/admin/users', data)
export const adminUpdateUser = (id, params) => request.put(`/admin/users/${id}`, null, { params })
export const adminSetUserStatus = (id, status) => request.put(`/admin/users/${id}/status`, null, { params: { status } })
export const adminResetPassword = (id, new_password) => request.put(`/admin/users/${id}/reset-password`, null, { params: { new_password } })

// 岗位与方向
export const adminListJobs = (params) => request.get('/admin/jobs', { params })
export const adminCreateJob = (params) => request.post('/admin/jobs', null, { params })
export const adminUpdateJob = (id, params) => request.put(`/admin/jobs/${id}`, null, { params })
export const adminDeleteJob = (id) => request.delete(`/admin/jobs/${id}`)
export const adminListDirections = (jobId) => request.get(`/admin/jobs/${jobId}/directions`)
export const adminCreateDirection = (params) => request.post('/admin/directions', null, { params })
export const adminUpdateDirection = (id, params) => request.put(`/admin/directions/${id}`, null, { params })
export const adminDeleteDirection = (id) => request.delete(`/admin/directions/${id}`)

// 题库
export const adminListQuestions = (params) => request.get('/admin/questions', { params })
export const adminGetQuestion = (id) => request.get(`/admin/questions/${id}`)
export const adminCreateQuestion = (params) => request.post('/admin/questions', null, { params })
export const adminUpdateQuestion = (id, params) => request.put(`/admin/questions/${id}`, null, { params })
export const adminDeleteQuestion = (id) => request.delete(`/admin/questions/${id}`)
export const adminSetQuestionStatus = (id, status) => request.put(`/admin/questions/${id}/status`, null, { params: { status } })
export const adminAiGenerateQuestions = (params) => request.post('/admin/questions/ai-generate', null, {
  params: {
    job_id: params.jobId,
    direction_id: params.directionId,
    difficulty: params.difficulty,
    count: params.count,
    topics: params.topics
  }
})

// 模型配置
export const adminListModels = () => request.get('/admin/models')
export const adminCreateModel = (data) => request.post('/admin/models', data)
export const adminUpdateModel = (id, data) => request.put(`/admin/models/${id}`, data)
export const adminDeleteModel = (id) => request.delete(`/admin/models/${id}`)
export const adminSetDefaultModel = (id) => request.put(`/admin/models/${id}/default`)
export const adminTestModel = (id) => request.post(`/admin/models/${id}/test`)

// Prompt 模板
export const adminListPrompts = (params) => request.get('/admin/prompts', { params })
export const adminCreatePrompt = (data) => request.post('/admin/prompts', data)
export const adminUpdatePrompt = (id, data) => request.put(`/admin/prompts/${id}`, data)
export const adminDeletePrompt = (id) => request.delete(`/admin/prompts/${id}`)
export const adminActivatePrompt = (id) => request.put(`/admin/prompts/${id}/activate`)

// AI 调用日志
export const adminListAiLogs = (params) => request.get('/admin/ai-logs', { params })
export const adminAiLogDetail = (id) => request.get(`/admin/ai-logs/${id}`)
export const adminAiLogOverview = (params) => request.get('/admin/ai-logs/stats/overview', { params })
export const adminAiLogTrend = (params) => request.get('/admin/ai-logs/stats/trend', { params })
export const adminAiLogByModel = (params) => request.get('/admin/ai-logs/stats/by-model', { params })

// 工具调用日志
export const adminListToolLogs = (params) => request.get('/admin/tool-logs', { params })
export const adminToolLogStats = () => request.get('/admin/tool-logs/stats')
