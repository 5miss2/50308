import request from './request'

export const scanBook = (isbn) => {
  return request.post('/books/scan', { isbn })
}

export const estimatePrice = (data) => {
  return request.post('/books/estimate', data)
}

export const getBooks = (params) => {
  return request.get('/books', { params })
}

export const getBook = (id) => {
  return request.get(`/books/${id}`)
}

export const createBook = (data) => {
  return request.post('/books', data)
}

export const updateBook = (id, data) => {
  return request.put(`/books/${id}`, data)
}

export const addQualityCheck = (id, data) => {
  return request.post(`/books/${id}/quality-check`, data)
}

export const getCategories = () => {
  return request.get('/books/categories')
}
