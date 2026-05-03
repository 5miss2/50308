import request from './request'

export const getProfile = () => {
  return request.get('/users/profile')
}

export const updateUserProfile = (data) => {
  return request.put('/users/profile', data)
}

export const getPoints = () => {
  return request.get('/users/points')
}

export const getPointsHistory = (params) => {
  return request.get('/users/points-history', { params })
}

export const getUserOrders = (params) => {
  return request.get('/users/orders', { params })
}

export const getUserStats = () => {
  return request.get('/users/stats')
}

export const getAllUsers = (params) => {
  return request.get('/users', { params })
}

export const updateUserRole = (id, role) => {
  return request.put(`/users/${id}/role`, { role })
}
