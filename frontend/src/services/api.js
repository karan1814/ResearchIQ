import axios from 'axios'
const api = axios.create({baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000'})
export const papers = { list:()=>api.get('/api/papers'), stats:()=>api.get('/api/papers/stats'), upload:(file)=>{const data=new FormData();data.append('file',file);return api.post('/api/papers/upload',data)}, remove:(id)=>api.delete(`/api/papers/${id}`), search:(query)=>api.post('/api/papers/search',{query}), summary:(id)=>api.post(`/api/papers/${id}/summary`) }
export const ask = (payload)=>api.post('/api/chat',payload)
export const conversations = ()=>api.get('/api/chat/conversations')
export const conversationDetail = (id)=>api.get(`/api/chat/conversations/${id}`)
