import request from './request'

export const getOrders = (params) => {
  return request.get('/orders', { params })
}

export const getOrder = (id) => {
  return request.get(`/orders/${id}`)
}

export const createRecycleOrder = (data) => {
  return request.post('/orders/recycle', data)
}

export const createPurchaseOrder = (data) => {
  return request.post('/orders/purchase', data)
}

export const updateOrderStatus = (id, status) => {
  return request.put(`/orders/${id}/status`, { status })
}

export const updateShippingInfo = (id, data) => {
  return request.put(`/orders/${id}/shipping`, data)
}

export const getOrderStats = () => {
  return request.get('/orders/stats')
}
