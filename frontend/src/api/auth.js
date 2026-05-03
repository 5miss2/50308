import request from './request'

export const login = (data) => {
  return request.post('/auth/login', data)
}

export const register = (data) => {
  return request.post('/auth/register', data)
}

export const getCurrentUser = () => {
  return request.get('/auth/me')
}

export const updateProfile = (data) => {
  return request.put('/auth/profile', data)
}

export const checkUsername = (username) => {
  return request.post('/auth/check-username', { username })
}

export const checkEmail = (email) => {
  return request.post('/auth/check-email', { email })
}
