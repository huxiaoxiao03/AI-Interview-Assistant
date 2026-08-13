import request from './request'

// 训练
export const getJobTree = () => request.get('/user/training/jobs')
export const createSession = (params) => request.post('/user/training/sessions', null, {
  params: {
    job_id: params.jobId,
    direction_id: params.directionId,
    difficulty: params.difficulty,
    count: params.count
  }
})
export const listSessions = (params) => request.get('/user/training/sessions', { params })
export const getSession = (id) => request.get(`/user/training/sessions/${id}`)
export const deleteSession = (id) => request.delete(`/user/training/sessions/${id}`)
export const getNextQuestion = (id) => request.get(`/user/training/sessions/${id}/next-question`)
export const submitAnswer = (sessionId, sqId, answer) =>
  request.post(`/user/training/sessions/${sessionId}/questions/${sqId}/answer`, null, { params: { answer } })
export const submitFollowUp = (sessionId, sqId, response) =>
  request.post(`/user/training/sessions/${sessionId}/questions/${sqId}/follow-up`, null, { params: { response } })
export const finishSession = (id) => request.post(`/user/training/sessions/${id}/finish`)
export const getSessionReport = (id) => request.get(`/user/training/sessions/${id}/report`)

// 错题本
export const addWrongQuestion = (session_question_id) =>
  request.post('/user/wrong-questions', null, { params: { session_question_id } })
export const listWrongQuestions = (params) => request.get('/user/wrong-questions', { params })
export const deleteWrongQuestion = (id) => request.delete(`/user/wrong-questions/${id}`)
export const reviewWrongQuestion = (id) => request.post(`/user/wrong-questions/${id}/review`)
export const wrongQuestionStats = () => request.get('/user/wrong-questions/stats')

// 学习建议 / 雷达
export const generateAdvice = (params) => request.post('/user/study/advice', null, { params })
export const latestAdvice = () => request.get('/user/study/advice/latest')
export const radarStats = () => request.get('/user/stats/radar')
export const listLearningPlans = (params) => request.get('/user/learning-plans', { params })
