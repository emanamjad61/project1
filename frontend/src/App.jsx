import { useEffect, useState } from 'react'

const API_BASE_URL = 'http://localhost:8000/api'

function App() {
  const [items, setItems] = useState([])
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')

  async function fetchItems() {
    const res = await fetch(`${API_BASE_URL}/items`)
    setItems(await res.json())
  }

  useEffect(() => { fetchItems() }, [])

  async function addItem() {
    const res = await fetch(`${API_BASE_URL}/items`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, description }),
    })
    if (res.ok) {
      setTitle('')
      setDescription('')
      fetchItems()
    }
  }

  async function removeItem(id) {
    await fetch(`${API_BASE_URL}/items/${id}`, { method: 'DELETE' })
    fetchItems()
  }

  return (
    <div style={{ maxWidth: 800, margin: 'auto', padding: 24 }}>
      <h1>React + FastAPI + MongoDB</h1>
      <div style={{ marginBottom: 16 }}>
        <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Title" />
        <input value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Description" />
        <button onClick={addItem}>Add</button>
      </div>
      <ul>
        {items.map((item) => (
          <li key={item.id} style={{ marginBottom: 8 }}>
            <strong>{item.title}</strong>: {item.description}
            <button style={{ marginLeft: 8 }} onClick={() => removeItem(item.id)}>Delete</button>
          </li>
        ))}
      </ul>
    </div>
  )
}

export default App
